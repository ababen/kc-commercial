const {chromium}=require('playwright');const fs=require('fs');
const D='/home/user/tpl/img/';
const font='<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@700;800&family=Montserrat:wght@600;700&display=swap">';
const css=`*{box-sizing:border-box}body{margin:0;font-family:Montserrat}
.band{display:inline-block;background:#F2B705;color:#121A30;font-family:'Barlow Condensed';font-weight:800;letter-spacing:.06em;text-transform:uppercase;white-space:nowrap}`;
const rev=fs.readFileSync(D+'daniel-commercial-logo-reversed.svg','utf8').replace(/width="\d+" height="\d+"/,'width="100%"');
const pri=fs.readFileSync(D+'daniel-commercial-logo-primary.svg','utf8').replace(/width="\d+" height="\d+"/,'width="100%"');
function img(f){return 'data:image/jpeg;base64,'+fs.readFileSync(D+f).toString('base64')}
const jobs=[];
// header strip 7in x .62in @ 150px/in *2
jobs.push(['header-strip.png',1050,93,`<div style="background:#1B2540;width:1050px;height:93px;display:flex;align-items:center;justify-content:space-between;padding:0 28px"><div style="width:260px">${rev}</div><div style="font:700 13px Montserrat;letter-spacing:.18em;color:#8FB8EA;text-transform:uppercase">DanielCommercial.com</div></div>`]);
// covers
for (const [name,ph] of [['cover-marina.png','marina-aerial.jpg'],['cover-office.png','office-glass.jpg'],['cover-docks.png','loading-docks.jpg'],['cover-inlet.png','inlet-aerial.jpg']]){
jobs.push([name,1050,560,`<div style="background:#1B2540;width:1050px;height:560px;position:relative;overflow:hidden">
<img src="${img(ph)}" style="position:absolute;right:0;top:0;width:640px;height:560px;object-fit:cover;filter:contrast(1.08) saturate(1.06);clip-path:polygon(150px 0,100% 0,100% 100%,0 100%)">
<div style="position:absolute;left:44px;top:44px;width:380px">${rev}</div>
<div style="position:absolute;right:12px;bottom:12px;background:rgba(10,16,32,.8);color:#fff;font:600 15px Montserrat;letter-spacing:.05em;text-transform:uppercase;padding:6px 9px">Sample photo · replace with the property</div></div>`]);}
for (const [name,ph] of [['photo-docks.png','loading-docks.jpg'],['photo-inlet.png','inlet-aerial.jpg']]){
jobs.push([name,1050,520,`<div style="width:1050px;height:520px;position:relative;overflow:hidden;background:#fff">
<img src="${img(ph)}" style="position:absolute;inset:0;width:1050px;height:520px;object-fit:cover;filter:contrast(1.08) saturate(1.06);clip-path:polygon(0 0,100% 0,100% 82%,34% 100%,0 82%)">
<div style="position:absolute;right:12px;top:12px;background:rgba(10,16,32,.8);color:#fff;font:600 15px Montserrat;letter-spacing:.05em;text-transform:uppercase;padding:6px 9px">Sample photo · replace with the property</div></div>`]);}
// flyer top
jobs.push(['flyer-top.png',1050,600,`<div style="background:#1B2540;width:1050px;height:600px;position:relative;overflow:hidden">
<img src="${img('office-glass.jpg')}" style="position:absolute;left:0;top:0;width:1050px;height:600px;object-fit:cover;filter:contrast(1.08) saturate(1.06);clip-path:polygon(0 0,100% 0,100% 80%,34% 100%,0 80%)">
<div style="position:absolute;right:12px;top:12px;background:rgba(10,16,32,.8);color:#fff;font:600 15px Montserrat;letter-spacing:.05em;text-transform:uppercase;padding:6px 9px">Sample photo · replace with the property</div></div>`]);
// bands
for (const [n,t] of [['band-om','Confidential offering memorandum'],['band-bov','Broker opinion of value'],['band-report','Property report'],['band-loi','Letter of intent'],['band-forsale','For sale'],['band-forlease','For lease'],['band-auction','Auction']]){
jobs.push([n+'.png',0,0,`<p class="band" id="b" style="font-size:44px;padding:10px 70px 10px 24px;clip-path:polygon(0 0,100% 0,calc(100% - 40px) 100%,0 100%);margin:0">${t}</p>`]);}
// letterhead logo strip
jobs.push(['letterhead-logo.png',0,0,`<div id="b" style="width:520px;padding:4px">${pri}</div>`]);
(async()=>{const b=await chromium.launch();const p=await b.newPage({deviceScaleFactor:2});
for(const [f,w,h,body] of jobs){await p.setViewportSize({width:w||1400,height:h||300});
await p.setContent(`<html><head>${font}<style>${css}</style></head><body>${body}</body></html>`,{waitUntil:'networkidle'});await p.evaluate(()=>document.fonts.ready);
if(w) await p.screenshot({path:D+f}); else await (await p.$('#b')).screenshot({path:D+f,omitBackground:true});}
await b.close();})();
