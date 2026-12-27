"""Generate dark JE-branded featured and social images with Chromium."""
import html
from pathlib import Path
from playwright.sync_api import sync_playwright

HTML='''<html><head><meta charset="utf-8"><style>
*{box-sizing:border-box}body{margin:0;background:BG;color:FG;font-family:Arial,Helvetica,sans-serif}
.frame{position:absolute;inset:30px;padding:45px;border:1px solid BORDER;border-top:5px solid #ffb020;border-radius:22px;display:flex;flex-direction:column}
.top{display:flex;justify-content:space-between;gap:15px;align-items:center;font:700 18px monospace;letter-spacing:1px}.mark{display:inline-block;padding:8px;border:2px solid FG;border-radius:6px;box-shadow:4px 4px #ff3b30;margin-right:14px}.region{color:#ffb020}
.badge{align-self:flex-start;margin-top:SPACING;border:1px solid #ffb020;border-radius:22px;padding:10px 18px;color:#ffb020;font:18px monospace}
h1{font-size:SIZE;line-height:1.04;letter-spacing:-2px;overflow-wrap:anywhere;max-height:MAXHEIGHT;overflow:hidden;margin:26px 0 20px}p{font-size:28px;line-height:1.35;color:MUTED;max-height:160px;overflow:hidden;margin:0}footer{margin-top:auto;border-top:1px solid BORDER;padding-top:20px;display:flex;justify-content:space-between;gap:15px;font:16px monospace;color:MUTED}.cta{color:#ff3b30;font-weight:bold}
</style></head><body><div class="frame"><div class="top"><div><span class="mark">JE</span>JAMESEDUARD.COM</div><span class="region">REGION CYBER WATCH · DATE</span></div><div class="badge">TOPIC</div><h1>TITLE</h1><p>SUMMARY</p><footer><span class="cta">READ THE CYBER WATCH →</span><span>BLOG · JAMES EDUARD</span></footer></div></body></html>'''

def render(folder,title,summary,region,topic,date,light=False):
    folder=Path(folder);folder.mkdir(parents=True,exist_ok=True)
    vals={'BG':'#ffffff' if light else '#0a0c0f','FG':'#0b0d10' if light else '#e7e9ec','BORDER':'#d9dde3' if light else '#252b34','MUTED':'#4a5260' if light else '#a2aab6','REGION':html.escape(region),'DATE':html.escape(date),'TOPIC':html.escape(topic[:32]),'TITLE':html.escape(title[:85]),'SUMMARY':html.escape(summary[:180])}
    with sync_playwright() as p:
        browser=p.chromium.launch(headless=True)
        for filename,w,h in [('featured.png',1200,675),('social.png',1080,1080)]:
            markup=HTML
            local=dict(vals,SPACING='45px' if w>h else '140px',SIZE='66px' if w>h else '96px',MAXHEIGHT='220px' if w>h else '360px')
            for k,v in local.items():markup=markup.replace(k,v)
            page=browser.new_page(viewport={'width':w,'height':h},device_scale_factor=1)
            page.set_content(markup);page.screenshot(path=str(folder/filename));page.close()
        browser.close()
