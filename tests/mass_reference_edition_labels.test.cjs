// The selected nuclear evaluation and immutable physical constants have distinct provenance.
const {test}=require('node:test'),assert=require('node:assert/strict');
const fs=require('node:fs'),path=require('node:path');
const root=path.resolve(__dirname,'..'),P=require('../static/js/physics.js');
const file=p=>fs.readFileSync(path.join(root,p),'utf8');
const data=p=>JSON.parse(file('static/data/'+p));
test('constant set is CODATA, not mislabelled with the historic AME2020 dataset',()=>{
 assert.equal(P.C.version,'CODATA2022');
 assert.equal(P.C.uKeV,931494.10372);
 assert.equal(P.constantsFor('2020').uKeV,931494.10242);
 assert.equal(P.catalogue(data('nuclear-states2026.json'),data('ame2026.json')).metadata.mass_edition,'AME2026');
 assert.equal(P.catalogue(data('nuclear-states.json'),data('ame2020.json')).metadata.mass_edition,'AME2020');
 const lab=file('layouts/_shortcodes/lab.html'), L=require('../static/js/lab-calculators.js');
 assert.match(lab,/<option value="2026" selected>AME2026 \/ CODATA2022<\/option>/);
 assert.match(lab,/<option value="2020">AME2020 \/ CODATA2018<\/option>/);
 assert.equal(L.conversionConstants().version,'CODATA2022');
 assert.equal(L.conversionConstants('2020').version,'CODATA2018');
 assert.ok(lab.includes('Trap and resolving calculators use CODATA2022'));
});
test('measured masses compare against the actual selected evaluation, never a frozen AME2020 heading',()=>{
 const html=file('layouts/_partials/zg/measured-masses.html');
 const js=file('static/js/measured-masses-ui.js');
 assert.match(html,/data-nc-mass-evaluation/);
 assert.match(js,/catalog\.metadata\?\.mass_edition/);
 assert.match(js,/editionLabel\.dataset\.evaluation/);
 assert.ok(!/<th>AME2020<\/th>/.test(html));
});
