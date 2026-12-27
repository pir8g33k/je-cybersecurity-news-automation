"""RSS discovery, cautious draft generation, featured/social image upload."""
import hashlib,json,os,re,tempfile
from datetime import datetime,timezone
from html import unescape
from urllib.parse import quote
import feedparser,requests
from images import render

WP=os.getenv('WP_URL','https://www.jameseduard.com').rstrip('/')
QUERIES={'HK':'Hong Kong cybersecurity breach','PH':'Philippines cybersecurity breach','JP':'Japan cybersecurity breach','SG':'Singapore cybersecurity breach','MY':'Malaysia cybersecurity breach','GLOBAL':'cybersecurity ransomware exploited vulnerability incident'}
FEEDS={k:'https://news.google.com/rss/search?q='+quote(q+' when:7d')+'&hl=en-US&gl=US&ceid=US:en' for k,q in QUERIES.items()}
FEEDS['HK-OFFICIAL']='https://www.govcert.gov.hk/en/rss_security_blogs.xml'

def notice(text):
    if os.getenv('TEAMS_WORKFLOW_URL'):
        r=requests.post(os.environ['TEAMS_WORKFLOW_URL'],json={'text':text},timeout=20);r.raise_for_status()
    if all(os.getenv(x) for x in ('SENDGRID_API_KEY','ALERT_EMAIL_TO','ALERT_EMAIL_FROM')):
        r=requests.post('https://api.sendgrid.com/v3/mail/send',headers={'Authorization':'Bearer '+os.environ['SENDGRID_API_KEY']},json={'personalizations':[{'to':[{'email':os.environ['ALERT_EMAIL_TO']}]}],'from':{'email':os.environ['ALERT_EMAIL_FROM']},'subject':'New JE cybersecurity draft','content':[{'type':'text/plain','value':text}]},timeout=20);r.raise_for_status()

def upload(session,auth,path,alt):
    with open(path,'rb') as f:
        r=session.post(WP+'/wp-json/wp/v2/media',auth=auth,headers={'Content-Disposition':'attachment; filename="'+path.name+'"','Content-Type':'image/png'},data=f,timeout=45)
    r.raise_for_status();obj=r.json();session.post(WP+'/wp-json/wp/v2/media/'+str(obj['id']),auth=auth,json={'alt_text':alt},timeout=20).raise_for_status();return obj['id']

def main():
    for key in ('WP_USER','WP_APP_PASSWORD','OPENAI_API_KEY'):
        if not os.getenv(key):raise RuntimeError('Missing secret '+key)
    s=requests.Session();auth=(os.environ['WP_USER'],os.environ['WP_APP_PASSWORD']);created=0
    for region,url in FEEDS.items():
        parsed=feedparser.parse(url)
        for entry in parsed.entries[:8]:
            title=unescape(re.sub('<[^>]+>',' ',entry.get('title',''))).strip()
            link=entry.get('link','');summary=unescape(re.sub('<[^>]+>',' ',entry.get('summary',''))).strip()[:1500]
            if not title or not link:continue
            slug='je-cyber-'+hashlib.sha256(re.sub(r'[^a-z0-9]','',title.lower()).encode()).hexdigest()[:20]
            r=s.get(WP+'/wp-json/wp/v2/posts',params={'slug':slug,'status':'draft,publish,pending,private'},auth=auth,timeout=25);r.raise_for_status()
            if r.json():continue
            prompt='''Use ONLY this RSS metadata. Return valid JSON with keys eligible (boolean), headline (max 55 chars), summary (max 140 chars), topic (max 25 chars), html (original HTML blog draft), metric (string), metric_label (string). Only include metric if directly verified in provided metadata. Reject irrelevant or vague items. Do not invent facts, impact, causes or numbers. State clearly this is based on feed metadata and requires primary-source editorial verification. Include the source URL in the HTML. Never copy full source text. '''+json.dumps({'region':region,'title':title,'summary':summary,'source':link})
            r=s.post('https://api.openai.com/v1/chat/completions',headers={'Authorization':'Bearer '+os.environ['OPENAI_API_KEY']},json={'model':os.getenv('OPENAI_MODEL','gpt-4.1-mini'),'response_format':{'type':'json_object'},'messages':[{'role':'user','content':prompt}],'temperature':0.1},timeout=90);r.raise_for_status()
            data=json.loads(r.json()['choices'][0]['message']['content'])
            if not data.get('eligible'):continue
            post=s.post(WP+'/wp-json/wp/v2/posts',auth=auth,json={'title':data['headline'],'content':data['html'],'status':'draft','slug':slug},timeout=30);post.raise_for_status();postid=post.json()['id']
            with tempfile.TemporaryDirectory() as tmp:
                render(tmp,data['headline'],data['summary'],region.split('-')[0],datetime.now(timezone.utc).strftime('%d %b %Y').upper(),data['topic'],str(data.get('metric','')),str(data.get('metric_label','')))
                from pathlib import Path
                featured=upload(s,auth,Path(tmp)/'featured.png',data['headline']+' cybersecurity news graphic')
                social=upload(s,auth,Path(tmp)/'social.png',data['headline']+' social media graphic')
            s.post(WP+'/wp-json/wp/v2/posts/'+str(postid),auth=auth,json={'featured_media':featured},timeout=25).raise_for_status()
            edit=WP+'/wp-admin/post.php?post='+str(postid)+'&action=edit'
            print('Draft:',edit,'social media ID:',social)
            try:notice('JE cybersecurity draft ('+region+'): '+data['headline']+'\n'+edit+'\nSocial media attachment ID: '+str(social))
            except Exception as e:print('Notification failed:',e)
            created+=1
            if created>=int(os.getenv('MAX_DRAFTS_PER_RUN','3')):return

if __name__=='__main__':main()
