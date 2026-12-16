const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch({args:['--allow-file-access-from-files']});const p=await b.newPage({viewport:{width:3000,height:3000}});
await p.goto('file://'+__dirname+'/covers.html');await p.evaluate(()=>document.fonts.ready);
for(const id of ['A','B','C']){await p.evaluate(id=>{document.querySelectorAll('.c').forEach(e=>e.classList.toggle('on',e.id==id))},id);await p.waitForTimeout(300);await p.screenshot({path:`out/carrier_cover_${id}.png`,clip:{x:0,y:0,width:3000,height:3000}});}
await b.close();})();
