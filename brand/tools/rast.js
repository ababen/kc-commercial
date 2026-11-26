const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const b=await chromium.launch();const p=await b.newPage({deviceScaleFactor:1});
const dir='/home/user/kc-commercial/brand/logo/';
for(const f of fs.readdirSync(dir).filter(f=>f.endsWith('.svg'))){
 const svg=fs.readFileSync(dir+f,'utf8');const m=svg.match(/width="(\d+)" height="(\d+)"/);
 for(const sc of [2]){const w=+m[1]*sc,h=+m[2]*sc;
 await p.setViewportSize({width:w,height:h});
 await p.setContent(`<html><body style="margin:0;background:transparent">${svg.replace(/width="\d+" height="\d+"/,`width="${w}" height="${h}"`)}</body></html>`);
 await p.screenshot({path:dir+f.replace('.svg','.png'),omitBackground:true});}
}
await b.close();})();
