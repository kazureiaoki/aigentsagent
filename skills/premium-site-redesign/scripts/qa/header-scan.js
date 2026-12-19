// Scroll in steps and log the header state (--pol ink, classes) at each step: finds
// black-on-black header text. usage: node header-scan.js index.html tag [step] [max]; SHOT=1 to save frames.
const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch();
  const vw=+(process.env.VW||1900), vh=+(process.env.VH||950);
  const p = await b.newPage({ viewport: { width: vw, height: vh } });
  const out=(process.env.OUT||'scan')+'/'; require('fs').mkdirSync(out,{recursive:true});
  const u=process.argv[2], tag=process.argv[3], step=+(process.argv[4]||400), max=+(process.argv[5]||40);
  await p.goto('http://localhost:8765/'+u,{waitUntil:'networkidle'}); await p.waitForTimeout(1500);
  const h=await p.evaluate(()=>document.documentElement.scrollHeight);
  for(let i=0,y=0;y<h&&i<max;y+=step,i++){
    await p.mouse.wheel(0, i?step:0); await p.waitForTimeout(500);
    const info=await p.evaluate(()=>{const hd=document.querySelector('.header');return {y:scrollY,pol:hd&&getComputedStyle(hd).getPropertyValue('--pol'),inl:hd&&hd.style.getPropertyValue('--pol'),dopin:document.body.classList.contains('dop-in'),hdtop:hd&&hd.getBoundingClientRect().top, op:hd&&getComputedStyle(hd).opacity}});
    console.log(i,JSON.stringify(info));
    if(process.env.SHOT) await p.screenshot({path:`${out}${tag}_${String(i).padStart(2,'0')}.png`});
  }
  await b.close();
})();
