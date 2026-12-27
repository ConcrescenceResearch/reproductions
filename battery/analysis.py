"""EIA 860M frozen January battery schedules. Run from workspace: python battery/analysis.py
Requires openpyxl. Endpoints October following cohort year, except 2026 October 2026.
"""
import csv, json, hashlib, re, math, sys
from pathlib import Path
from collections import Counter, defaultdict
import openpyxl
ROOT=Path(__file__).resolve().parent
FIXED='--fixed' in sys.argv
DATA=ROOT/'data'; OUT=ROOT/'outputs'/('fixed' if FIXED else ''); OUT.mkdir(parents=True,exist_ok=True)
if '--compare' in sys.argv:
    def load(path):
        with path.open(encoding='utf-8',newline='') as h:
            return {(r['cohort_year'],r['plant_id'],r['generator_id']):r for r in csv.DictReader(h) if int(r['lead_months'])<=6}
    a=load(ROOT/'outputs'/'panel.csv'); b=load(ROOT/'outputs'/'fixed'/'panel.csv')
    result={}
    for year in map(str,range(2023,2027)):
        keys=[k for k in a.keys() & b.keys() if k[0]==year]
        changed=[k for k in keys if a[k]['confirmed_by_3m']!=b[k]['confirmed_by_3m']]
        result[year]={'n':len(keys),'primary_confirmed':sum(int(a[k]['confirmed_by_3m']) for k in keys),'fixed_confirmed':sum(int(b[k]['confirmed_by_3m']) for k in keys),'changed_n':len(changed),'changed_mw':sum(float(a[k]['mw']) for k in changed)}
    (ROOT/'outputs'/'endpoint_comparison.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps(result,indent=2)); sys.exit(0)
def read(y,month):
    path=DATA/f'{month}_{y}.xlsx'
    w=openpyxl.load_workbook(path,read_only=True,data_only=True)
    result={}
    for sheet in ['Operating','Planned','Retired','Canceled or Postponed']:
        it=w[sheet].iter_rows(values_only=True)
        next(it); next(it); head=next(it)
        records=[]
        for values in it:
            r=dict(zip(head,values))
            if r.get('Plant ID') is None or r.get('Generator ID') is None: continue
            records.append(r)
        result[sheet]=records
    w.close()
    return result
def key(r): return str(r['Plant ID']).strip(),str(r['Generator ID']).strip()
def monthnum(y,m):
    try:
        y,m=int(y),int(m)
        return y*12+m-1 if 1<=m<=12 and 1900<=y<=2100 else None
    except (ValueError,TypeError): return None
def fmt(n): return '' if n is None else f'{n//12:04d}-{n%12+1:02d}'
def battery(r): return r.get('Technology')=='Batteries' or r.get('Energy Source Code')=='MWH'
def stage(r):
    m=re.match(r'\(([^)]+)\)',str(r.get('Status','')))
    return m.group(1) if m else 'unknown'
def endpoint(y):
    d=read(y,'october')
    ix=defaultdict(list)
    for sh,rs in d.items():
        for r in rs: ix[key(r)].append((sh,r))
    return ix
STATES=set('AL AK AZ AR CA CO CT DE DC FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY'.split())
allrows=[]; audits={}
for year in range(2023,2027):
    d=read(year,'january')
    endyear=year if FIXED else min(year+1,2026)
    idx=endpoint(endyear)
    plants=defaultdict(set)
    for sh in ('Operating','Planned'):
        for r in d[sh]: plants[str(r['Plant ID']).strip()].add('battery' if battery(r) else 'other')
    counts=Counter(key(r) for r in d['Planned'])
    audit=Counter()
    for r in d['Planned']:
        if not battery(r): continue
        k=key(r); n=monthnum(r.get('Planned Operation Year'),r.get('Planned Operation Month'))
        if n is None or n//12!=year: continue
        if (FIXED or year==2026) and n%12>6: continue
        if r.get('Plant State') not in STATES: continue
        if counts[k]!=1: audit['duplicate_baseline_excluded']+=1; continue
        entries=idx.get(k,[])
        if len(entries)>1:
            audit['duplicate_endpoint']+=1
            relevant=[(sh,obs) for sh,obs in entries if sh in ('Operating','Retired') and battery(obs)]
            dates={monthnum(obs.get('Operating Year'),obs.get('Operating Month')) for sh,obs in relevant}
            entries=[relevant[0]] if len(dates)==1 and relevant else []
        sh,obs=entries[0] if entries else ('Missing',{})
        if obs and not battery(obs):
            audit['nonbattery_endpoint']+=1
            sh,obs='Conflicting technology',{}
        actual=monthnum(obs.get('Operating Year'),obs.get('Operating Month')) if sh in ('Operating','Retired') else None
        deadline=n+3
        mature=deadline<=monthnum(endyear,10)
        if not mature: outcome='immature'
        elif actual is not None and actual<=deadline: outcome='on_time_90'
        elif actual is not None: outcome='late'
        elif sh in ('Planned','Canceled or Postponed'): outcome='late'
        else: outcome='unknown'
        if actual is not None and actual<n-12: audit['actual_far_before_plan']+=1
        if actual is not None and actual>monthnum(endyear,10): audit['future_actual']+=1
        try: mw=float(r['Nameplate Capacity (MW)'] or 0)
        except (ValueError,TypeError): mw=0
        if not math.isfinite(mw) or mw<=0:
            audit['invalid_mw_excluded']+=1
            continue
        row=dict(cohort_year=year,plant_id=k[0],generator_id=k[1],state=r.get('Plant State'),ba=r.get('Balancing Authority Code'),mw=mw,stage=stage(r),planned_month=fmt(n),lead_months=n-monthnum(year,1),outcome=outcome,observed_operating_month=fmt(actual),outcome_source=sh,confirmed_by_3m=int(outcome=='on_time_90'),late_status=('operated_late' if actual is not None and actual>deadline else 'still_planned' if sh=='Planned' and outcome=='late' else 'canceled_or_postponed' if sh=='Canceled or Postponed' and outcome=='late' else 'unresolved' if outcome=='unknown' else ''),on_time_month=('unknown' if outcome in ('unknown','immature') else int(actual is not None and actual<=n)),endpoint=f'{endyear}-10',co_location_proxy='other_technology_present' if 'other' in plants[k[0]] else 'battery_only_observed',scheduled_december=int(n%12==11))
        allrows.append(row);audit[outcome]+=1
    audits[str(year)]=dict(audit)
    print(year,len(allrows),dict(audit),flush=True)
with (OUT/'panel.csv').open('w',newline='',encoding='utf-8') as h:
    w=csv.DictWriter(h,fieldnames=list(allrows[0]));w.writeheader();w.writerows(allrows)
def agg(rows):
    out={}
    for r in rows:
        k=r['outcome']; o=out.setdefault(k,{'n':0,'mw':0});o['n']+=1;o['mw']+=r['mw']
    return out
summary={'fixed_same_year_endpoint':FIXED,'definition':'Within 3 calendar months after scheduled month; equal October endpoint in following year for full 2023–25 cohorts. 2026 Jan–July uses October 2026. Unknown missing or missing COD; late includes still planned and canceled. EIA plant-level co-location proxy is not proof of standalone status.','audit':audits,'hashes':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(DATA.glob('*.xlsx'))},'cohorts':{}}
for year in range(2023,2027):
    rr=[r for r in allrows if r['cohort_year']==year]
    group={}
    for label,fn in [('all',lambda r:'all'),('stage',lambda r:r['stage']),('december',lambda r:str(r['scheduled_december'])),('co_location',lambda r:r['co_location_proxy']),('resolved_only',lambda r:'unknown' if r['outcome']=='unknown' else 'resolved'),('battery_only_resolved',lambda r:'included' if r['co_location_proxy']=='battery_only_observed' and r['outcome']!='unknown' else 'excluded'),('jan_jul',lambda r:'jan_jul' if r['lead_months']<=6 else 'aug_dec')]:
        z=defaultdict(list)
        for r in rr:z[fn(r)].append(r)
        group[label]={k:agg(v) for k,v in z.items()}
    summary['cohorts'][str(year)]=group
(OUT/'summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')

