const { chromium } = require('/opt/node22/lib/node_modules/playwright');
(async()=>{
 const b=await chromium.launch(); const p=await b.newPage({viewport:{width:1080,height:1920}});
 const errs=[]; p.on('pageerror',e=>errs.push(e.message)); p.on('console',m=>{if(m.type()==='error')errs.push(m.text())});
 await p.goto('http://127.0.0.1:8767/index.html'); await p.evaluate(()=>document.fonts.ready);
 for(const t of process.argv.slice(2).map(Number)){await p.evaluate(t=>seek(t),t); await p.screenshot({path:`${process.cwd()}/f_${t.toFixed(2)}.jpg`,type:'jpeg',quality:70});}
 console.log(errs.join('\n')); await b.close();
})();
