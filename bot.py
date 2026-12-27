"""Draft-only regional cybersecurity news automation with Outlook Graph notifications."""
import hashlib,json,os,re,tempfile
from datetime import datetime,timezone
from html import unescape
from pathlib import Path
from urllib.parse import quote
import feedparser,requests
from images import render

WP=os.getenv('WP_URL','https://www.jameseduard.com').rstrip('/')
SEARCHES={'HK':'Hong Kong cybersecurity data breach','PH':'Philippines cybersecurity breach','JP':'Japan cybersecurity attack','SG':'Singapore cybersecurity breach','MY':'Malaysia cybersecurity incident','GLOBAL':'cybersecurity ransomware zero day exploited vulnerability'}
FEEDS={region:'https://news.google.com/rss/search?q='+quote(query+' when:7d')+'&hl=en-US&gl=US&ceid=US:en' for region,query in SEARCHES.items()}
FEEDS['HK-OFFICIAL']='https://www.govcert.gov.hk/en/rss_security_blogs.xml'

def notify(text):
    teams=os.getenv('TEAMS_WORKFLOW_URL')
    if teams:
        try:requests.post(teams,json={'text':text},timeout=20).raise_for_status()
        except requests.RequestException as e:print('Teams alert error:',e)
    fields=['MS_TENANT_ID','MS_CLIENT_ID','MS_CLIENT_SECRET','OUTLOOK_SENDER','ALERT_EMAIL_TO']
    if not all(os.getenv(k) for k in fields):
        print('Outlook notification skipped: Graph secrets incomplete');return
    token=requests.post('https://login.microsoftonline.com/'+os.environ['MS_TENANT_ID']+'/oauth2/v2.0/token',data={'client_id':os.environ['MS_CLIENT_ID'],'client_secret':os.environ['MS_CLIENT_SECRET'],'scope':'https://graph.microsoft.com/.default','grant_type':'client_credentials'},timeout=30)
    token.raise_for_status()
    sender=quote(os.environ['OUTLOOK_SENDER'],safe='@.')
    payload={'message':{'subject':'[JE Cyber Watch] WordPress draft ready','body':{'contentType':'Text','content':text},'toRecipients':[{'emailAddress':{'address':os.environ['ALERT_EMAIL_TO']}}]},'saveToSentItems':True}
    r=requests.post('https://graph.microsoft.com/v1.0/users/'+sender+'/sendMail',headers={'Authorization':'Bearer '+token.json()['access_token']},json=payload,timeout=30)
    r.raise_for_status();print('Outlook notification accepted:',r.status_code)

def upload(s,auth,path,alt):
    with open(path,'rb') as f:
        r=s.post(WP+'/wp-json/wp/v2/media',auth=auth,headers={'Content-Disposition':'attachment; filename="'+path.name+'"','Content-Type':'image/png'},data=f,timeout=45)
    r.raise_for_status();media=r.json();s.post(WP+'/wp-json/wp/v2/media/'+str(media['id']),auth=auth,json={'alt_text':alt},timeout=20).raise_for_status();return media['id']

def main():
    for k in ('WP_USER','WP_APP_PASSWORD','OPENAI_API_KEY'):
        if not os.getenv(k):raise RuntimeError('Missing GitHub secret: '+k)
    s=requests.Session();auth=(os.environ['WP_USER'],os.environ['WP_APP_PASSWORD']);count=0
    for region,url in FEEDS.items():
        parsed=feedparser.parse(url)
        for item in parsed.entries[:8]:
            title=unescape(re.sub('<[^>]*>',' ',item.get('title',''))).strip()
            link=item.get('link','');summary=unescape(re.sub('<[^>]*>',' ',item.get('summary',''))).strip()[:1300]
            if not title or not link:continue
            slug='je-cyber-'+hashlib.sha256(re.sub('[^a-z0-9]','',title.lower()).encode()).hexdigest()[:20]
            existing=s.get(WP+'/wp-json/wp/v2/posts',params={'slug':slug,'status':'draft,publish,pending,private'},auth=auth,timeout=25);existing.raise_for_status()
            if existing.json():continue
            prompt=('Return JSON only: eligible (boolean), headline (max 55 characters), summary (max 130 characters), topic (max 25 characters), html (original concise WordPress article draft). '
                    'Reject irrelevant/weakly evidenced stories. Only use the supplied feed metadata. Do not invent facts, statistics or confirmation. '
                    'Clearly label uncertainty and editorial verification required. Include source URL, no copied article text. '+json.dumps({'region':region,'title':title,'summary':summary,'source':link}))
            response=s.post('https://api.openai.com/v1/chat/completions',headers={'Authorization':'Bearer '+os.environ['OPENAI_API_KEY']},json={'model':os.getenv('OPENAI_MODEL','gpt-4.1-mini'),'temperature':0.1,'response_format':{'type':'json_object'},'messages':[{'role':'user','content':prompt}]},timeout=90);response.raise_for_status()
            article=json.loads(response.json()['choices'][0]['message']['content'])
            if not article.get('eligible') or not all(article.get(x) for x in ('headline','summary','topic','html')):continue
            post=s.post(WP+'/wp-json/wp/v2/posts',auth=auth,json={'title':article['headline'],'content':article['html'],'slug':slug,'status':'draft'},timeout=30);post.raise_for_status();pid=post.json()['id']
            with tempfile.TemporaryDirectory() as tmp:
                render(tmp,article['headline'],article['summary'],region.split('-')[0],article['topic'],datetime.now(timezone.utc).strftime('%d %b %Y').upper())
                featured=upload(s,auth,Path(tmp)/'featured.png',article['headline']+' featured image')
                social=upload(s,auth,Path(tmp)/'social.png',article['headline']+' social graphic')
            s.post(WP+'/wp-json/wp/v2/posts/'+str(pid),auth=auth,json={'featured_media':featured},timeout=30).raise_for_status()
            editor=WP+'/wp-admin/post.php?post='+str(pid)+'&action=edit'
            print('Draft created:',editor,'social image ID:',social)
            try:notify('New JE Cyber Watch draft ('+region+'): '+article['headline']+'\nReview: '+editor+'\nSocial media image attachment ID: '+str(social))
            except Exception as e:print('Outlook alert failed:',e)
            count+=1
            if count>=max(1,min(int(os.getenv('MAX_DRAFTS_PER_RUN','3')),10)):return
    print('No additional drafts created')

if __name__=='__main__':main()
