import json,sys,collections,re,math,os,hashlib,time,subprocess,io,csv,zipfile,random,urllib.parse
from pathlib import Path
def get(url):
    cache=Path('.cache');cache.mkdir(exist_ok=True)
    f=cache/hashlib.sha256(url.encode()).hexdigest()
    if not f.exists():
        data=subprocess.check_output(['curl','--fail','-LsS','--max-time','380','--retry','3',url])
        if len(data)<10: raise ValueError('Empty response at '+url)
        f.write_bytes(data)
    return f.read_bytes()
def summarise(input_label,pulled,reasons,rows,cols,source,method,scope,sort,actions,headline,summary,extra=''):
    assert len(rows)>=10 and len(actions)==3 and len(rows)==len(set(r[0] for r in rows))
    assert all(len(r)==len(cols) and all(str(v).strip() for v in r) for r in rows)
    assert pulled==sum(reasons.values())+len(rows),(pulled,dict(reasons),len(rows))
    dest=Path('.')
    with open('data.csv','w',encoding='utf-8',newline='') as f:
        writer=csv.writer(f);writer.writerow(cols);writer.writerows(rows)
    sample=random.Random(161226).sample(list(enumerate(rows,1)),10)
    report=[input_label+' pulled: '+str(pulled),'Ranked rows kept: '+str(len(rows)),'Removed or consolidated (first applicable reason):']+['  '+k+': '+str(v) for k,v in reasons.items()]
    report+=['',extra,'Ranking: '+sort,'Method: '+method,'Limits: '+scope,'','10 random ranked rows, without replacement. Python seed 161226.','Rank | '+' | '.join(cols)]
    report.extend(' | '.join(map(str,[i]+list(r))) for i,r in sample)
    report+=['','Sources']+[a+' '+b for a,b in source]
    Path('quality-report.txt').write_text('\n'.join(report)+'\n')
    print('\n'.join(report[:3]),headline,summary,sep='\n')
    Path('analysis.json').write_text(json.dumps(dict(label=input_label,pulled=pulled,reasons=reasons,cols=cols,source=source,method=method,scope=scope,sort=sort,actions=actions,headline=headline,summary=summary,extra=extra,sample=sample),ensure_ascii=False))
import gzip,datetime
base='https://physionet.org/files/mimic-iv-demo/2.2/'
u=base+'hosp/labevents.csv.gz'
v=base+'hosp/d_labitems.csv.gz'
w=base+'icu/icustays.csv.gz'
source=[('MIMIC-IV Clinical Database Demo v2.2', 'https://physionet.org/content/mimic-iv-demo/2.2/'),('Open Database License (ODbL) 1.0','https://physionet.org/content/mimic-iv-demo/view-license/2.2/'),('Lab events',u),('Test dictionary',v),('ICU stays',w)]
def records(url):
    return csv.DictReader(io.StringIO(gzip.decompress(get(url)).decode()))
dt=datetime.datetime.fromisoformat
stays=collections.defaultdict(list)
test={r['itemid']:r['label'] for r in records(v) if r['label'] in ('Glucose','Lactate') and r['fluid']=='Blood'}
assert set(test.values())=={'Glucose','Lactate'}
length={}
for a in records(w):
    s=a['stay_id']
    assert s not in length
    start,end=dt(a['intime']),dt(a['outtime'])
    length[s]=(end-start).total_seconds()/3600
    stays[(a['subject_id'],a['hadm_id'])].append((s,start,end))
drops=collections.Counter()
seen=set()
observed=collections.defaultdict(set)
def reject(no,why):
    if no:drops[why]+=1
    return no
for total,a in enumerate(records(u),1):
    if reject(a['itemid'] not in test,'Not a named blood glucose or lactate test'):continue
    if reject(not a['charttime'] or not a['valuenum'] or not a['hadm_id'],'No linked admission, time or numeric result'):continue
    moment=dt(a['charttime'])
    matched=[(s,(moment-b).total_seconds()/3600) for s,b,e in stays.get((a['subject_id'],a['hadm_id']),[]) if b<=moment<e]
    if reject(len(matched)!=1,'Not within a single identifiable ICU stay'):continue
    s,hour=matched[0]
    j=int(hour//4)*4
    if reject(j>=48 or length[s]<j+4,'Outside the first 48 hours or incomplete interval'):continue
    ident=(s,test[a['itemid']],moment)
    if reject(ident in seen,'Repeated test type at the same time within a stay'):continue
    seen.add(ident)
    observed[(j,ident[1])].add(s)
rows=[]
for j in range(0,48,4):
    eligible={s for s,h in length.items() if h>=j+4}
    g=observed[(j,'Glucose')]
    l=observed[(j,'Lactate')]
    assert (g|l)<=eligible and len(eligible)>10
    rows.append([f'{j}–{j+4} h',len(eligible),len(g),len(l),len(g-l),round(100*len(g-l)/len(eligible),1)])
rows.sort(key=lambda r:(-r[4]/r[1],int(r[0].split('–')[0])))
drops['Distinct test events consolidated into aggregate intervals']=len(seen)-len(rows)
actions=[f'{rows[0][0]} · Review the largest share first. {rows[0][4]} of {rows[0][1]} stays had a glucose result without a recorded lactate in this window.',
f'{rows[1][0]} · Compare the {rows[1][2]} stays with a glucose record to the {rows[1][3]} with lactate. Ask which tests were available at the bedside outside the lab feed.',
f'{rows[2][0]} · Repeat the calculation in a larger local sample before using the {rows[2][5]}% figure to plan a demonstration.']
summarise('Laboratory records',total,drops,rows,['Hours after ICU entry','Full stays in window','Glucose','Lactate','Glucose only of the two','Share %'],source,
f'This analysis contains information from MIMIC-IV Clinical Database Demo v2.2 by Johnson and colleagues, PhysioNet (2023), available under the Open Database License 1.0. We matched numeric blood results to exactly one of {len(length)} ICU stays by patient, admission and chart time. We kept {len(seen):,} unique stay, test and time combinations. Each four-hour interval includes its start and excludes its end. Counts include only stays spanning the full interval. A stay counts once per test per interval.',
'This small, mixed ICU demo cannot estimate neuro-intensive care demand. Stays recur across windows and people can have several stays. No lab entry does not imply a missed test or a need to test. Blood results are distinct from tissue monitoring. Only aggregate counts are shown.',
'Highest percentage of eligible stays with glucose but no lactate entry first. Ties favour earlier intervals.',actions,
f'Glucose without a lactate record was most common {rows[0][0]} after ICU entry',
f'In the highest interval, {rows[0][5]}% of eligible stays had a glucose entry without a lactate entry. In the first four hours the share was {next(r[5] for r in rows if r[0]=="0–4 h")}%. These are separate four-hour snapshots from the first two days of intensive care. They give a device team a concrete question for a hospital partner about how much intermittent sampling appears in its data.')
