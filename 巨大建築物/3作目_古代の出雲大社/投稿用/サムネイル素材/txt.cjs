const {chromium}=require('playwright'),fs=require('fs');(async()=>{
const D='/root/th/package/';const css=fs.readFileSync(D+'900.css','utf8').replace(/url\(\.\//g,'url(file://'+D);
const S={
D:['a','<div class="t" style="left:40px;top:36px;font-size:132px">出雲大社</div><div class="t" style="left:40px;top:196px;font-size:100px;color:#FFD62E">伝説の</div><div class="t" style="left:38px;top:308px;font-size:118px;color:#FFD62E">巨大神殿</div>'],
E:['b','<div class="t" style="right:40px;top:34px;font-size:146px">出雲大社</div><div class="t" style="right:40px;bottom:226px;font-size:118px;color:#FFD62E">伝説の</div><div class="t" style="right:40px;bottom:84px;font-size:146px;color:#FFD62E">巨大神殿</div>'],
A:['a','<div class="t" style="left:44px;top:34px;font-size:250px;color:#FFD62E;letter-spacing:-.03em">48<span style="font-size:190px">m</span></div><div class="t" style="left:48px;top:292px;font-size:138px">の神殿</div>'],
B:['b','<div class="t" style="right:40px;bottom:252px;font-size:164px">なぜ</div><div class="t" style="right:40px;bottom:84px;font-size:164px;color:#FFD62E">倒れた</div>'],
C:['c','<div class="t" style="left:40px;top:180px;font-size:150px">謎の</div><div class="t" style="left:36px;top:342px;font-size:176px;color:#FFD62E">巨大柱</div>']};
const b=await chromium.launch();for(const k of process.argv.slice(3)){const [f,h]=S[k];const s=process.argv[2];
fs.writeFileSync('/root/th/x.html',`<meta charset=utf8><style>${css} body{margin:0;width:1280px;height:720px;position:relative;overflow:hidden;background:url(file:///root/th/${f}${s}.png) 0 0/1280px 720px}
.t{position:absolute;font-family:'Noto Sans JP';font-weight:900;line-height:1;color:#fff;white-space:nowrap;-webkit-text-stroke:14px rgba(6,10,18,.92);paint-order:stroke fill;filter:drop-shadow(0 6px 14px rgba(0,0,0,.55))}</style>${h}`);
const p=await b.newPage({viewport:{width:1280,height:720},deviceScaleFactor:1.5});await p.goto('file:///root/th/x.html');await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(400);await p.screenshot({path:`/root/th/out_${k}.jpg`,type:'jpeg',quality:93});await p.close()}await b.close()})()
