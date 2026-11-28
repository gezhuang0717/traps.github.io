#!/usr/bin/env python3
"""Real-browser 2026/2020 paired AME/NUBASE mass and isomer regression.

Uses authoritative built static-data files, not synthetic nuclear masses.
Tests hidden Lab/Games tabs by dispatching real form changes through the UI.
Native SIMION and measured calibration are explicitly out of scope.
"""
from __future__ import annotations
import os
import json
import math
import csv
import io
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
    if kind=='mr':
        with page.expect_download(timeout=20000) as download:
            wb.locator('[data-wb=json]').evaluate('(e)=>e.click()')
        exported=json.loads(Path(download.value.path()).read_text())
        assert exported['evaluation']=='2020'
        assert 'AME2020' in exported['assumptions'][0]
        assert 'AME2026' not in exported['assumptions'][0]
        with page.expect_download(timeout=20000) as download:
            wb.locator('[data-wb=figure-csv]').first.evaluate('(e)=>e.click()')
        csv=Path(download.value.path()).read_text()
        assert 'mass_edition' in csv and 'state_edition' in csv
        assert 'AME2020' in csv and 'NUBASE2020' in csv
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
    parent=cal.evaluate("(e)=>e.closest('[data-workbench]')?.id||null")
    year=cal.locator('[name=cal-evaluation]')
    year.evaluate("(e)=>{e.value='2020';e.dispatchEvent(new Event('change',{bubbles:true}))}")
    page.wait_for_function(
        """(s)=>{const x=document.querySelector(s);
          return x?.dataset.activeEvaluation==='2020'&&x.zgCal?.state()?.dt?.source==='AME2020';}""",
        arg=selector,timeout=35000)
    if parent:
        page.wait_for_function(
            """(id)=>{const e=document.getElementById(id);return e?.dataset.activeEvaluation==='2020'
              && e.querySelector('.wb-controls [name=evaluation]').value==='2020'
              && (e.querySelector('[data-ion-info=\"0\"]')?.textContent||'').includes('AME2020');}""",arg=parent)
    year.evaluate("(e)=>{e.value='2026';e.dispatchEvent(new Event('change',{bubbles:true}))}")
    page.wait_for_function(
        """(s)=>{const x=document.querySelector(s);
          return x?.dataset.activeEvaluation==='2026'&&x.zgCal?.state()?.dt?.source==='AME2026';}""",
        arg=selector,timeout=35000)
    if parent:
        page.wait_for_function("(id)=>document.getElementById(id)?.dataset.activeEvaluation==='2026'",arg=parent)
        # Delay completion after the embedded calibrator has changed, to prove
        # the old plot cannot be exported under the newly selected evaluation.
        cal.evaluate("""(e)=>{const original=e.zgCal.setEvaluation;
          e.zgCal.setEvaluation=async y=>{await original(y);window.__calPending=true;
            await new Promise(resolve=>window.__releaseCalibration=resolve);};
          window.__restoreCalibration=()=>{e.zgCal.setEvaluation=original;};}""")
        wb=page.locator('#'+parent)
        wb.locator('.wb-controls [name=evaluation]').evaluate("(e)=>{e.value='2020';e.dispatchEvent(new Event('change',{bubbles:true}))}")
        page.wait_for_function('()=>window.__calPending===true',timeout=30000)
        assert wb.locator('.wb-plots').evaluate('(e)=>e.hidden')
        assert wb.locator('[data-wb=figure-csv]').first.is_disabled()
        page.evaluate("()=>{window.__unexpectedExport=0;window.__originalCSV=window.zgExport.csv;window.zgExport.csv=()=>{window.__unexpectedExport++;};}")
        wb.locator('[data-wb=figure-csv]').first.evaluate("(e)=>e.dispatchEvent(new MouseEvent('click',{bubbles:true}))")
        assert page.evaluate('()=>window.__unexpectedExport')==0
        page.evaluate("()=>{window.zgExport.csv=window.__originalCSV;window.__restoreCalibration();window.__releaseCalibration();}")
        page.wait_for_function("(id)=>{const e=document.getElementById(id);return e?.dataset.activeEvaluation==='2020'&&!e.querySelector('.wb-plots').hidden;}",arg=parent)
        wb.locator('.wb-controls [name=evaluation]').evaluate("(e)=>{e.value='2026';e.dispatchEvent(new Event('change',{bubbles:true}))}")
        page.wait_for_function("(id)=>{const e=document.getElementById(id);return e?.dataset.activeEvaluation==='2026'&&!e.querySelector('.wb-plots').hidden;}",arg=parent)
        # An enabled invalid calibrator must not silently generate/export ideal-trap results.
        enabled=cal.locator('[name=cal-on]');was_enabled=enabled.is_checked()
        enabled.evaluate("(e)=>{e.checked=true;e.dispatchEvent(new Event('change',{bubbles:true}))}")
        with page.expect_download(timeout=20000) as download:
            wb.locator('[data-wb=json]').evaluate('(e)=>e.click()')
        saved=json.loads(Path(download.value.path()).read_text())
        assert saved['calibration']['evaluation']=='2026'
        calibrant=saved['calibration']['trap2_precision']['calibrants'][0]
        assert calibrant['mass_source']=='AME2026'
        assert calibrant['nu_c_Hz']>0 and calibrant['ion_mass_u']>0
        nc=cal.locator('[data-trap-table="2"] [name=c-nc]').first
        original=nc.input_value()
        nc.evaluate("(e)=>{e.value='0';e.dispatchEvent(new Event('input',{bubbles:true}))}")
        wb=page.locator('#'+parent)
        assert wb.locator('.wb-error').evaluate('(e)=>!e.hidden')
        assert wb.locator('[data-wb=json]').is_disabled()
        nc.evaluate("(e,v)=>{e.value=v;e.dispatchEvent(new Event('input',{bubbles:true}))}",original)
        enabled.evaluate("(e,v)=>{e.checked=v;e.dispatchEvent(new Event('change',{bubbles:true}))}",was_enabled)
        assert not wb.locator('[data-wb=json]').is_disabled()
    print("PASS calibrator",selector,flush=True)

def check_penning_polarity(page):
    wb=page.locator('#penning-motion')
    enabled=wb.locator('[name=cal-on]')
    if enabled.count():enabled.evaluate("(e)=>{e.checked=false;e.dispatchEvent(new Event('change',{bubbles:true}))}")
    def set_control(name,value):
        wb.locator('.wb-controls [name="'+name+'"]').evaluate("(e,v)=>{e.value=String(v);e.dispatchEvent(new Event('change',{bubbles:true}))}",value)
    set_control('duration',0.1)
    set_control('ion-0','133Cs')
    set_control('voltage',100)
    def exported():
        with page.expect_download(timeout=20000) as download:
            wb.locator('[data-wb=json]').evaluate('(e)=>e.click()')
        data=json.loads(Path(download.value.path()).read_text())
        with page.expect_download(timeout=20000) as download:
            wb.locator('[data-wb=csv]').evaluate('(e)=>e.click()')
        rows=list(csv.reader(io.StringIO(Path(download.value.path()).read_text(encoding='utf-8-sig'))))
        return data,[float(v) for v in rows[2]]
    positive,a=exported()
    set_control('ion-0','133Cs-')
    assert 'Unconfined' in wb.locator('.wb-summary').text_content()
    assert wb.locator('[data-plot=trajectory]').evaluate('(e)=>e._series.length')==0
    set_control('voltage',-100)
    negative,b=exported()
    assert positive['modelResult']['stable'] and negative['modelResult']['stable']
    assert a[2]<0<b[2],(a,b)
    for result,point in [(positive,a),(negative,b)]:
        p=result['parameters'];f=result['modelResult'];sign=result['ions'][0]['sign'];t=point[0]
        expected=p['y0']-sign*(p['rp']*math.sin(2*math.pi*f['np']*t)+p['rm']*math.sin(2*math.pi*f['nm']*t))
        assert math.isclose(point[2],expected,rel_tol=1e-11,abs_tol=1e-12)
    # Transfer of confinement from unchanged positive-calibrant DC is invalid.
    cal=wb.locator('[data-cal-panel]')
    if cal.count():
        cal.locator('[name=cal-on]').evaluate("(e)=>{e.checked=true;e.dispatchEvent(new Event('change',{bubbles:true}))}")
        assert 'Opposite charge polarity' in wb.locator('.wb-summary').text_content()
        cal.locator('[name=cal-on]').evaluate("(e)=>{e.checked=false;e.dispatchEvent(new Event('change',{bubbles:true}))}")
    set_control('ion-0','133Cs');set_control('voltage',100);set_control('duration',50)
    fancy=page.locator('#penning-motion-fancier')
    fancy.locator('[name=cal-on]').evaluate("(e)=>{e.checked=true;e.dispatchEvent(new Event('change',{bubbles:true}))}")
    fancy.locator('.wb-controls [name=ion-0]').evaluate("(e)=>{e.value='133Cs-';e.dispatchEvent(new Event('change',{bubbles:true}))}")
    assert 'Opposite charge polarity' in fancy.locator('.wb-summary').text_content()
    with page.expect_download(timeout=20000) as download:
        fancy.locator('[data-wb=json]').evaluate('(e)=>e.click()')
    incompatible=json.loads(Path(download.value.path()).read_text())['modelResult']
    assert incompatible['nc']>0 and incompatible['stable'] is False
    assert incompatible['np'] is None and incompatible['nm'] is None and incompatible['nz'] is None
    fancy.locator('.wb-controls [name=ion-0]').evaluate("(e)=>{e.value='133Cs';e.dispatchEvent(new Event('change',{bubbles:true}))}")
    print('PASS Penning signed rotation, reversed DC and confinement polarity',flush=True)

def check_primary_calculator(page):
    calc=page.locator('[data-cyclotron]')
    year=calc.locator('[name=cyclotron-evaluation]')
    assert year.input_value()=='2026'
    assert calc.locator('[name=cyclotron-policy]').input_value()=='saved-only'
    species=calc.locator('[name=cyclotron-species-1]')
    species.evaluate("(e)=>{e.value='133Xem';e.dispatchEvent(new Event('input',{bubbles:true}))}")
    calc.locator('[name=cyclotron-sigma-B]').evaluate("(e)=>{e.value='0';e.dispatchEvent(new Event('input',{bubbles:true}))}")
    calc.get_by_role('button',name='Calculate all rows',exact=True).evaluate('(e)=>e.click()')
    page.wait_for_function("()=>document.querySelector('[data-cyclotron-rows]')?.textContent.includes('aebceb')",timeout=35000)
    info=calc.locator('[data-cyclotron-rows]').text_content()
    assert 'AME2026' in info and 'NUBASE2026' in info and '133Xe[m]' in info
    year.evaluate("(e)=>{e.value='2020';e.dispatchEvent(new Event('change',{bubbles:true}))}")
    page.wait_for_function("()=>document.querySelector('[data-cyclotron-rows]')?.textContent.includes('abddaf')",timeout=35000)
    year.evaluate("(e)=>{e.value='2026';e.dispatchEvent(new Event('change',{bubbles:true}))}")
    page.wait_for_function("()=>document.querySelector('[data-cyclotron-rows]')?.textContent.includes('aebceb')",timeout=35000)
    # Converter refills from the current reaction table, while an explicit own edit remains authoritative.
    isotope=page.locator('[name=converter-isotope]')
    isotope.evaluate("(e)=>{e.value='133Cs';e.dispatchEvent(new Event('input',{bubbles:true}))}")
    page.locator('[name=converter-isotope-use-ame]').evaluate("(e)=>{e.checked=true;e.dispatchEvent(new Event('change',{bubbles:true}))}")
    page.wait_for_function("()=>document.querySelector('.zg-ame-card')?.dataset.evaluation==='2026'",timeout=35000)
    card=page.locator('.zg-ame-card').text_content()
    assert 'AME2026' in card and '-88070.944' in card
    page.locator('#zg-u-v').evaluate("(e)=>{e.value='12';e.dispatchEvent(new Event('input',{bubbles:true}))}")
    assert not page.locator('[name=converter-isotope-use-ame]').is_checked()
    assert page.locator('#zg-u-v').input_value()=='12'
    print('PASS primary cyclotron and Lab AME2026 reference controls',flush=True)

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
        if route=='lab/':check_primary_calculator(page)
        for sel,kind in workbenches:check_workbench(page,sel,kind)
        for sel in calibrators:check_calibrator(page,sel)
        if route=='lab/':check_penning_polarity(page)
        page.screenshot(path=str(ART/('ame2026-'+route.strip('/')+'-workbenches.png')),
                        animations='disabled')
        assert not errors,errors
        page.close()
    browser.close()
