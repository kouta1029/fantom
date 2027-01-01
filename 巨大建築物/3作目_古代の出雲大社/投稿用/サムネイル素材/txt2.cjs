// 「出雲大社／なぜ倒れた」 node txt2.cjs  （背景 b1.png, b2.png と @fontsource/noto-sans-jp を同じ場所に置く）
const {chromium}=require('playwright'),fs=require('fs'),R=__dirname+'/';(async()=>{
const D=R+'package/';const css=fs.readFileSync(D+'900.css','utf8').replace(/url\(\.\//g,'url(file://'+D);
const h='<div class="t" style="right:36px;top:36px;font-size:146px">出雲大社</div><div class="t" style="right:40px;bottom:252px;font-size:164px;color:#FFD62E">なぜ</div><div class="t" style="right:40px;bottom:84px;font-size:164px;color:#FFD62E">倒れた</div>';
const b=await chromium.launch();for(const k of ['b1','b2']){
fs.writeFileSync(R+'x.html',`<meta charset=utf8><style>${css} body{margin:0;width:1280px;height:720px;position:relative;overflow:hidden;background:url(file://${R}${k}.png) 0 0/1280px 720px}
.t{position:absolute;font-family:'Noto Sans JP';font-weight:900;line-height:1;color:#fff;white-space:nowrap;-webkit-text-stroke:14px rgba(6,10,18,.92);paint-order:stroke fill;filter:drop-shadow(0 6px 14px rgba(0,0,0,.55))}</style>${h}`);
const p=await b.newPage({viewport:{width:1280,height:720},deviceScaleFactor:1.5});await p.goto('file://'+R+'x.html');await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(400);await p.screenshot({path:`${R}out_${k}.jpg`,type:'jpeg',quality:93});await p.close()}
const p=await b.newPage({viewport:{width:1300,height:560}});await p.setContent('<body style="margin:0;background:#fff">');fs.writeFileSync(R+'s.html','<body style="margin:0;background:#fff"><img src=out_b1.jpg width=640><img src=out_b2.jpg width=640><br><img src=out_b1.jpg width=168> <img src=out_b2.jpg width=168>');await p.goto('file://'+R+'s.html');await p.screenshot({path:R+'s.png'});await b.close()})()
