/* 3Dの静止画(素材 A/B/C.png)を背景にしたサムネイル。文字の置き方は案のときと同じ */
function plate(im,o={}){const{br=1.35,ct=1.1,sa=1.2,rays=.5,gx=960,gy=260,gr=420,ga=.5}=o;c.save();c.filter=`brightness(${br}) contrast(${ct}) saturate(${sa})`;c.drawImage(im,0,0,TW,TH);c.restore();
 /* 球の後ろだけ海を明るくして、浮き立たせる(明るい絵の上には乗せない) */
 c.save();c.globalCompositeOperation='lighten';const g=c.createRadialGradient(gx,gy,gr*.35,gx,gy,gr*1.7);g.addColorStop(0,`rgba(26,120,170,${ga})`);g.addColorStop(.55,`rgba(14,78,124,${ga*.62})`);g.addColorStop(1,'rgba(6,40,70,0)');c.fillStyle=g;c.fillRect(0,0,TW,TH);c.restore();
 c.save();c.globalCompositeOperation='screen';c.globalAlpha=rays;c.drawImage(RAYS,-40,-10,TW+160,TH*.9);c.restore();
 /* 光のにじみ */
 c.save();c.globalCompositeOperation='screen';c.globalAlpha=o.bl||.24;c.filter='blur(12px) brightness(1.15) saturate(1.5)';c.drawImage(im,0,0,TW,TH);c.restore()}
Object.assign(DR,{
A3(I){plate(I.A,{gx:960,gy:267,gr:330,br:1.12,ct:1.12,sa:1.42});shadeL(720,.6);label([['水深',112],['3500',128,2],['m',96]],0,0,640,184,{tx:36,ty:140,gap:4});big('深海',38,414,232,'#fff');big('都市',38,654,232,YEL)},
B3(I){plate(I.B,{gx:985,gy:155,gr:230,br:1.18,ct:1.12,sa:1.42,ga:.6,rays:.45});shadeL(800,.5);
 c.save();c.setLineDash([17,12]);c.lineWidth=7;c.strokeStyle='#FF4F42';c.shadowColor='rgba(0,0,0,.7)';c.shadowBlur=8;c.beginPath();c.arc(1186,540,78,0,TAU);c.stroke();c.setLineDash([]);c.lineWidth=14;c.beginPath();c.moveTo(1116,170);c.quadraticCurveTo(1194,226,1188,402);c.stroke();c.fillStyle='#FF4F42';c.beginPath();c.moveTo(1154,394);c.lineTo(1222,396);c.lineTo(1186,448);c.closePath();c.fill();c.restore();big('？',1186,585,120,'#FF4F42',{al:'center',st:.12});
 label([['深海都市',118]],0,0,550,170,{tx:36,ty:130});big('なぜ底に',38,392,176,'#fff');big('沈めない？',30,616,176,YEL,{ls:-6})},
C3(I){const X=927,Y=384,Q=360;plate(I.C,{gx:X,gy:Y,gr:400,br:1.06,ct:1.14,sa:1.45,ga:.5,bl:.18});const h=Q*2*.666,yb=Y+Q*.74;dot(X+96,yb-h*.42,330,'#FF7A3A',.42);c.save();c.shadowColor='#0A0F14';c.shadowBlur=18;tower(X+96,yb+4,h,1,{w:6.6,col:'#FF6A3A'});c.restore();shadeL(720,.62);
 label([['東京タワー',88],['が入る',72]],0,0,740,148,{tx:34,ty:108,gap:4});big('海の中の',34,384,170,'#fff',{ls:-8});big('4000人の街',30,610,150,YEL,{ls:-6})}});
/* 決定版。A の構図を、街を斜め上から見て、らせんが暗い深みへ下りていく絵に描き直したもの。2560x1440で書き出す */
Object.assign(DR,{A4(I){plate(I.A4,{gx:963,gy:248,gr:320,br:1.14,ct:1.08,sa:1.22,ga:0,rays:.40,bl:.20});shadeL(700,.55);label([['水深',112],['3500',128,2],['m',96]],0,0,640,184,{tx:36,ty:140,gap:4});big('深海',38,414,232,'#fff');big('都市',38,654,232,YEL)}});
go=async function(k,S=1){await document.fonts.load(`900 100px "Noto Sans JP Variable"`,'水深3500m深海都市なぜ底に沈めない？東京タワーが入る海の中の4000人の街本当にあった');const I={};for(const n of k=='A4'?['A4']:['A','B','C'])I[n]=await img(`th3/${n}.png`);tc.width=TW*S;tc.height=TH*S;c=tc.getContext('2d');c.setTransform(S,0,0,S,0,0);c.imageSmoothingQuality='high';DR[k](I);return tc.toDataURL('image/jpeg',.94)}
