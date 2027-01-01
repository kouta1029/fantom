const {chromium}=require('playwright'),fs=require('fs');(async()=>{const D='/root/n/f/package/',[bg,out,html,sc]=process.argv.slice(2);
const css=fs.readFileSync(D+'900.css','utf8').replace(/url\(\.\//g,'url(file://'+D);
fs.writeFileSync('/root/n/x.html',`<meta charset=utf8><style>${css} body{margin:0;width:1280px;height:720px;position:relative;overflow:hidden;background:url(file://${bg}) 0 0/1280px 720px;font-family:'Noto Sans JP';font-weight:900}
.t{position:absolute;line-height:1;color:#fff;white-space:nowrap;-webkit-text-stroke:20px rgba(2,10,24,.95);paint-order:stroke fill;filter:drop-shadow(0 8px 20px rgba(0,4,14,.75))}</style>${html}`);
const b=await chromium.launch();const p=await b.newPage({viewport:{width:1280,height:720},deviceScaleFactor:+sc||1.5});await p.goto('file:///root/n/x.html');await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(300);await p.screenshot({path:out,type:'jpeg',quality:93});await b.close()})()
