import asyncio, json, sys
from playwright.async_api import async_playwright
JS = '''()=>{
 const root=document.querySelector('#sheet > div:not(style)') || document.querySelector('#sheet > div');
 const ft=[...root.children].pop();
 const ftTop=ft.getBoundingClientRect().top;
 let bottom=0; [...root.children].slice(0,-1).forEach(k=>{if(k.tagName!=='STYLE') bottom=Math.max(bottom,k.getBoundingClientRect().bottom)});
 const orph=[];
 root.querySelectorAll('li,td,p,h1,div,figcaption,span').forEach(el=>{
   if([...el.children].some(c=>getComputedStyle(c).display!=='inline')) return;
   const r=document.createRange(); r.selectNodeContents(el);
   const rects=[...r.getClientRects()].filter(x=>x.width>0.5&&x.height>2);
   const lines={}; rects.forEach(x=>{const k=Math.round(x.top/4);(lines[k]=lines[k]||[]).push(x)});
   const keys=Object.keys(lines).map(Number).sort((a,b)=>a-b);
   if(keys.length<2) return;
   const last=lines[keys[keys.length-1]];
   const w=Math.max(...last.map(x=>x.right))-Math.min(...last.map(x=>x.left));
   const fs=parseFloat(getComputedStyle(el).fontSize);
   if(w<fs*3.2) orph.push(Math.round(w)+'px: …'+el.textContent.trim().slice(-30));
 });
 const over=[...root.querySelectorAll('*')].filter(e=>e.scrollWidth>e.clientWidth+1 && getComputedStyle(e).overflow!=='visible').length;
 return {over_px:root.scrollHeight-root.clientHeight, ftBottom:Math.round(ft.getBoundingClientRect().bottom-root.getBoundingClientRect().top), slack:Math.round(ftTop-bottom), h:root.getBoundingClientRect().height, orph, over};
}'''
async def main(files):
    async with async_playwright() as p:
        b = await p.chromium.launch()
        pg = await b.new_page(viewport={'width': 900, 'height': 1250}, device_scale_factor=1.5)
        for f, png, pdf in files:
            await pg.goto('file://' + f); await pg.wait_for_timeout(900)
            print(f.split('/')[-1], json.dumps(await pg.evaluate(JS), ensure_ascii=False))
            await (await pg.query_selector('#sheet')).screenshot(path=png)
            if pdf:
                await pg.emulate_media(media='print')
                await pg.pdf(path=pdf, prefer_css_page_size=True, print_background=True)
                await pg.emulate_media(media='screen')
        await b.close()
args = sys.argv[1:]
asyncio.run(main([tuple((args[i:i+3])) for i in range(0, len(args), 3)]))
