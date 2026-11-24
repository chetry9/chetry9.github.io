const { chromium } = require('/opt/node22/lib/node_modules/playwright');
(async()=>{const D=process.argv[2];const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
 await p.goto('http://127.0.0.1:8766/index.html?cover=1');await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(500);
 await p.screenshot({path:D+'/Spriha_Class8_Reel_Cover_1080x1920.png'});
 await p.goto('http://127.0.0.1:8766/index.html');await p.evaluate(()=>document.fonts.ready);await p.evaluate(()=>seek(DUR-0.2));
 await p.screenshot({path:D+'/Spriha_Class8_Admission_Screen_1080x1920.png'});await b.close();})();
