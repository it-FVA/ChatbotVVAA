import puppeteer from 'puppeteer-core';
import fs from 'fs';
const [,, w, h, part, parts, variant='A'] = process.argv;
const urls = JSON.parse(fs.readFileSync('urls.json','utf8')).filter((_,i)=>i%Number(parts)===Number(part));
const INIT = `(()=>{window.__s=[];const d=n=>n?(n.nodeName+(typeof n.className==='string'&&n.className?'.'+n.className.trim().split(/\\s+/).slice(0,3).join('.'):'')):null;
new PerformanceObserver(l=>{for(const e of l.getEntries())window.__s.push({t:Math.round(e.startTime),v:e.value,inp:e.hadRecentInput,n:e.sources.map(s=>d(s.node)).slice(0,2)})}).observe({type:'layout-shift',buffered:true});})();`;
const browser = await puppeteer.launch({executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe',headless:'new',args:['--no-first-run',`--window-size=${w},${h}`]});
const out=[];
for(const u of urls){
  const ctx=await browser.createBrowserContext();const page=await ctx.newPage();
  await page.setViewport({width:+w,height:+h});
  const c=await page.createCDPSession();await c.send('Network.enable');await c.send('Network.setCacheDisabled',{cacheDisabled:true});
  await c.send('Network.emulateNetworkConditions',{offline:false,downloadThroughput:4*1024*1024/8,uploadThroughput:131072,latency:60});
  await page.evaluateOnNewDocument(INIT);
  if (variant !== 'A') {
    await page.setRequestInterception(true);
    page.on('request', async req => {
      try {
        const isDoc = req.resourceType()==='document' && req.url().startsWith('https://viviragradecidos.org');
        if (isDoc) { const r = await fetch(req.url()); let html = await r.text();
          html = html.replace(/display=swap/g,'display=optional');
          if (variant==='H') html = html.replace(/<link data-media="all" onload="[^"]*" (rel='stylesheet'[^>]*?) media="not all" \/>/g,"<link $1 media='all' />");
          req.respond({status:200,contentType:'text/html; charset=UTF-8',body:html}); }
        else if (/raleway\.css/.test(req.url())) { const r = await fetch(req.url()); const css=(await r.text()).replace(/font-display:\s*swap/g,'font-display:optional'); req.respond({status:200,contentType:'text/css',body:css}); }
        else req.continue();
      } catch(e){ try{req.continue()}catch(_){} }
    });
  }
  try{
    await page.goto('https://viviragradecidos.org'+u,{waitUntil:'load',timeout:90000});
    await new Promise(r=>setTimeout(r,4000));
    const H=await page.evaluate(()=>document.documentElement.scrollHeight);
    for(let y=0;y<Math.min(H,12000);y+=300){await page.mouse.wheel({deltaY:300});await new Promise(r=>setTimeout(r,150));}
    await new Promise(r=>setTimeout(r,2000));
    const s=await page.evaluate(()=>window.__s.filter(x=>!x.inp));
    let best=0,cur=0,st=0,la=0;for(const x of s){if(cur>0&&(x.t-la>1000||x.t-st>5000))cur=0;if(cur===0)st=x.t;cur+=x.v;la=x.t;best=Math.max(best,cur);}
    const top=s.sort((a,b)=>b.v-a.v)[0];
    out.push({u,cls:+best.toFixed(4),n:s.length,top:top&&{t:top.t,v:+top.v.toFixed(3),n:top.n}});
  }catch(e){out.push({u,err:e.message.slice(0,60)})}
  await ctx.close();
}
await browser.close();
fs.writeFileSync(`m-${variant}-${w}-${part}.json`,JSON.stringify(out));
