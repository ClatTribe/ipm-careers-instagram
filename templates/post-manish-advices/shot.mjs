import { launchBrowser } from "/home/user/ipm-careers-instagram/tools/browser.mjs";
const D=process.cwd(); const b=await launchBrowser(); const only=process.argv[2]?process.argv[2].split(',').map(Number):null;
for (const [t,h,tag] of [["old",1350,"insta"],["new",1350,"insta"],["old",1080,"yt"],["new",1080,"yt"]]) { const p=await b.newPage({viewport:{width:1080,height:h},deviceScaleFactor:1});
 for (let i=0;i<10;i++){ if(only&&!only.includes(i))continue; await p.goto(`file://${D}/c.html?t=${t}&h=${h}&i=${i}`); await p.evaluate(()=>document.fonts.ready); await p.waitForTimeout(60);
  const over=await p.evaluate(()=>{const s=document.querySelector('.s.on');return s.scrollHeight>s.clientHeight+2});
  if(over) console.log("OVERFLOW",t,h,i);
  await p.screenshot({path:`${D}/${tag}-${t}-${i+1}.jpg`,type:"jpeg",quality:92}); } await p.close(); }
await b.close();
