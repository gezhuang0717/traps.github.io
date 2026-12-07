#!/usr/bin/env python3
"""Actual visible RFQ controls: physical inputs -> Mathieu point -> trajectories.

Uses independent SI formulas, real Playwright edits and real downloaded exports.
No physics library or DOM fixture substitutes for the served website. Source
screenshots are recorded as CI/local-build evidence, never live deployment proof.
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import math
import os
from pathlib import Path
import re
import subprocess
import xml.etree.ElementTree as ET

from playwright.sync_api import expect, sync_playwright

BASE = os.environ.get("NUCLIDE_E2E_BASE", os.environ.get("RFQ_E2E_BASE", "http://127.0.0.1:8770/")).rstrip("/") + "/"
ART_ROOT = Path(os.environ.get("NUCLIDE_E2E_ARTIFACTS", os.environ.get("RFQ_E2E_ARTIFACTS", "chart-2026-browser-evidence")))
ART = ART_ROOT / "rfq-controls"
REPO = Path(__file__).resolve().parents[1]
E = 1.602176634e-19
U_ATOMIC = 1.66053906660e-27
FACTORS = {"rod-peak": 1, "rod-pp": 2, "differential-peak": 2, "differential-pp": 4}
BASELINE = {"ms-mass": 100, "ms-charge": 1, "ms-U": 0, "ms-V": 150, "ms-r0": 10, "ms-f": .7}


def physical(values, convention="rod-peak"):
    """Independent calculation from SI constants; no website JS is called."""
    mass, charge = float(values["ms-mass"]), int(values["ms-charge"])
    radius, frequency = float(values["ms-r0"]), float(values["ms-f"])
    dc = float(values["ms-U"])
    peak = float(values["ms-V"]) / FACTORS[convention]
    scale = charge * E / (mass * U_ATOMIC * (radius * 1e-3) ** 2 * (2 * math.pi * frequency * 1e6) ** 2)
    return {"a": 8 * scale * dc, "q": 4 * scale * peak, "mass_u": mass,
            "charge": charge, "U_V": dc, "V_rod_peak_V": peak, "r0_mm": radius, "f_MHz": frequency}


def near(actual, expected, relative=2e-12, absolute=2e-13):
    assert math.isclose(float(actual), float(expected), rel_tol=relative, abs_tol=absolute), (actual, expected)


def choose(root, kind):
    root.locator(f'[data-local-tab="{kind}"]').click()
    panel = root.locator(f'[data-local-panel="{kind}"]')
    expect(panel).to_be_visible(timeout=15000)
    return panel


def local(panel, name):
    return panel.locator(f'[data-rfq-shared-controls] [data-rfq-shared-field="{name}"]')


def fill(panel, name, value):
    control = local(panel, name)
    expect(control).to_be_visible()
    expect(control).to_be_enabled()
    control.fill(str(value))
    control.press("Tab")


def set_baseline(panel):
    local(panel, "ms-mode").select_option("voltage")
    local(panel, "ms-voltage-convention").select_option("rod-peak")
    for key, value in BASELINE.items():
        if local(panel, key).input_value() != str(value):
            fill(panel, key, value)


def wait_point(page, kind, expected):
    # The local readout updates before integration. Also require the real
    # trajectory's own result/metrics so a cosmetic readout cannot pass alone.
    page.wait_for_function("""({kind,expected})=>{
      const panel=document.querySelector('[data-local-panel="'+kind+'"]');
      const local=panel?.querySelector('[data-rfq-local-point]');
      const near=(a,b,tol=2e-12)=>Number.isFinite(Number(a))&&Math.abs(Number(a)-b)<=tol*Math.max(1,Math.abs(b));
      if(!local||!near(local.dataset.a,expected.a)||!near(local.dataset.q,expected.q))return false;
      if(kind==='cinema'){
        const report=window.ZGRFQCinema?.report;
        return report&&Object.entries(expected).every(([key,value])=>near(report.shared[key],value));
      }
      const metrics=[...panel.querySelectorAll('[data-rfx-output="motion"] .rfq-metric')];
      const value=name=>metrics.find(e=>e.querySelector('dt')?.textContent.trim()===name+':')?.querySelector('dd')?.textContent;
      return near(value('a'),expected.a,6e-7)&&near(value('q'),expected.q,6e-7)
        &&panel.querySelector('[data-rfx-error="motion"]').textContent.trim()===''
        &&!!panel.querySelector('[data-rfx-figure="motion"] svg');
    }""", arg={"kind": kind, "expected": expected}, timeout=25000)


def download(page, control, prefix, evidence):
    expect(control).to_be_enabled(timeout=15000)
    with page.expect_download(timeout=25000) as pending:
        control.click()
    item = pending.value
    path = ART / (prefix + "-" + item.suggested_filename)
    item.save_as(path)
    raw = path.read_bytes()
    assert len(raw) > 80
    evidence["exports"].append({"file": path.relative_to(ART_ROOT).as_posix(), "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()})
    return path


def report(page, panel, kind, label, evidence):
    if kind == "cinema":
        return page.evaluate("()=>window.ZGRFQCinema.report")
    path = download(page, panel.locator('[data-rfx-action="json"][data-rfx-kind="motion"]'), label, evidence)
    saved = json.loads(path.read_text())
    assert saved["kind"] == "motion" and saved["model_evidence"] == "analytical-or-numerical-browser-only"
    return saved["result"]


def assert_shared(data, expected, convention="rod-peak"):
    shared = data["shared"]
    for key, value in expected.items():
        near(shared[key], value)
    assert shared["mode"] == "voltage"
    assert shared["voltage_convention"] == convention
    assert isinstance(shared["mass_source"], dict) and shared["mass_source"].get("label")
    near(shared["U_rod_DC_V"], expected["U_V"])
    near(shared["V_input_V"], expected["V_rod_peak_V"] * FACTORS[convention])


def positions(data):
    return [[row[key] for key in ("time_us", "x_mm", "y_mm", "z_mm")] for row in data["samples"]]


def identical_positions(first, second):
    a, b = positions(first), positions(second)
    assert len(a) == len(b), (len(a), len(b))
    assert max(abs(x - y) for row_a, row_b in zip(a, b) for x, y in zip(row_a, row_b)) < 1e-10


def geometry(panel, kind):
    selectors = ['[data-rfx-figure="motion"] .rfq-motion-stage svg'] if kind == "motion" else [
        '[data-rfq-cinema-2d] .rfq-motion-stage svg', '[data-rfq-cinema-3d] .rfq-motion-stage svg']
    return [panel.locator(selector).evaluate("svg=>[...svg.querySelectorAll('path,polyline,circle,line')].map(e=>['d','points','cx','cy','x1','x2','y1','y2'].map(k=>e.getAttribute(k)||'').join('|')).join(';')") for selector in selectors]


def capture(page, panel, filename, evidence, source):
    panel.locator('[data-rfq-shared-controls]').scroll_into_view_if_needed()
    started = dt.datetime.now(dt.timezone.utc).isoformat()
    path = ART / filename
    panel.locator('[data-rfq-shared-controls]').screenshot(path=str(path), animations="disabled")
    raw = path.read_bytes()
    evidence["screenshots"].append({"file": path.relative_to(ART_ROOT).as_posix(), "source_commit": source,
        "capture_started_utc": started, "captured_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "url": page.url, "viewport": page.viewport_size, "selector": '[data-rfq-shared-controls]',
        "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest(),
        "evidence": "Actual Chromium render of a locally served source build; not deployed-site or experimental evidence"})


def physical_matrix(page, root, kind, evidence):
    panel = choose(root, kind)
    set_baseline(panel)
    baseline = physical(BASELINE)
    wait_point(page, kind, baseline)
    original = report(page, panel, kind, kind + "-baseline", evidence)
    assert_shared(original, baseline)
    old_geometry = geometry(panel, kind)
    # One-factor changes exercise the user-visible inputs, not hidden canonical
    # controls. Nonzero initial coordinates make field changes observable.
    for key, value in (("ms-U", 10), ("ms-V", 300), ("ms-f", .5), ("ms-r0", 7.5), ("ms-mass", 200), ("ms-charge", 2)):
        set_baseline(panel)
        wait_point(page, kind, baseline)
        fill(panel, key, value)
        expected = physical({**BASELINE, key: value})
        wait_point(page, kind, expected)
        current = report(page, panel, kind, kind + "-" + key, evidence)
        assert_shared(current, expected)
        assert positions(current) != positions(original), (kind, key, "trajectory coordinates did not change")
        new_geometry = geometry(panel, kind)
        assert all(new != old for new, old in zip(new_geometry, old_geometry)), (kind, key, "plot geometry did not change")
        evidence["checks"].append({"case": kind + ": " + key, "value": value, "a": expected["a"], "q": expected["q"], "samples": len(current["samples"]), "trajectory_changed": True})
    set_baseline(panel)
    wait_point(page, kind, baseline)
    return panel, report(page, panel, kind, kind + "-restored", evidence)


def main():
    ART.mkdir(parents=True, exist_ok=True)
    source = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=REPO, text=True).strip()
    evidence = {"schema": "rfq-visible-physical-controls-v1", "source_commit": source,
                "started_utc": dt.datetime.now(dt.timezone.utc).isoformat(), "base": BASE,
                "checks": [], "screenshots": [], "exports": [], "status": "RUNNING"}
    try:
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(headless=True, args=["--no-sandbox"])
            context = browser.new_context(viewport={"width": 1440, "height": 1000}, accept_downloads=True, locale="en-US")
            page = context.new_page()
            errors = []
            page.on("pageerror", lambda error: errors.append(str(error)))
            response = page.goto(BASE + "lab/", wait_until="domcontentloaded", timeout=60000)
            assert response and response.status == 200
            root = page.locator("#rfq-workbench")
            expect(root).to_be_visible(timeout=30000)
            panel = choose(root, "motion")
            expect(panel.locator('[data-rfq-shared-controls]')).to_be_visible()

            # Reproduce the original failure: enter direct mode, then apply a
            # scenario. The scenario must restore editable physical voltages.
            local(panel, "ms-mode").select_option("direct")
            expect(local(panel, "ms-U")).to_be_disabled()
            expect(local(panel, "ms-a")).to_be_visible()
            preset = panel.locator('[data-motion-preset]')
            preset.select_option("gentle")
            # Force a redraw between choosing and applying the example. The
            # toolbar is reconstructed, but its explicit choice must survive.
            old_preset = preset.element_handle()
            panel.locator('[name="rx-cycles"]').fill("49")
            page.wait_for_function("(old) => !old.isConnected", arg=old_preset)
            expect(preset).to_have_value("gentle")
            panel.locator('[data-motion-action="preset"]').click()
            expect(local(panel, "ms-mode")).to_have_value("voltage")
            for key in ("ms-U", "ms-V", "ms-f", "ms-r0"):
                expect(local(panel, key)).to_be_visible()
                expect(local(panel, key)).to_be_enabled()
            # Keep the independent input matrix bounded and nondegenerate.
            for key, value in {"rx-cycles": "6", "rx-x": "1", "rx-y": ".4", "rx-vx": "0", "rx-vy": "0", "rx-vz": ".25", "rx-phase": "0"}.items():
                panel.locator(f'[name="{key}"]').fill(value)
            panel.locator('[name="rx-motion-view"]').select_option("orbit")
            panel, _ = physical_matrix(page, root, "motion", evidence)
            capture(page, panel, "rfq-motion-controls-desktop.png", evidence, source)

            panel = choose(root, "cinema")
            local(panel, "ms-mode").select_option("direct")
            panel.locator('[data-rfq-cinema-preset="flight"]').click()
            expect(local(panel, "ms-mode")).to_have_value("voltage")
            panel, original = physical_matrix(page, root, "cinema", evidence)
            # Switching RF display convention preserves the canonical voltage,
            # Mathieu point and integrated positions, including every sample.
            for convention, factor in FACTORS.items():
                local(panel, "ms-voltage-convention").select_option(convention)
                expect(local(panel, "ms-V")).to_have_value(str(150 * factor))
                expected = physical(BASELINE)
                wait_point(page, "cinema", expected)
                current = report(page, panel, "cinema", convention, evidence)
                # Wait for the new metadata too: unchanged a/q alone could hide
                # a stale report after a display-convention change.
                page.wait_for_function("c=>window.ZGRFQCinema?.report?.shared.voltage_convention===c", arg=convention)
                current = report(page, panel, "cinema", convention, evidence)
                assert_shared(current, expected, convention)
                identical_positions(original, current)
            local(panel, "ms-voltage-convention").select_option("rod-peak")
            wait_point(page, "cinema", physical(BASELINE))
            capture(page, panel, "rfq-cinema-controls-desktop.png", evidence, source)

            # Both views and the original Motion tab must use the same samples.
            cinema_data = report(page, panel, "cinema", "same-ion", evidence)
            motion = choose(root, "motion")
            wait_point(page, "motion", physical(BASELINE))
            identical_positions(cinema_data, report(page, motion, "motion", "same-ion", evidence))
            motion_frame = download(page, motion.locator('[data-rfq-playback] [data-playback-frame="svg"]'), "motion-physical-provenance", evidence)
            motion_xml = ET.fromstring(motion_frame.read_bytes())
            motion_metadata = [json.loads(node.text) for node in motion_xml.iter() if node.tag.endswith("desc") and node.text and node.text.startswith("{")]
            motion_exported = next(item for item in motion_metadata if item.get("schema") == "rfq-animation-frame-v1")
            assert_shared({"shared": motion_exported}, physical(BASELINE))
            panel = choose(root, "cinema")
            wait_point(page, "cinema", physical(BASELINE))
            frame = download(page, panel.locator('[data-rfq-cinema-player] [data-playback-frame="svg"]'), "physical-provenance", evidence)
            xml = ET.fromstring(frame.read_bytes())
            meta = [json.loads(node.text) for node in xml.iter() if node.tag.endswith("desc") and node.text and node.text.startswith("{")]
            exported = next(item for item in meta if item.get("schema") == "rfq-cinema-v1")
            for key, value in physical(BASELINE).items():
                near(exported[key], value)
            assert exported["mode"] == "voltage" and exported["mass_source"]["label"]
            evidence["checks"].append({"case": "four voltage conventions, Motion/Cinema shared samples and physical SVG provenance", "result": "PASS"})

            # The ensemble remains open while the shared point changes.
            ensemble = panel.locator('[data-rfq-ensemble]')
            ensemble.locator("summary").first.click()
            page.wait_for_function("()=>!!window.ZGRFQEnsembleUI?.result", timeout=25000)
            fill(panel, "ms-V", 180)
            target = physical({**BASELINE, "ms-V": 180})
            wait_point(page, "cinema", target)
            page.wait_for_function("q=>Math.abs((window.ZGRFQEnsembleUI?.result?.q??-1)-q)<1e-12", arg=target["q"], timeout=25000)

            # A stage Apply button changes the canonical fields programmatically.
            # Keep Cinema visible, so opening its tab cannot mask a missing event.
            stages = root.locator('[data-ms-sections]')
            if not stages.evaluate("element=>element.open"):
                stages.locator("summary").first.click()
            stage_values = {"U": 2, "V": 100, "r0": 8, "f": .9}
            for key, value in stage_values.items():
                root.locator(f'[name="ms-cooler-{key}"]').fill(str(value))
            root.locator('[data-ms-stage-apply="cooler"]').click()
            target = physical({**BASELINE, **{"ms-" + key: value for key, value in stage_values.items()}})
            wait_point(page, "cinema", target)
            page.wait_for_function("q=>Math.abs((window.ZGRFQEnsembleUI?.result?.q??-1)-q)<1e-12", arg=target["q"], timeout=25000)
            evidence["checks"].append({"case": "programmatic stage Apply updates visible Cinema and ensemble", "result": "PASS"})

            # A genuinely asynchronous evaluated lookup must propagate its final
            # mass/source to the still-visible trajectory, not only its label.
            details = panel.locator('[data-rfq-ion-lookup]')
            if not details.evaluate("element=>element.open"):
                details.locator("summary").click()
            fill(panel, "ms-species", "58Ti+")
            local(panel, "ms-evaluation").select_option("2026")
            panel.locator('[data-rfq-local-fill]').click()
            masses = {}
            for year in ("2026", "2020", "2026"):
                if local(panel, "ms-evaluation").input_value() != year:
                    local(panel, "ms-evaluation").select_option(year)
                expect(panel.locator('[data-rfq-local-source]')).to_contain_text("AME" + year, timeout=30000)
                page.wait_for_function("year=>JSON.stringify(window.ZGRFQCinema?.report?.shared.mass_source||{}).includes('AME'+year)", arg=year, timeout=30000)
                mass = float(local(panel, "ms-mass").input_value())
                assert 57 < mass < 59
                target = physical({**BASELINE, **{"ms-" + key: value for key, value in stage_values.items()}, "ms-mass": mass})
                wait_point(page, "cinema", target)
                page.wait_for_function("m=>Math.abs((window.ZGRFQEnsembleUI?.result?.mass_u??-1)-m)<1e-12", arg=mass, timeout=25000)
                masses[year] = mass
            assert abs(masses["2026"] - masses["2020"]) > 1e-6
            fill(panel, "ms-mass", 100)
            expect(panel.locator('[data-rfq-local-source]')).not_to_contain_text("AME")
            page.wait_for_function("()=>!JSON.stringify(window.ZGRFQCinema?.report?.shared.mass_source||{}).includes('AME')", timeout=25000)
            evidence["checks"].append({"case": "matched evaluated editions and manual mass provenance", "masses_u": masses, "result": "PASS"})

            # Save actual settings, then exercise the programmatic reset/import
            # paths while Cinema remains selected. This section intentionally
            # invokes the existing reset action; the physical-input tests above
            # use only visible controls.
            classic = choose(root, "classic")
            saved = download(page, classic.locator('[data-ms-action="save"]'), "physical-settings", evidence)
            settings = saved.read_bytes()
            panel = choose(root, "cinema")
            root.locator('[data-ms-action="reset"]').evaluate("button=>button.click()")
            wait_point(page, "cinema", physical(BASELINE))
            root.locator('[data-ms-file]').set_input_files({"name": "rfq-settings.json", "mimeType": "application/json", "buffer": settings})
            target = physical({**BASELINE, **{"ms-" + key: value for key, value in stage_values.items()}})
            wait_point(page, "cinema", target)
            page.wait_for_function("q=>Math.abs((window.ZGRFQEnsembleUI?.result?.q??-1)-q)<1e-12", arg=target["q"], timeout=25000)

            # No wait between the real edit and this snapshot: debounce must
            # never leave the previous run available for export under new inputs.
            local(panel, "ms-f").fill("0")
            immediate = page.evaluate("""()=>({
              cinemaCleared:window.ZGRFQCinema?.report===null,
              ensembleCleared:window.ZGRFQEnsembleUI?.result===null,
              motionExportDisabled:document.querySelector('[data-rfx-action="json"][data-rfx-kind="motion"]').disabled,
              motionFrameButtons:document.querySelectorAll('[data-local-panel="motion"] [data-playback-frame]').length,
              cinemaFrameButtons:document.querySelectorAll('[data-rfq-cinema-player] [data-playback-frame]').length,
              ensembleExportDisabled:document.querySelector('[data-rfq-ensemble-csv]').disabled
            })""")
            assert immediate == {"cinemaCleared": True, "ensembleCleared": True, "motionExportDisabled": True,
                                 "motionFrameButtons": 0, "cinemaFrameButtons": 0, "ensembleExportDisabled": True}, immediate
            evidence["checks"].append({"case": "synchronous stale-export invalidation before debounce", "observed": immediate, "result": "PASS"})
            page.wait_for_function("()=>window.ZGRFQCinema?.report===null&&window.ZGRFQEnsembleUI?.result===null", timeout=25000)
            expect(panel.locator('[data-rfq-cinema-2d] svg')).to_have_count(0)
            expect(panel.locator('[data-rfq-cinema-3d] svg')).to_have_count(0)
            expect(root.locator('[data-rfx-action="json"][data-rfx-kind="motion"]')).to_be_disabled()
            expect(ensemble.locator('[data-rfq-ensemble-csv]')).to_be_disabled()
            expect(panel.locator('[data-rfq-cinema-warning]')).to_contain_text("Invalid")
            fill(panel, "ms-f", .9)
            wait_point(page, "cinema", target)
            evidence["checks"].append({"case": "reset/import event propagation and invalid inputs clear stale plots/exports", "result": "PASS"})

            mobile_context = browser.new_context(viewport={"width": 390, "height": 844}, accept_downloads=True, locale="en-US", is_mobile=True)
            mobile = mobile_context.new_page()
            mobile.on("pageerror", lambda error: errors.append(str(error)))
            mobile.goto(BASE + "lab/", wait_until="domcontentloaded", timeout=60000)
            mobile_root = mobile.locator("#rfq-workbench")
            expect(mobile_root).to_be_visible(timeout=30000)
            for kind in ("motion", "cinema"):
                mobile_panel = choose(mobile_root, kind)
                set_baseline(mobile_panel)
                fill(mobile_panel, "ms-V", 180)
                wait_point(mobile, kind, physical({**BASELINE, "ms-V": 180}))
                editor = mobile_panel.locator('[data-rfq-shared-controls]')
                bounds = editor.evaluate("element=>({left:element.getBoundingClientRect().left,right:element.getBoundingClientRect().right,width:document.documentElement.clientWidth,overflow:element.scrollWidth-element.clientWidth})")
                assert bounds["left"] >= -1 and bounds["right"] <= bounds["width"] + 2 and bounds["overflow"] <= 2, bounds
                capture(mobile, mobile_panel, f"rfq-{kind}-controls-mobile.png", evidence, source)
            assert not errors, errors
            mobile_context.close()
            context.close()
            browser.close()
        evidence["status"] = "PASS"
        print("PASS: visible RFQ U/V/f/r0/mass/charge controls, numerical response, shared trajectories, conventions, provenance, programmatic updates and mobile", flush=True)
    except Exception as error:
        evidence["status"] = "FAILED"
        evidence["error"] = str(error)
        raise
    finally:
        evidence["finished_utc"] = dt.datetime.now(dt.timezone.utc).isoformat()
        (ART / "capture-manifest.json").write_text(json.dumps(evidence, ensure_ascii=False, indent=2) + "\n")


if __name__ == "__main__":
    main()
