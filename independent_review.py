"""Independent source-to-report audit. No project imports or per-customer output."""
import csv,io,zipfile,json,requests,statistics,math
from collections import Counter, defaultdict
from decimal import Decimal as D
from datetime import datetime
from zoneinfo import ZoneInfo
from pathlib import Path
repo='Narendra-Jogi/Zippto-Night-Owl-Analytics'
r=requests.get('https://api.github.com/repos/'+repo,timeout=30)
print('Anonymous repository metadata',r.status_code,r.json().get('created_at'),r.json().get('visibility'))
r=requests.get('https://raw.githubusercontent.com/'+repo+'/main/Report.pdf',timeout=30)
print('Anonymous report',r.status_code,r.content==Path('Report.pdf').read_bytes())
data=requests.get('https://d2ufls9ug2ki79.cloudfront.net/uploaded/1797833337810-zippto_night_owl_v1.1.zip',timeout=90)
data.raise_for_status()
z=zipfile.ZipFile(io.BytesIO(data.content))
def get(name):
    return z.open(next(i for i in z.namelist() if i.split('/')[-1]==name and '__MACOSX' not in i))
def records(name):
    return csv.DictReader(io.TextIOWrapper(get(name+'.csv'),encoding='utf-8-sig'))
cost=json.load(get('cost_sheet.json'))
print('cost sheet',cost,flush=True)
cities={r['store_id']:r['city'] for r in records('stores')}
enabled={r['store_id'] for r in records('stores') if r['night_enabled'].lower() in ('true','1')}
arms={r['customer_id']:r['experiment_group'] for r in records('experiment_assignment')}
rider={int(r['hour']):D(r['rider_cost_per_order']) for r in records('cost_rider_by_hour')}
tz=ZoneInfo('Asia/Kolkata')
start=datetime(2026,9,28)
audit=Counter()
seen=set()
refund=Counter()
sales={}
for r in records('orders'):
    audit['raw']+=1
    audit['UTC']+=r['created_at'].endswith('Z')
    audit['city fixes']+=cities[r['store_id']]!=r['city']
    key=r['order_id']
    if key in seen:
        audit['duplicates']+=1
        continue
    seen.add(key)
    if r['is_test'].lower() in ('1','true'):
        audit['test']+=1
        continue
    audit[r['status']]+=1
    if r['status']=='REFUNDED':
        refund[key.removesuffix('-R')]-=D(r['gmv'])
    if r['status']!='DELIVERED': continue
    dt=datetime.fromisoformat(r['created_at'])
    if dt.tzinfo: dt=dt.astimezone(tz).replace(tzinfo=None)
    sales[key]=(dt,r['customer_id'],r['store_id'],D(r['gmv']),D(r['discount']),D(r['delivery_fee']),D(r['delivered_minutes'])<=D(r['promised_minutes']))
print(audit,'unlinked',len(set(refund)-sales.keys()),flush=True)
net,cm,gm,ref,ok,total,citycm,num,orders,shifts,variable,days,pre,weekly= [Counter() for _ in range(14)]
for key,(dt,u,s,v,d,f,on) in sales.items():
    night=dt.hour<4
    if dt<start:
        pre[u]+=1
        audit['prior nights']+=night
        continue
    c=cities[s]
    net[c]+=v-refund[key]
    total[night]+=1
    gm[night]+=v
    ref[night]+=refund[key]
    ok[night]+=on
    value=D(str(cost['gross_margin_on_goods']))*(v-d)+f-rider[dt.hour]-D(str(cost['packaging_cost_per_order']))
    cm[night]+=value
    if night:
        assert s in enabled
        orders[u]+=1
        citycm[c]+=value
        num[c]+=1
        shifts[s,dt.date()]+=1
        variable[u]+=float(value)
        weekly[(dt-start).days//7]+=1
    else: days[u]+=1
for s in enabled:
    expense=56*D(str(cost['night_store_cost_per_store_per_night_inr']))
    cm[True]-=expense
    citycm[cities[s]]-=expense
print('Q1',len(sales),'Q2',net,'Q3',100*total[True]/sum(total.values()))
for b in (False,True):
    print('Night?',b,'Q4-6,9',float(gm[b]/total[b]),100*ok[b]/total[b],float(cm[b]/total[b]),float(100*ref[b]/gm[b]),'CM',cm[b])
print('Q7',[(c,float(v/num[c])) for c,v in citycm.items()],'Q8',sum(v>=2 for v in orders.values()),len(orders),100*sum(v>=2 for v in orders.values())/len(orders))
print('shifts',len(shifts),'weekly',sorted(weekly.items()),'prior nights',audit['prior nights'])
for name,vals in [('Q12',orders),('Conversion',{u:100 for u in orders}),('Variable',variable),('Day',days)]:
    series=[[vals.get(u,0) for u,a in arms.items() if a==arm] for arm in ('control','free_delivery')]
    paid,free=map(statistics.mean,series)
    half=1.96*math.sqrt(sum(statistics.variance(x)/len(x) for x in series))
    print(name,paid,free,'relative',100*(free/paid-1),'gap',free-paid,'95%',free-paid-half,free-paid+half)
print('day comparisons',[(statistics.mean(pre[u] for u in arms if (u in orders)==b),statistics.mean(days[u] for u in arms if (u in orders)==b)) for b in [True,False]])
print('forecast',4*weekly[7],sum(weekly[i] for i in range(4,8)))
