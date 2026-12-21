// Automated reproducibility tests for the MCWD exhibit tools.
// Runs the page's own calculator code against a minimal DOM stub and
// compares outputs with values computed independently from State data.
import fs from 'node:fs';
const html=fs.readFileSync(process.argv[2],'utf8');
const scripts=[...html.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(m=>m[1]);
const all=scripts[scripts.length-1];const code=all.slice(all.indexOf('{\nconst $=s=>document.querySelector(s),f1=n=>n.toLocaleString'));
const els={};
const mk=id=>els[id]||(els[id]={id,value:'',textContent:'',innerHTML:'',href:'',style:{},firstChild:{textContent:''},setAttribute(){},addEventListener(){}});
const init={'#o-pop':'38377','#o-gpcd':'split','#o-lef':'0.80','#o-cii':'103.007','#o-wl':'61.473','#o-use':'839.603',
 '#c-tot':'789','#c-done':'286','#c-start':'2027-03','#k-n':'100','#k-inc':'1000','#k-adm':'200','#k-sav':'20000','#k-life':'10','#k-dr':'3'};
for(const [k,v] of Object.entries(init)) mk(k).value=v;
const btns={};
const document={querySelector:s=>mk(s),querySelectorAll:s=>{
 const m=s.match(/^#t-obj \.presets button$/);
 if(m) return ['fy25','y27','y30','y35','y40'].map(p=>btns[p]||(btns[p]={dataset:{p},setAttribute(){},addEventListener(e,f){this.click=f}}));
 return [];}};
const fns={};
const wrapped=code.replace(/^\{/,'').replace(/\}\s*$/,'')+';return {obj,cii,cost};';
Object.assign(fns,new Function('document',wrapped)(document));
let pass=0,fail=0;const rows=[];
const check=(name,got,exp)=>{const ok=got===exp;ok?pass++:fail++;rows.push([name,exp,got,ok?'PASS':'FAIL'])};
const run=(p)=>{btns[p].click();return [els['#o-obj'].textContent,els['#o-mar'].textContent,els['#o-pct'].textContent]};
const exp={fy25:['1,019.4','552 AF','82.4%'],y27:['962.9','378 AF','87.2%'],y30:['892.9','163 AF','94.0%'],y35:['863.1','72 AF','97.3%'],y40:['849.1','29 AF','98.9%']};
for(const p of Object.keys(exp)){const g=run(p);check(`Objective ${p}: objective (MG)`,g[0],exp[p][0]);check(`Objective ${p}: margin`,g[1],exp[p][1]);check(`Objective ${p}: use/objective`,g[2],exp[p][2]);}
fns.cii();check('CII, 286 classified: remaining',els['#c-rem'].textContent,'503');check('CII, 286: months',String(els['#c-mon'].textContent),'4');check('CII, 286: per month',els['#c-pace'].textContent,'126');
els['#c-done'].value='93';fns.cii();check('CII, 93 classified: remaining',els['#c-rem'].textContent,'696');check('CII, 93: per month',els['#c-pace'].textContent,'174');
fns.cost();
// independent: 100*20000 gal/325851 = 6.138 AF/yr; cost 120000; PV annuity 3%/10y
let a=0;for(let t=1;t<=10;t++)a+=1/1.03**t;const caf=Math.round(120000/((2e6/325851)*a)).toLocaleString('en-US');
check('Cost/AF (placeholders): annual AF',els['#k-af'].textContent,'6.1');check('Cost/AF: program cost',els['#k-cost'].textContent,'$120,000');check('Cost/AF: $ per AF',els['#k-caf'].textContent,'$'+caf);
console.table(rows);console.log(`${pass} passed, ${fail} failed`);process.exit(fail?1:0);
