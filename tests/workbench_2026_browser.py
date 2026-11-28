#!/usr/bin/env python3
"""Real-browser 2026/2020 paired AME/NUBASE mass and isomer regression.

Uses authoritative built static-data files, not synthetic nuclear masses.
Tests hidden Lab/Games tabs by dispatching real form changes through the UI.
Native SIMION and measured calibration are explicitly out of scope.
"""
from __future__ import annotations
import os
from pathlib import Path
from playwright.sync_api import sync_playwright

BASE = os.environ.get("NUCLIDE_E2E_BASE", "http://127.0.0.1:8770/").rstrip("/") + "/"
ART=Path(os.environ.get("NUCLIDE_E2E_ARTIFACTS","chart-2026-browser-evidence"))
ART.mkdir(parents=True,exist_ok=True)

def check_workbench(page,selector,kind):
    wb=page.locator(selector)
    wb.wait_for(state="attached",timeout=20000)
    page.wait_for_function(
        """(sel)=>{const e=document.querySelector(sel);return e?.dataset.activeEvaluation==='2026'
            && !!e.querySelector('.wb-controls select[name=evaluation]')
            && (e.querySelector('[data-ion-info="0"]')?.textContent||'').includes('u/e');}""",
        arg=selector,timeout=35000)
    assert wb.locator('.wb-controls [name=evaluation]').input_value()=='2026'
    assert 'AME2026' in wb.locator('[data-wb-edition-status]').text_content()
    assert 'NUBASE2026' in wb.locator('[data-wb-edition-status]').text_content()
    text=wb.locator('[data-ion-info="0"]').text_content()
    assert 'AME2026' in text and 'u/e' in text,(kind,text)
    if kind=='mr':
        iso=wb.locator('[data-ion-info="1"]').text_content()
        assert 'NUBASE2026' in iso and 'Eₓ' in iso,iso
    # The public model explicitly reports the known omission of full covariance.
    assert 'covariance' in wb.locator('[data-wb-edition-status]').text_content().lower()

    ctrl=wb.locator('.wb-controls [name=evaluation]')
    ctrl.evaluate("(e)=>{e.value='2020';e.dispatchEvent(new Event('change',{bubbles:true}))}")
    page.wait_for_function(
        """(sel)=>{const e=document.querySelector(sel);return e?.dataset.activeEvaluation==='2020'
            && (e.querySelector('[data-ion-info="0"]')?.textContent||'').includes('AME2020');}""",
        arg=selector,timeout=30000)
    assert 'NUBASE2020' in wb.locator('[data-wb-edition-status]').text_content()
    ctrl.evaluate("(e)=>{e.value='2026';e.dispatchEvent(new Event('change',{bubbles:true}))}")
    page.wait_for_function(
        """(sel)=>{const e=document.querySelector(sel);return e?.dataset.activeEvaluation==='2026'
            && (e.querySelector('[data-ion-info="0"]')?.textContent||'').includes('AME2026');}""",
        arg=selector,timeout=30000)
    assert 'AME2026' in wb.locator('[data-wb-edition-status]').text_content()
    if kind=='mr':
        with page.expect_download(timeout=20000) as download:
            wb.locator('[data-wb=mass-audit-csv]').evaluate('(e)=>e.click()')
        file=download.value
        assert '2026' in file.suggested_filename and file.suggested_filename.endswith('.csv')
        body=Path(file.path()).read_text()
        assert 'm_over_abs_q_u_per_e' in body
        assert 'AME2026' in body and 'NUBASE2026' in body
    print("PASS mass workbench",kind,selector,flush=True)

def check_calibrator(page,selector):
    page.wait_for_function(
        """(s)=>{let x=document.querySelector(s);
          return x?.dataset.activeEvaluation==='2026'&&x.zgCal?.state()?.dt;}""",
        arg=selector,timeout=35000)
    cal=page.locator(selector)
    assert cal.locator('[name=cal-evaluation]').input_value()=='2026'
    assert 'AME2026' in cal.locator('[data-cal-edition-status]').text_content()
    year=cal.locator('[name=cal-evaluation]')
    year.evaluate("(e)=>{e.value='2020';e.dispatchEvent(new Event('change',{bubbles:true}))}")
    page.wait_for_function(
        """(s)=>{const x=document.querySelector(s);
          return x?.dataset.activeEvaluation==='2020'&&x.zgCal?.state()?.dt?.source==='AME2020';}""",
        arg=selector,timeout=35000)
    year.evaluate("(e)=>{e.value='2026';e.dispatchEvent(new Event('change',{bubbles:true}))}")
    page.wait_for_function(
        """(s)=>{const x=document.querySelector(s);
          return x?.dataset.activeEvaluation==='2026'&&x.zgCal?.state()?.dt?.source==='AME2026';}""",
        arg=selector,timeout=35000)
    print("PASS calibrator",selector,flush=True)

with sync_playwright() as playwright:
    browser=playwright.chromium.launch(headless=True,args=['--no-sandbox'])
    ctx=browser.new_context(viewport={'width':1380,'height':950},accept_downloads=True)
    for route,workbenches,calibrators in [
        ('lab/',[('#penning-motion','penning'),('#penning-motion-fancier','penning')],
            ['#calibrated-frequencies [data-cal-panel]']),
        ('games/',[('#g-mr-workbench','mr'),('#g-tof-workbench','tof'),('#g-tof-fancier','tof')],
            ['#g-tof-fancier [data-cal-panel]']),
    ]:
        page=ctx.new_page()
        errors=[]
        page.on('pageerror',lambda err:errors.append(str(err)))
        response=page.goto(BASE+route,wait_until='domcontentloaded',timeout=30000)
        assert response is not None and response.status==200,route
        for sel,kind in workbenches:check_workbench(page,sel,kind)
        for sel in calibrators:check_calibrator(page,sel)
        page.screenshot(path=str(ART/('ame2026-'+route.strip('/')+'-workbenches.png')),
                        animations='disabled')
        assert not errors,errors
        page.close()
    browser.close()
