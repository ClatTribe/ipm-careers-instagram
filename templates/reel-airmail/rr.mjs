import { launchBrowser } from "/home/user/ipm-careers-instagram/tools/browser.mjs";
import { spawn } from "child_process";
const D="TEMPLATE_DIR", T=40.6;
const a=process.argv.slice(2); const b=await launchBrowser(); const p=await b.newPage({viewport:{width:1080,height:1920}});
await p.goto("file://"+D+"/r.html"); await p.evaluate(()=>document.fonts.ready); await p.waitForTimeout(500);
const R=t=>p.evaluate(t=>window.render(t),t);
if(a[0]==="test"){for(const x of a.slice(1)){await R(+x);await p.screenshot({path:`${D}/U_${x}.jpg`,type:"jpeg",quality:85});}await b.close();process.exit(0);}
const ff=spawn("ffmpeg",["-v","error","-y","-f","image2pipe","-framerate","30","-c:v","mjpeg","-i","-","-c:v","libx264","-preset","medium","-crf","17","-pix_fmt","yuv420p",D+"/v2.mp4"],{stdio:["pipe","inherit","inherit"]});
for(let i=0;i<Math.round(T*30);i++){await R(i/30);const buf=await p.screenshot({type:"jpeg",quality:94});if(!ff.stdin.write(buf))await new Promise(r=>ff.stdin.once("drain",r));}
ff.stdin.end(); await new Promise(r=>ff.on("close",r)); await b.close(); console.log("done");
