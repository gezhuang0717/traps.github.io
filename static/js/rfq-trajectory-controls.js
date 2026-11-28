/* Local editors mirror the unique canonical RFQ inputs. No second model/state. */
(function(host){'use strict';
if(typeof document==='undefined')return;
const root=document.querySelector('#rfq-workbench'),H=host.ZGRFQWorkbench,M=host.ZGMathieu;
if(!root||!H||!M)return;
const editors=[...root.querySelectorAll('[data-rfq-shared-controls]')];
const field=name=>root.querySelector('[name="'+name+'"]');
const number=name=>{const text=field(name)?.value;if(!text?.trim()||!Number.isFinite(Number(text)))throw Error(name);return Number(text);};
const nice=x=>Number(x.toPrecision(7)).toString(),zh=root.dataset.lang==='zh';
function sync(){
  const direct=field('ms-mode').value==='direct';
  for(const editor of editors){
    editor.querySelectorAll('[data-rfq-shared-field]').forEach(proxy=>{
      const name=proxy.dataset.rfqSharedField,canonical=field(name);
      if(canonical&&proxy.value!==canonical.value)proxy.value=canonical.value;
      proxy.disabled=direct&&['ms-U','ms-V','ms-voltage-convention'].includes(name);
    });
    editor.querySelectorAll('[data-rfq-local-direct]').forEach(e=>{e.hidden=!direct;});
    editor.querySelector('[data-rfq-local-mode-note]').textContent=direct?
      (zh?'直接 a、q 模式：电压不参与计算。选择“电压 → a、q”可扫描电压、质量、频率和孔径。':'Direct a, q mode: voltages do not drive the calculation. Choose “Voltages → a, q” to explore voltage, mass, frequency and aperture changes.'):
      (zh?'电压模式：a、q 由当前电压和离子参数计算。':'Voltage mode: a and q are calculated from the current voltages and ion parameters.');
    const output=editor.querySelector('[data-rfq-local-point]');
    try{
      const peak=direct?null:H.toRodPeak(number('ms-V'),field('ms-voltage-convention').value);
      const p=direct?{a:number('ms-a'),q:number('ms-q')}:
        M.parameters(number('ms-mass'),number('ms-charge'),number('ms-U'),peak,number('ms-r0'),number('ms-f'));
      output.textContent='a = '+nice(p.a)+' · q = '+nice(p.q)+(direct?'':' · Vrod,peak = '+nice(peak)+' V');
      output.dataset.a=String(p.a);output.dataset.q=String(p.q);
    }catch(_){output.textContent=zh?'参数无效，请检查输入。':'Invalid parameters; check the inputs.';delete output.dataset.a;delete output.dataset.q;}
    editor.querySelector('[data-rfq-local-source]').textContent=root.querySelector('[data-ms-source]')?.textContent||'';
  }
}
for(const editor of editors)for(const type of ['input','change'])editor.addEventListener(type,event=>{
  const proxy=event.target.closest?.('[data-rfq-shared-field]');if(!proxy)return;
  event.stopPropagation();
  const name=proxy.dataset.rfqSharedField,canonical=field(name);if(!canonical)return;
  canonical.value=proxy.value;
  if(name==='ms-mode')field('ms-geometry').value='linear';
  canonical.dispatchEvent(new Event(type,{bubbles:true}));
  sync();
});
for(const editor of editors)editor.addEventListener('click',event=>{
  if(!event.target.closest?.('[data-rfq-local-fill]'))return;
  event.stopPropagation();root.querySelector('[data-ms-action="fill"]')?.click();
});
root.addEventListener('rfq:statechange',sync);
root.addEventListener('input',event=>{if(event.target.name?.startsWith('ms-'))sync();});
root.addEventListener('change',event=>{if(event.target.name?.startsWith('ms-'))sync();});
sync();
})(typeof window==='object'?window:globalThis);
