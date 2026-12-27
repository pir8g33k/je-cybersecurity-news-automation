"""Render editable, text-accurate JE graphics from approved facts using Chromium."""
import argparse
import html
from pathlib import Path
from playwright.sync_api import sync_playwright

LABELS={'HK':'HK CYBER WATCH','PH':'PH CYBER WATCH','JP':'JP CYBER WATCH','SG':'SG CYBER WATCH','MY':'MY CYBER WATCH','GLOBAL':'GLOBAL CYBER WATCH'}

def template(title, summary, region, date, topic, metric='', metric_label='', light=False, wide=False):
    bg, panel, fg, muted, border = ('#eef0f3','#ffffff','#0b0d10','#4a5260','#d9dde3') if light else ('#07080a','#0a0c0f','#e7e9ec','#a2aab6','#252b34')
    esc=lambda s:html.escape(str(s),quote=True)
    headline=esc(title[:95]); summary=esc(summary[:180]); topic=esc(topic[:32]); date=esc(date[:30]); region=esc(LABELS.get(region,'GLOBAL CYBER WATCH'))
    stats=(f'<div class="stat"><strong>{esc(metric[:20])}</strong><span>{esc(metric_label[:50])}</span></div>' if metric else '')
    return f'''<!doctype html><html><head><meta charset="utf-8"><style>
*{{box-sizing:border-box}}body{{margin:0;width:{1200 if wide else 1080}px;height:{675 if wide else 1080}px;background:{bg};color:{fg};font-family:Arial,Helvetica,sans-serif;overflow:hidden}}
.frame{{position:absolute;inset:34px;border:1px solid {border};border-top:5px solid #ffb020;border-radius:24px;background:{panel};padding:{'48px' if wide else '68px'};display:flex;flex-direction:column}}
.top{{display:flex;justify-content:space-between;gap:30px;align-items:center}}.brand{{font:700 22px monospace;letter-spacing:3px}}.mark{{display:inline-block;padding:8px;border:2px solid {fg};border-radius:7px;margin-right:14px;box-shadow:5px 5px #ff3b30}}.region{{font:18px monospace;color:#ffb020;letter-spacing:3px}}
.topic{{align-self:flex-start;margin-top:{'60px' if wide else '120px'};border:1px solid #ffb020;color:#ffb020;border-radius:28px;padding:12px 22px;font:18px monospace;letter-spacing:2px}}
h1{{font-size:{'72px' if wide else '104px'};line-height:1.04;letter-spacing:-3px;margin:28px 0 20px;overflow-wrap:anywhere;max-height:{'235px' if wide else '350px'};overflow:hidden}}p{{font-size:{'28px' if wide else '34px'};line-height:1.35;color:{muted};margin:0;max-height:180px;overflow:hidden}}.stat{{margin-top:28px;border:1px solid {border};border-radius:12px;padding:18px 24px;display:flex;gap:20px;align-items:center}}.stat strong{{font-size:44px;color:#ffb020}}.stat span{{font:19px monospace;color:{muted}}}
.footer{{margin-top:auto;border-top:1px solid {border};padding-top:24px;display:flex;justify-content:space-between;font:17px monospace;color:{muted};letter-spacing:2px}}.cta{{color:#ff3b30;font-weight:700}}
</style></head><body><div class="frame"><div class="top"><div class="brand"><span class="mark">JE</span>JAMESEDUARD.COM</div><div class="region">{region} · {date}</div></div><div class="topic">{topic}</div><h1>{headline}</h1><p>{summary}</p>{stats}<div class="footer"><span class="cta">READ THE CYBER WATCH →</span><span>BLOG · JAMES EDUARD</span></div></div></body></html>'''

def render(outdir,title,summary,region,date,topic,metric='',metric_label='',light=False):
    outdir=Path(outdir);outdir.mkdir(parents=True,exist_ok=True)
    with sync_playwright() as p:
        browser=p.chromium.launch(headless=True)
        for name,w,h,wide in [('featured.png',1200,675,True),('social.png',1080,1080,False)]:
            page=browser.new_page(viewport={'width':w,'height':h},device_scale_factor=1)
            page.set_content(template(title,summary,region,date,topic,metric,metric_label,light,wide))
            page.screenshot(path=str(outdir/name));page.close()
        browser.close()

if __name__=='__main__':
    a=argparse.ArgumentParser()
    for arg in ('outdir','title','summary','region','date','topic'):a.add_argument('--'+arg,required=True)
    a.add_argument('--metric',default='');a.add_argument('--metric-label',default='');a.add_argument('--light',action='store_true')
    x=a.parse_args();render(x.outdir,x.title,x.summary,x.region,x.date,x.topic,x.metric,x.metric_label,x.light)
