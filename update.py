import os,json,urllib.request,urllib.parse,datetime,math,unicodedata,re,time
from pathlib import Path
from integrations import add_bet365,statsbomb_catalog
OUT=Path(__file__).parent/'data'/'matches.json'
def get(url,headers=None):
 req=urllib.request.Request(url,headers=headers or {'User-Agent':'CalcioDashboard/1.0'})
 with urllib.request.urlopen(req,timeout=25) as r:return json.load(r)
def norm(s):return re.sub(r'[^a-z0-9]','',unicodedata.normalize('NFKD',s.lower()).encode('ascii','ignore').decode().replace('football club','').replace(' fc',''))
def poisson(k,lam):return math.exp(-lam)*lam**k/math.factorial(k)
def probabilities(h,a):
 grid=[(i,j,poisson(i,h)*poisson(j,a)) for i in range(11) for j in range(11)]
 total=sum(p for _,_,p in grid)
 return {'1':sum(p for i,j,p in grid if i>j)/total,'X':sum(p for i,j,p in grid if i==j)/total,'2':sum(p for i,j,p in grid if i<j)/total,'over2.5':sum(p for i,j,p in grid if i+j>2)/total,'under2.5':sum(p for i,j,p in grid if i+j<=2)/total,'gg':sum(p for i,j,p in grid if i>0 and j>0)/total}
def main():
 token=os.getenv('FOOTBALL_DATA_TOKEN',''); oddskey=os.getenv('ODDS_API_KEY',''); today=datetime.datetime.now(datetime.timezone.utc).date(); end=today+datetime.timedelta(days=14)
 payload={'updated':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'no_data','matches':[],'warnings':[]}
 if not token:
  payload['warnings'].append('FOOTBALL_DATA_TOKEN non configurato: nessun calendario disponibile.')
 else:
  try:
   competitions=get('https://api.football-data.org/v4/competitions',{'X-Auth-Token':token}).get('competitions',[])
   codes=[c['code'] for c in competitions if c.get('code')]
   # API returns only competitions accessible to this account.
   raw=get('https://api.football-data.org/v4/matches?'+urllib.parse.urlencode({'dateFrom':str(today),'dateTo':str(end)}),{'X-Auth-Token':token}).get('matches',[])
   history={}
   for code in codes:
    time.sleep(6.2)  # respect free-plan 10 requests/minute
    try:
     season=get('https://api.football-data.org/v4/competitions/'+urllib.parse.quote(code)+'/matches?status=FINISHED',{'X-Auth-Token':token}).get('matches',[])
     for m in sorted(season,key=lambda x:x.get('utcDate','')):
      hs=m.get('score',{}).get('fullTime',{}).get('home');aw=m.get('score',{}).get('fullTime',{}).get('away')
      if hs is None or aw is None:continue
      hid=m.get('homeTeam',{}).get('id');aid=m.get('awayTeam',{}).get('id')
      if hid and aid:
       history.setdefault((code,hid,'home'),[]).append((hs,aw));history.setdefault((code,aid,'away'),[]).append((aw,hs))
    except Exception as e:payload['warnings'].append('Storico non disponibile per '+code+': '+str(e)[:90])
   for m in raw:
    if m.get('status') not in ('SCHEDULED','TIMED'):continue
    code=m.get('competition',{}).get('code','');h=m.get('homeTeam',{});a=m.get('awayTeam',{})
    hh=history.get((code,h.get('id'),'home'),[])[-10:];aa=history.get((code,a.get('id'),'away'),[])[-10:]
    item={'id':m.get('id'),'competition':m.get('competition',{}).get('name',code),'code':code,'date':m.get('utcDate'),'home':h.get('shortName') or h.get('name') or 'Da definire','away':a.get('shortName') or a.get('name') or 'Da definire','probabilities':None,'odds':{},'picks':[],'sample':{'home':len(hh),'away':len(aa)}}
    if len(hh)>=5 and len(aa)>=5:
     hf=sum(x for x,y in hh)/len(hh);hc=sum(y for x,y in hh)/len(hh);af=sum(x for x,y in aa)/len(aa);ac=sum(y for x,y in aa)/len(aa)
     item['probabilities']=probabilities(max(.15,min(4.5,(hf+ac)/2)),max(.15,min(4.5,(af+hc)/2)))
    payload['matches'].append(item)
   payload['status']='ok'
  except Exception as e:payload['warnings'].append('Errore calendario: '+str(e));payload['status']='error'
 if payload['matches']:
  add_bet365(payload['matches'],payload['warnings'])
 else:payload['warnings'].append('Nessuna partita per confrontare le quote.')
 payload['statsbomb']=statsbomb_catalog(payload['warnings']) if os.getenv('ENABLE_STATSBOMB','1')=='1' else []
 payload['sources']={'fixtures':'football-data.org','historical':'StatsBomb Open Data (archivio separato)','odds':'Bet365 via Odds-API.io, se disponibile'}
 OUT.parent.mkdir(exist_ok=True);OUT.write_text(json.dumps(payload,ensure_ascii=False,indent=2),encoding='utf-8')
 print('Saved',len(payload['matches']),'fixtures',payload['status'])
if __name__=='__main__':main()
