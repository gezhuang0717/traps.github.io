#!/usr/bin/env python3
"""Real browser test: Games source edition and nuclear ion physics from verified AMDC data."""
import hashlib,json,os,pathlib,re
from urllib.parse import parse_qs,urljoin,urlsplit
from playwright.sync_api import sync_playwright
BASE=os.getenv("GAMES_E2E_BASE","http://127.0.0.1:8771/").rstrip("/")+"/"
ART=pathlib.Path(os.getenv("GAMES_E2E_ARTIFACTS","games2026-browser-evidence"))
ART.mkdir(parents=True,exist_ok=True)
def assert_sources(page, games, edition):
 """Check actual source paths and SHA-256 cache keys, not raw URL suffixes."""
 assert edition in ("2020", "2026")
 catalogue = "nuclear-states2026.json" if edition == "2026" else "nuclear-states.json"
 for attr, name in (("data-src", f"nubase{edition}.json"),
                    ("data-ame", f"ame{edition}.json"),
                    ("data-catalogue", catalogue)):
  raw = games.get_attribute(attr)
  assert raw, (attr, edition)
  url = urljoin(page.url, raw)
  parts = urlsplit(url)
  assert parts.path.endswith("/data/" + name), (attr, url, edition)
  versions = parse_qs(parts.query).get("v", [])
  assert len(versions) == 1 and re.fullmatch(r"[a-f0-9]{64}", versions[0]), (attr, url)
  response = page.request.get(url, timeout=30000)
  assert response.ok, (attr, response.status, url)
  assert hashlib.sha256(response.body()).hexdigest() == versions[0], (attr, url, "stale or invalid cache key")

with sync_playwright() as p:
 browser=p.chromium.launch(headless=True,args=["--no-sandbox"])
 desktop=browser.new_context(viewport={"width":1360,"height":980},locale="en-US")
 page=desktop.new_page()
 errors=[]
 page.on("pageerror",lambda e:errors.append(str(e)))
 page.goto(BASE+"games/",wait_until="domcontentloaded",timeout=30000)
 games=page.locator("[data-games]");games.wait_for(state="visible")
 assert_sources(page, games, "2026")
 assert games.locator("[data-games-edition]").input_value()=="2026"
 assert games.locator("[data-games-source-status]").inner_text().startswith("AME2026 + NUBASE2026")
 page.wait_for_function("()=>document.querySelectorAll('#g-hl .g-nuc').length===2",timeout=30000)
 assert "NUBASE2026" in games.locator("#g-hl > p.zg-muted").inner_text()
 # The three data files must be a single coherent 2026 set.
 source=page.evaluate("""async()=>{
   const r=document.querySelector('[data-games]');
   const files=await Promise.all(['ame','src','catalogue'].map(k=>fetch(r.dataset[k]).then(x=>x.json())));
   return {mass:files[0].metadata.name,state:files[2].source.name,
      masses:files[0].rows.length,nuclides:files[1].rows.length,
      physics:!!window.ZGPhysics};
 }""")
 assert source['mass']=="AME2026",source
 assert source['state']=="NUBASE2026",source
 assert source['masses']==3723 and source['nuclides']==3725,source
 assert source['physics'] is True
 assert games.locator("#g-hl [data-pick]").count()==2
 games.locator("#g-hl [data-pick=a]").click()
 assert "Score" in games.locator("#g-hl .g-msg").inner_text()
 page.screenshot(path=str(ART/"games2026-desktop.png"),animations="disabled")
 # No silent 2026 values with historical 2020 labels: full page reload.
 games.locator("[data-games-edition]").select_option("2020")
 page.wait_for_url(re.compile(r"evaluation=2020"),timeout=25000)
 older=page.locator("[data-games]")
 older.wait_for(state="visible")
 page.wait_for_function("()=>document.querySelectorAll('#g-hl .g-nuc').length===2",timeout=30000)
 assert older.get_attribute("data-active-evaluation")=="2020"
 assert_sources(page, older, "2020")
 assert "NUBASE2020" in older.locator("#g-hl > p.zg-muted").inner_text()
 assert "AME2020" in older.locator("[data-games-source-status]").inner_text()
 assert "/ame2020/" in older.locator("[data-games-source-link]").get_attribute("href")
 page.screenshot(path=str(ART/"games2020-historical.png"),animations="disabled")
 # Switch back to 2026 without changing the user's other query strings.
 older.locator("[data-games-edition]").select_option("2026")
 page.wait_for_url(lambda u:"evaluation=2020" not in u,timeout=25000)
 now=page.locator("[data-games]")
 page.wait_for_function("()=>document.querySelectorAll('#g-hl .g-nuc').length===2",timeout=30000)
 assert now.get_attribute("data-active-evaluation")=="2026"
 assert_sources(page, now, "2026")
 # Responsive layout stays inside a 390-pixel mobile screen.
 mobile=browser.new_context(viewport={"width":390,"height":850},device_scale_factor=1)
 m=mobile.new_page();mobile_errors=[]
 m.on("pageerror",lambda e:mobile_errors.append(str(e)))
 m.goto(BASE+"games/",wait_until="domcontentloaded",timeout=30000)
 game=m.locator("[data-games]")
 page.wait_for_timeout(350)
 m.wait_for_function("()=>document.querySelectorAll('#g-hl .g-nuc').length===2",timeout=30000)
 assert game.locator("[data-games-edition]").input_value()=="2026"
 assert game.locator("#g-hl").is_visible()
 m.screenshot(path=str(ART/"games2026-mobile.png"),animations="disabled")
 assert not errors,errors
 assert not mobile_errors,mobile_errors
 print("PASS: Games evaluated AME2026/NUBASE2026 with actual mass/state counts, 2020 historical switch, quiz and mobile browser",flush=True)
 browser.close()
