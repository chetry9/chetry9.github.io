// Exports the Reel cover and the final admission screen as PNG.  usage: node stills.js <out_dir>
const { chromium } = require('/opt/node22/lib/node_modules/playwright');
(async()=>{const D=process.argv[2];const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
 await p.goto('http://127.0.0.1:8767/index.html?t=5.2');await p.evaluate(()=>document.fonts.ready);await p.evaluate(()=>seek(5.2));
 await p.screenshot({path:D+'/Spriha_NewYear_Reel_Cover_1080x1920.png'});
 await p.evaluate(()=>seek(DUR-0.1));
 await p.screenshot({path:D+'/Spriha_NewYear_Admission_Screen_1080x1920.png'});await b.close();})();
