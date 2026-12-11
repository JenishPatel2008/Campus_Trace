import re
from datetime import date

STOP={'the','a','an','and','or','with','item','found','lost','small','large','this','that','near','at','in','of'}
RELATED={'electronics':{'calculator','earbuds','headphones','mobile phone','phone'},'stationery':{'notebook','pen','pencil','geometry box'},'accessories':{'watch','keychain','keys'}}
LOCATION_GROUPS=[{'computer lab 1','computer lab 2','computer lab 3'},{'library','central library'},{'canteen','main canteen'},{'main building','classroom block','block c'},{'parking area','north parking area'},{'reception','security office'}]
COLOURS={'navy':'dark blue','sky blue':'blue','grey':'gray','off-white':'white','ivory':'white'}

def norm(s): return re.sub(r'\s+',' ',re.sub(r'[^a-z0-9 ]',' ',(s or '').lower())).strip()
def tokens(r):
    text=' '.join(str(r.get(k) or '') for k in ('item_name','description','brand','model'))
    return {t for t in norm(text).split() if t not in STOP and len(t)>2}
def category_score(a,b):
    x,y=norm(a.get('category')),norm(b.get('category'))
    if not x or not y:return 0,'Category information is missing.'
    if x==y:return 25,f'Both reports use the {a["category"]} category.'
    related=RELATED.get(x,set())|RELATED.get(y,set())
    if x in related or y in related:return 12,'Categories are related but not identical.'
    return 0,'Categories are different.'
def keyword_score(a,b):
    x,y=tokens(a),tokens(b)
    if not x or not y:return 0,'Description or identifying text is missing.'
    overlap=x&y; score=round(25*(len(overlap)/len(x|y)))
    brands={norm(a.get('brand')),norm(b.get('brand'))}-{''}
    if len(brands)==1: score=min(25,score+5)
    return score, f'{len(overlap)} meaningful keyword(s) overlap.' if overlap else 'No meaningful keywords overlap.'
def location_score(a,b):
    x,y=norm(a.get('location')),norm(b.get('location'))
    if not x or not y:return 0,'Location information is missing.'
    if x==y:return 20,'Both reports name the same campus location.'
    if any(x in g and y in g for g in LOCATION_GROUPS):return 15,'Reports point to connected campus locations.'
    if x.split()[0]==y.split()[0]:return 10,'Reports share a campus zone or building prefix.'
    return 0,'Locations are not mapped as nearby.'
def colour_score(a,b):
    x=COLOURS.get(norm(a.get('colour')),norm(a.get('colour'))); y=COLOURS.get(norm(b.get('colour')),norm(b.get('colour')))
    if not x or not y:return 0,'Colour information is missing.'
    if x==y:return 15,f'Both reports identify the colour as {x}.'
    if x in y or y in x:return 10,'Colours are related variants.'
    return 0,'Colours do not match.'
def date_score(a,b):
    try: diff=abs((date.fromisoformat(str(a.get('report_date'))[:10])-date.fromisoformat(str(b.get('report_date'))[:10])).days)
    except (TypeError,ValueError):return 0,'Date information is missing or invalid.'
    return ({0:15,1:13,2:11,3:9,4:7,5:5}.get(diff,3 if diff<=7 else 0),f'Reports are {diff} day(s) apart.')
def compare(a,b):
    parts=[category_score(a,b),keyword_score(a,b),location_score(a,b),colour_score(a,b),date_score(a,b)]
    score=sum(x[0] for x in parts); classification='Strong Match' if score>=85 else 'Possible Match' if score>=65 else 'Weak Match' if score>=40 else 'Do Not Display'
    return {'score':max(0,min(100,score)),'classification':classification,'breakdown':[{'factor':n,'score':v[0],'maximum':m,'explanation':v[1]} for n,m,v in zip(['Category','Description & keywords','Location','Colour','Date'],[25,25,20,15,15],parts)]}
def find_matches(source,candidates):
    if source.get('report_type') not in ('lost','found'):return []
    opposite='found' if source['report_type']=='lost' else 'lost'
    out=[]
    for c in candidates:
        if c.get('id')==source.get('id') or c.get('report_type')!=opposite or c.get('status','').lower() in {'returned','closed','rejected'}:continue
        result=compare(source,c)
        if result['score']>=40: out.append({**result,'report':c})
    return sorted(out,key=lambda x:(-x['score'],str(x['report'].get('created_at',''))),)
