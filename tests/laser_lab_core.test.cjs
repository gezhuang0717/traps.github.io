const {test}=require('node:test'),assert=require('node:assert/strict'),L=require('../static/js/laser-lab-core.js');
const near=(a,b,r)=>assert.ok(Math.abs(a-b)<=r*Math.max(1e-300,Math.abs(b)),`${a} vs ${b}`);
test('6j symbols: known values and orthogonality',()=>{near(L.sixJ(1,1,1,1,1,1),1/6,1e-12);near(L.sixJ(.5,.5,1,.5,.5,1),1/6,1e-12);near(L.sixJ(2,2,2,2,2,2),-3/70,1e-12);
  let s=0;for(let x=0;x<=3;x++)s+=(2*x+1)*(2*2+1)*L.sixJ(1.5,1.5,x,1.5,1.5,2)**2;near(s,1,1e-12);});
test('87Rb D2: hyperfine splittings and textbook relative line strengths',()=>{
  const g=L.levels(1.5,.5,3417.341305452145,0),e=L.levels(1.5,1.5,84.7185,12.4965);near(g[1].e-g[0].e,6834.682610904,1e-10);
  near(e[3].e-e[2].e,266.65,1e-4);near(e[2].e-e[1].e,156.947,1e-3);near(e[1].e-e[0].e,72.218,1e-3); // Steck: 266.650, 156.947, 72.2180 MHz
  const l=L.lines({I:1.5,Jl:.5,Ju:1.5,Al:3417.34,Au:84.7185,Bu:12.4965}),S=(a,b)=>l.find(o=>o.Fl===a&&o.Fu===b).s;assert.equal(l.length,6);
  near(S(2,3)/S(2,2),(7/10)/(1/4)*1,1e-9);near(S(2,3)/S(2,1),14,1e-9);near(S(1,2)/S(1,0),(5/12)/(1/6),1e-9);near(l.filter(o=>o.Fl===2).reduce((a,o)=>a+o.s,0),5/8,1e-9);});
test('centre of gravity is the centroid and a spinless nucleus has one line',()=>{const l=L.lines({I:3.5,Jl:.5,Ju:1.5,Al:-806.4,Au:-31.9,Bu:-6.7,centroid:123});near(l.reduce((a,o)=>a+o.s*o.x,0),123,1e-9);const z=L.lines({I:0,Jl:.5,Ju:1.5,centroid:5});assert.equal(z.length,1);assert.equal(z[0].x,5);});
test('Voigt profile: unit area, exact limits and direct convolution',()=>{
  for(const [g,l] of [[10,1],[10,.01],[10,10],[3,20],[10,3]]){let a=0;for(let x=-4000;x<4000;x+=.1)a+=L.voigt(x,g,l)*.1;near(a+2*l/2/Math.PI/4000,1,3e-4);
    const s=g/2.3548200450309493;for(const x of [0,3,8,15,30]){let c=0;const n=40000,w=9*s;for(let i=0;i<=n;i++){const u=-w+2*w*i/n;c+=Math.exp(-u*u/2/s/s)/(s*Math.sqrt(2*Math.PI))*l/2/Math.PI/((x-u)**2+l*l/4)*2*w/n;}if(l>=1)near(L.voigt(x,g,l),c,1e-3);}}
  near(L.voigt(0,10,0),2.3548200450309493/10/Math.sqrt(2*Math.PI),1e-4);near(L.voigt(2,0,4),4/2/Math.PI/8,1e-12);});
test('fast beam: Doppler tuning is exact, invertible, and compresses the energy spread',()=>{
  for(const anti of [false,true]){const b=L.beam({nuTHz:761.905,massU:39.96,volt:30000,anti});near(b.toMHz(30000)+1,1,1e-5);for(const x of [-2000,500,3000])near(b.toMHz(b.toVolt(x)),x,1e-3);near((b.toMHz(30001)-b.toMHz(29999))/2,b.slope,3e-3);}
  near(L.beamWidth(761.905,39.96,1,30000,1),16.12,2e-3);assert.ok(L.gasWidth(761.905,39.96,300)>1200);near(L.beamWidth(500,100,1,60000,2)/L.beamWidth(500,100,1,30000,2),Math.SQRT1_2,1e-12);});
test('isotope shift of 48Ca+ in the D2 line follows from published factors',()=>{const m0=39.962590851-L.ME_U,m=47.952522654-L.ME_U,v=L.isotopeShift({K:761.905*L.ME_U*1000-8.8,F:-276,m,m0,dr2:3.4771**2-3.4776**2});assert.ok(Math.abs(v-1707)<12,`${v}`);near(L.radiusChange({K:409,F:-276,m,m0,shift:L.isotopeShift({K:409,F:-276,m,m0,dr2:.2})}),.2,1e-9);});
test('spectrum fit returns A, B and centroid without bias and with honest uncertainties',()=>{
  let seed=3;const r=()=>{seed=(seed+0x6D2B79F5)>>>0;let v=seed;v=Math.imul(v^v>>>15,v|1);v^=v+Math.imul(v^v>>>7,v|61);return((v^v>>>14)>>>0)/4294967296;},po=m=>{let k=0,p=Math.exp(-m),s=p,x=r();while(x>s&&k<2000){k++;p*=m/k;s+=p;}return k;};
  const xs=Array.from({length:240},(_,i)=>-2200+i*20),model=p=>{const f=L.spectrum(L.lines({I:3.5,Jl:.5,Ju:1.5,Al:p[0],Au:p[1],Bu:p[2],centroid:p[3]}),50,23);return xs.map(x=>p[5]+p[4]*f(x));},truth=[-806.4,-31.9,-6.7,40,40000,3],pull=[[],[],[],[]];
  const mu=model(truth);for(let i=0;i<25;i++){const f=L.fitCounts(mu.map(po),model,[-790,-29,0,60,30000,5],[1,.5,1,1,100,.05],[,,,,1,1e-3]);assert.ok(f.done);for(let k=0;k<4;k++)pull[k].push((f.p[k]-truth[k])/f.e[k]);}
  for(const a of pull){const m=a.reduce((x,y)=>x+y)/a.length,s=Math.sqrt(a.reduce((x,y)=>x+(y-m)**2,0)/(a.length-1));assert.ok(Math.abs(m)<.7&&s>.6&&s<1.45,`${m} ${s}`);}});
test('sideband cooling: Doppler limit, resolved limit and the population rate equation',()=>{
  const wide=L.sideband({massU:40,lambdaNm:397,gammaMHz:23,trapMHz:.05,detuningMHz:-11.5,s:1e-4,alpha:1}),T=L.temperature(wide.n,.05);near(T,L.dopplerK(23),.01); // isotropic-axis case: k_B T = hbar Gamma / 2
  const r=L.sideband({massU:40,lambdaNm:729,gammaMHz:.02,trapMHz:2,detuningMHz:-2,s:1e-3});near(r.n,r.limit,1e-3);assert.ok(r.eta>.05&&r.eta<.08);
  const q=L.sideband({massU:40,lambdaNm:729,gammaMHz:.5,trapMHz:1,detuningMHz:-1,s:.01}),N=120;let p=L.thermal(5,N);const t=1/q.rate,dt=t/4000;for(let i=0;i<4000;i++){const o=p;p=o.map((v,n)=>v+dt*(q.Am*((n+1)*(o[n+1]||0)-n*v)+q.Ap*(n*(o[n-1]||0)-(n+1)*v)));}near(p.reduce((a,v,n)=>a+n*v,0),L.nAt(q,5,t),2e-3);near(p[0],1/(1+L.nAt(q,5,t)),2e-3);
  assert.equal(L.sideband({massU:40,lambdaNm:397,gammaMHz:23,trapMHz:1,detuningMHz:5,s:.1}).n,Infinity);});
test('two-ion crystal: textbook modes for equal ions, unequal masses and charges',()=>{
  const e=L.twoIons({m1:40,m2:40,trapMHz:1});near(e.low.MHz,1,1e-9);near(e.high.MHz,Math.sqrt(3),1e-9);near(e.low.part,.5,1e-9);
  const mu=100/40,u=L.twoIons({m1:40,m2:100,trapMHz:1}),R=Math.sqrt(1+1/mu/mu-1/mu);near(u.low.MHz**2,1+1/mu-R,1e-9);near(u.high.MHz**2,1+1/mu+R,1e-9);near(u.low.part+u.high.part,1,1e-12);
  const h=L.twoIons({m1:9.012,m2:40,q2:13,trapMHz:1}),k=1;near((h.z2-h.z1),h.distance,1e-12);near(-h.z1/h.z2,13,1e-9);near(L.twoIons({m1:40,m2:40,trapMHz:1}).distance,5.6e-6,.01);});
