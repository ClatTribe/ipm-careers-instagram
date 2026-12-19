import { launchBrowser } from "/home/user/ipm-careers-instagram/tools/browser.mjs";
const D=process.env.EDIT_DIR||process.cwd(), T=29.95;
const a=process.argv.slice(2); const b=await launchBrowser(); const p=await b.newPage({viewport:{width:1920,height:1080}});
await p.goto("file://"+D+"/g/ov.html"); await p.evaluate(()=>document.fonts.ready); await p.waitForTimeout(400);
const R=t=>p.evaluate(t=>window.render(t),t);
if(a[0]==="test"){for(const x of a.slice(1)){await R(+x);await p.screenshot({path:`${D}/ovt_${x}.png`,omitBackground:true});}await b.close();process.exit(0);}
const fs=await import("fs"); fs.mkdirSync(D+"/ovf",{recursive:true});
for(let i=0;i<Math.round(T*25);i++){await R(i/25);await p.screenshot({path:`${D}/ovf/${String(i).padStart(5,'0')}.png`,omitBackground:true});}
await b.close(); console.log("done");
