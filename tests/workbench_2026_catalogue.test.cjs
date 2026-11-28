// Real AME/NUBASE 2026 data regression and public-template edition coupling.
const {test}=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs'),path=require('node:path');
const P=require('../static/js/physics.js');
const root=path.resolve(__dirname,'..');
const read=file=>JSON.parse(fs.readFileSync(path.join(root,'static/data',file),'utf8'));
const content=file=>fs.readFileSync(path.join(root,file),'utf8');
const newCat=P.catalogue(read('nuclear-states2026.json'),read('ame2026.json'));
const oldCat=P.catalogue(read('nuclear-states.json'),read('ame2020.json'));
const near=(a,b,t=1e-9)=>assert.ok(Math.abs(a-b)<=t,String(a)+' != '+String(b));
test('all three mass workbenches and shared calibrator load 2026 mass + state together',()=>{
 const w=content('layouts/_partials/zg/measurement-workbench.html');
 const c=content('layouts/_partials/zg/calibration-panel.html');
 for(const text of [w,c]){
   assert.match(text,/data-catalogue="\{\{ "data\/nuclear-states2026\.json"/);
   assert.match(text,/data-ame="\{\{ "data\/ame2026\.json"/);
   assert.match(text,/data-catalogue-2020="\{\{ "data\/nuclear-states\.json"/);
   assert.match(text,/data-ame-2020="\{\{ "data\/ame2020\.json"/);
 }
 assert.match(c,/name="cal-evaluation"/);
 assert.match(c,/value="2026" selected/);
 const js=content('static/js/workbenches.js'),cal=content('static/js/calibration.js');
 assert.match(js,/P\.evaluationSources\(root,y\)/);
 assert.match(cal,/P\.evaluationSources\(el,year\)/);
 assert.match(js,/fresh\.metadata\.mass_edition/);
 assert.match(cal,/fresh\.metadata\.state_edition/);
 assert.match(js,/const gen=\+\+editionGeneration/);
 assert.match(cal,/const request=\+\+generation/);
});
test('isomer mass and m/q derived from real NUBASE2026 excitation, with uncertainty flags',()=>{
 for(const cat of [newCat,oldCat]){
   const g=cat.resolve('133Xe'),m=cat.resolve('133Xem');
   const delta=P.combine([1,m.value],[-1,g.value]);
   const e=m.atoms[0].state.excitation;
   near(delta.v*P.C.uKeV,e.value,1e-6);
   near(delta.e,e.uncertainty/P.C.uKeV,1e-14);
   assert.ok(m.ionMassU>g.ionMassU);
   const q2=cat.resolve('133Xem',{q:2});
   const x=P.massToCharge(q2);
   near(x.massOverChargeUe,q2.ionMassU/2,1e-13);
   if(q2.e==null)assert.equal(x.sigmaMassOverChargeUe,null);
   else near(x.sigmaMassOverChargeUe,q2.e/(2*P.C.uKeV),1e-13);
   assert.ok(q2.source.includes(cat.metadata.state_edition));
   assert.equal(x.signedCharge,2);
 }
 assert.equal(newCat.metadata.mass_edition,'AME2026');
 assert.equal(oldCat.metadata.mass_edition,'AME2020');
 assert.throws(()=>P.catalogue(read('nuclear-states2026.json'),read('ame2020.json')),/Mixed/);
});
test('MR-TOF figure, JSON, CSV and calibration outputs retain evaluated source and m/q',()=>{
 const wb=content('static/js/workbenches.js'),cal=content('static/js/calibration.js');
 for(const token of ['mass-audit-csv','m_over_abs_q_u_per_e','sigma_m_over_q_u_per_e',
  'mass_edition','state_edition','P.massToCharge','data-wb-edition-status']){
   assert.ok(wb.includes(token),'MR/TOF/Penning missing '+token);
 }
 for(const token of ['cal-evaluation','m_over_q_u_per_e','sigma_m_over_q_u_per_e',
  'mass_edition','state_edition','P.massToCharge','data-cal-edition-status']){
   assert.ok(cal.includes(token),'calibration missing '+token);
 }
 assert.ok(!wb.includes("P.load(root.dataset.catalogue, root.dataset.ame)"));
 assert.ok(!cal.includes('dt.source = opts().massSource === "ame" ? "AME2020"'));
});
test('2026 data are not silently replaced with the rich 2020-only detail card',()=>{
 const wb=content('static/js/workbenches.js'),html=content('layouts/_partials/zg/measurement-workbench.html');
 assert.match(wb,/if\(edition==='2026'\)/);
 assert.match(wb,/AME2026 ME \(keV\)/);
 assert.match(wb,/data-ame-reference-2020/);
 assert.match(html,/data-ame-reference-2020/);
 assert.ok(!html.includes('data-ame-reference="{{'));
});
