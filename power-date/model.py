"""POWER-DATE-01 model. Reads nothing hidden: every input below is a dated public claim recorded in sites.json, power.json, economics.json or backtest.json."""
import csv, json, statistics as st
from datetime import date, timedelta
from calendar import monthrange
D = date.fromisoformat
ASOF = D('2026-12-21')
WIDTH = {'B': (-1, 3), 'C': (-1, 6), 'D': (0, 12), 'E': (0, 24)}
SEC = 'https://www.sec.gov/Archives/edgar/data/'

def add(d, m):
    y, k = divmod(d.month - 1 + m, 12); y += d.year; k += 1
    last = monthrange(y, k)[1]
    return date(y, k, last if d.day == monthrange(d.year, d.month)[1] else min(d.day, last))

def window(claim, stage, asof, overlay=0):
    a, b = WIDTH[stage]
    return max(add(claim, a), asof), max(add(claim, b + overlay), asof)

RATE = {'low': 311e6/120/25, 'base': st.median([3e9/120/168, 5.5e9/180/216, 9.5e9/300/168, 190114, 10.2e9/144/590, 311e6/120/25]), 'high': 190114}

# id, name, phase, MW, claim text, claimed date, event, stage, why, confidence, monthly revenue ($), revenue basis, next document, sources
S = [
 ('corsicana','Riot, Corsicana','First 400 MW',400,'September 2027','2027-09-30','Powered pads handed to the tenant','C','A 400 MW substation has been live since April 2024. In May 2025, Riot said more substation work would finish in early 2026. We found no report that it did. Riot says ERCOT approved the expansion.','Medium',130*400e3,'First-year base rent in its own lease: $130 per kilowatt a month, rising 3% a year. Land and power, not a finished building.','A notice that the added substation work is in service',[SEC+'1167419/000110465926122368/riot-ex99d1.htm',SEC+'1167419/000110465926122417/riot-20260930x10q.htm','https://www.riotplatforms.com/riot-platforms-reports-first-quarter-2025-financial-results-current-operational-and-financial-highlights/']),
 ('helios','Galaxy, Helios','Phase II, 260 MW',260,'Second quarter of 2027','2027-06-30','First data halls handed over','C','Galaxy says ERCOT confirmed the power. Construction is under way.','Medium',190114*260,'Its own leases: more than $1.2B a year for 526 MW.','An approval to energize Phase II',[SEC+'1859392/000185939226000108/glxy-20260930xpressrelease.htm','https://www.galaxy.com/newsroom/ercot-confirms-1-63-gw-of-base-load-power-capacity-at-galaxys-helios-data-center-campus']),
 ('barber-lake','Cipher, Barber Lake','All halls, 300 MW gross',168,'Fourth quarter of 2026 to first quarter of 2027','2027-03-31','Data halls handed over one by one','C','Cipher says the site is approved for 300 MW and on track with its amended schedule.','Medium',3.8e9/120,'Its own lease: $3.8B over the first 10 years.','A filing that reports the first hall delivered',[SEC+'1819989/000181998926000043/barberlakeleaseamendmentpr.htm',SEC+'1819989/000181998926000009/cifr-20251231.htm']),
 ('black-pearl','Cipher, Black Pearl','Remaining halls',None,'Through year-end 2026','2026-12-31','More data halls online','B','The first halls were delivered in August. Cipher reports halls being energized.','High',5.5e9/180,'Its own lease: about $5.5B over 15 years. This is the whole site, so the part still waiting is worth less.','A count of megawatts delivered, hall by hall',[SEC+'1819989/000181998926000047/exh991-q326_earningsxprxvf.htm',SEC+'1819989/000181998926000038/cipherdigital_businessup.htm']),
 ('pecos','Core Scientific, Pecos','185 MW',185,'First half of 2027','2027-06-30','First delivery to AMD','D','Core Scientific\'s annual report lists about 300 MW of power here. A November slide shows another 200 MW or so still under grid study. We cannot tell which one this lease relies on.','Low',RATE['base']*185,'Our estimate. No price is public, so we used the middle of six Texas-linked leases.','A filing that reports power work or a first billing date',[SEC+'1839341/000183934126000028/q3fy26earningsdeckvfinal.htm']),
 ('rockdale','Riot, Rockdale','First 96 MW of the AI lab lease',96,'December 2027','2027-12-31','First deployment, rent starts','C','Riot says the power is secured and the substation is being developed. It delivered 25 MW to AMD here in May 2026.','Medium',9.1e9/240/191*96,'Its own lease: $9.1B over 20 years for 191 MW.','A substation completion notice',[SEC+'1167419/000110465926093406/riot-20260810xex99d2.htm']),
 ('childress','IREN, Childress','Horizons 2 to 4, 150 MW',150,'First quarter of 2027. We read this from a filing that does not name the site.','2027-03-31','Delivery to Microsoft','B','Late-stage construction at a site that already has power. In November, IREN moved some capacity due by year-end to the next quarter, citing a customer design change, supply timing and other companies. The filing does not name the site.','Medium',9.7e9/60/200*150,'Three quarters of its cloud contract: $9.7B over 5 years for 200 MW. This includes the chips, so do not compare it with rent.','A filing with a new delivery date',[SEC+'1878848/000187884826000066/iren-20260930.htm',SEC+'1878848/000187884826000051/irenreportsfy26results.htm']),
 ('sweetwater','IREN, Sweetwater 1','First phase, size not stated',None,'2027','2027-12-31','Expansion "in build"','B','The substation has been live since May 2026. IREN says construction is well under way.','High',None,'Size and tenant are not public.','A stated size, tenant and month',[SEC+'1878848/000187884826000025/irenreportsq3fy26results.htm',SEC+'1878848/000187884826000065/irenreportsq1-fy27result.htm']),
 ('matador','Fermi America, Matador','First 600 MW',600,'"Beginning in 2027"','2027-12-31','Power capacity begins. We count the end of 2027','D','Texas issued the air permits, which are being challenged in court. A customer has agreed to prepay $200M, but the lease is not signed.','Low',None,'No signed lease to price.','A signed lease and a ruling on the permits',[SEC+'2071778/000121390026118351/ea031197701ex99-1.htm',SEC+'2071778/000207177826000058/frmi-20260930.htm']),
 ('abilene','Stargate, Abilene','Last six of eight buildings',None,'Mid-2026 (reported in 2025)','2026-06-30','Campus complete','A','Oracle announced completion on December 14, 2026. It calls the campus early. No filing we opened gives the date power reached each building.','High',None,'Reported complete.','An ERCOT or utility energization record',[SEC+'1341439/000119312526495937/orcl-ex99_1.htm','https://www.datacenterdynamics.com/en/news/crusoe-begins-construction-on-second-phase-of-abilene-texas-data-center-campus-will-add-six-buildings']),
]
EXIT = {
 'corsicana':'Rent credits after 60 days late. Tenant may end the phase after 270 days.',
 'helios':'Not found. Galaxy guarantees completion, with no cap.',
 'barber-lake':'180 days late, or 300 for events outside its control, in a November 2025 filing. The later annual report gives no day count.',
 'black-pearl':'Rent credits for missed milestones. Tenants may leave after long delays. No day count given.',
 'childress':'Delay credits apply, but not for changes Microsoft asks for. No day count given.',
 'matador':'No signed lease.','abilene':'Not public.','sweetwater':'No tenant named.'}
sites = []
for i,n,ph,mw,ct,cd,ev,sg,why,conf,rev,basis,nxt,src in S:
    lo = hi = None
    if sg != 'A': lo, hi = window(D(cd), sg, ASOF, 6 if i=='pecos' else 0)   # overlay: Pecos approval status is unknown. Elsewhere approval or energization is reported, or the site is outside ERCOT
    band = [RATE['low']*mw, RATE['high']*mw] if rev and mw and i not in ('childress',) else None
    sites.append(dict(id=i,name=n,phase=ph,mw=mw,claim=ct,claimed=cd,event=ev,stage=sg,why=why,confidence=conf,lo=lo and str(lo),hi=hi and str(hi),
        month=rev and round(rev/1e6,1),band=band and [round(b/1e6,1) for b in band],basis=basis,exit=EXIT.get(i,'Not found.'),next=nxt,sources=src))

# Backtest. actual = (first possible day, last possible day). Error uses the midpoint.
B = [
 ('Sweetwater 1 substation','IREN',1400,'2025-01-07','2026-04-01','2026-04-30','E','2026-05-01','2026-05-01',True,SEC+'1878848/000187884825000003/irendec2024monthlyupdate.htm',SEC+'1878848/000187884826000025/irenreportsq3fy26results.htm',''),
 ('Childress phases 4 and 5','IREN',300,'2025-01-07','2025-01-01','2025-06-30','B','2025-06-05','2025-07-07',True,SEC+'1878848/000187884825000003/irendec2024monthlyupdate.htm',SEC+'1878848/000114036125024971/ef20051646_ex99-1.htm','Bitcoin mining load'),
 ('Helios Phase I','Galaxy',133,'2025-05-13','2026-01-01','2026-06-30','B','2026-06-30','2026-06-30',True,SEC+'1859392/000185939225000005/glxy-20250331.htm',SEC+'1859392/000185939226000084/glxy-20260630xpressrelease.htm','In service "by quarter end", so scored on the last day'),
 ('Rockdale, AMD 25 MW','Riot',25,'2026-01-16','2026-05-01','2026-05-31','B','2026-05-01','2026-05-31',True,SEC+'1167419/000110465926004551/riot-20260116xex99d1.htm',SEC+'1167419/000110465926093406/riot-20260810xex99d2.htm','Site already had power'),
 ('Black Pearl, first halls','Cipher',None,'2025-11-03','2026-08-01','2026-08-31','B','2026-08-01','2026-08-04',True,SEC+'1819989/000181998925000110/ciphermining_businessupd.htm',SEC+'1819989/000181998926000038/cipherdigital_businessup.htm','In February 2026 Cipher moved this to late 2026, then delivered on the first date. Its lease milestone dates were amended three times between November 2025 and July 2026'),
 ('Abilene, first two buildings','Crusoe',200,'2025-03-19','2025-01-01','2025-06-30','E','2025-06-01','2025-09-30',True,'https://www.datacenterdynamics.com/en/news/crusoe-begins-construction-on-second-phase-of-abilene-texas-data-center-campus-will-add-six-buildings','https://www.crusoe.ai/resources/newsroom/crusoe-announces-flagship-abilene-data-center-is-live','Exact day not published'),
 ('Horizon 1, Childress','IREN',50,'2025-04-04','2025-07-01','2025-12-31','B','2026-08-01','2026-08-31',False,SEC+'1878848/000187884825000031/pressreleasemarch2025mon.htm',SEC+'1878848/000187884826000066/iren-20260930.htm','Claim was commissioning. The report is customer acceptance, a later step'),
 ('Abilene, last six buildings','Crusoe',None,'2025-03-19','2026-04-01','2026-06-30','E','2026-12-14','2026-12-14',False,'https://www.datacenterdynamics.com/en/news/crusoe-begins-construction-on-second-phase-of-abilene-texas-data-center-campus-will-add-six-buildings',SEC+'1341439/000119312526495937/orcl-ex99_1.htm','Completion, not power. Oracle calls it ahead of schedule, against a schedule we have not seen'),
 ('Corsicana, first substation','Riot',400,'2023-03-02','2023-10-01','2023-12-31','E','2024-02-22','2024-04-18',True,'https://www.riotplatforms.com/riot-reports-full-year-2022-financial-results-current-operational-and-financial-highlights/','https://www.riotplatforms.com/riot-energizes-new-corsicana-facility-in-navarro-county-texas/','Bitcoin mining load'),
 ('Garden City','Applied Digital',200,'2023-01-09','2023-02-01','2023-02-28','E','2023-10-09','2023-10-20',True,'https://ir.applieddigital.com/news-events/press-releases/detail/49/x','https://ir.applieddigital.com/news-events/press-releases/detail/74/applied-digital-announces-energization-of-its-200-megawatt','Bitcoin hosting load. The company named regulatory approval as the main timing risk'),
 ('Barber Lake Phase I','Cipher',244,'2026-02-24','2026-07-01','2026-09-30','C',None,None,False,SEC+'1819989/000181998926000009/cifr-20251231.htm',SEC+'1819989/000181998926000043/barberlakeleaseamendmentpr.htm','Delivery now expected hall by hall through March 2027, after tenant change orders'),
]
POWERED = {'Childress phases 4 and 5','Helios Phase I','Rockdale, AMD 25 MW','Black Pearl, first halls','Horizon 1, Childress'}
FIRST = {'Childress phases 4 and 5':'E','Helios Phase I':'D','Rockdale, AMD 25 MW':'E','Black Pearl, first halls':'E','Horizon 1, Childress':'E'}  # stages in our first run
bt = []
for n,co,mw,asof,ps,pe,sg,a,b,scored,cu,au,note in B:
    r = dict(name=n,company=co,mw=mw,asof=asof,period_start=ps,claimed=pe,stage=sg,actual_first=a,actual_last=b,scored=scored,powered=n in POWERED,claim_url=cu,actual_url=au,note=note)
    if a:
        mid = D(a) + timedelta(days=(D(b)-D(a)).days//2)
        lo, hi = window(D(pe), sg, D(asof)); centre = lo + timedelta(days=(hi-lo).days//2)
        r.update(actual=str(mid),days=(mid-D(pe)).days,days_min=(D(a)-D(pe)).days,days_max=(D(b)-D(pe)).days,lo=str(lo),hi=str(hi),inside=lo<=mid<=hi,rule_days=(mid-centre).days)
    else: r.update(actual=None,days=None,days_so_far=(ASOF-D(pe)).days)
    # held: at most 7 days late on the latest possible day. late: more than 7 days late on the earliest possible day, or not reported.
    r['result']='late' if not a or r['days_min']>7 else 'held' if r['days_max']<=7 else 'unclear'
    if a and n in FIRST:
        l2,h2=window(D(pe),FIRST[n],D(asof)); r['first_run']=dict(inside=l2<=mid<=h2,rule_days=(mid-l2-timedelta(days=(h2-l2).days//2)).days)
    bt.append(r)
def summary(rows):
    a=[abs(r['days']) for r in rows]; b=[abs(r['rule_days']) for r in rows]
    return dict(n=len(rows),inside=sum(r['inside'] for r in rows),claim_median=st.median(a),claim_mean=round(st.mean(a),1),rule_median=st.median(b),rule_mean=round(st.mean(b),1),early=sum(r['days']<0 for r in rows),late=sum(r['days']>0 for r in rows))
CONTESTED={'Horizon 1, Childress','Abilene, last six buildings','Barber Lake Phase I'}
strict=lambda p:[sum(r['powered']==p and r['name'] not in CONTESTED and (not h or r['result']=='held') for r in bt) for h in (1,0)]
out = dict(strict=dict(powered=strict(True),new=strict(False)),asof=str(ASOF),rate={k:round(v) for k,v in RATE.items()},sites=sites,backtest=bt,scored=summary([r for r in bt if r['scored']]),with_loose=summary([r for r in bt if r['actual']]),
  due=len(bt),held=sum(r['result']=='held' for r in bt),unclear=sum(r['result']=='unclear' for r in bt),late=sum(r['result']=='late' for r in bt),powered={k:sum(r['powered'] and (k=='n' or r['result']==k) for r in bt) for k in('n','held','late','unclear')},new={k:sum((not r['powered']) and (k=='n' or r['result']==k) for r in bt) for k in('n','held','late','unclear')},clock=dict(target='2027-09-11',credits=str(D('2027-09-11')+timedelta(days=60)),exit=str(D('2027-09-11')+timedelta(days=270)),cap_m=round(130*400e3*12/365*270/1e6)))
json.dump(out,open('ledger.json','w',encoding='utf8'),indent=1,ensure_ascii=False)
with open('power-date-ledger.csv','w',newline='',encoding='utf8') as f:
    w=csv.writer(f); w.writerow(['table','name','phase_or_note','mw','claimed_date','event','stage','range_start','range_end','confidence','late_delivery_terms','avg_contract_revenue_per_month_usd_m','actual_or_reported','days_from_claim','sources'])
    for x in sites: w.writerow(['site',x['name'],x['phase'],x['mw'],x['claimed'],x['event'],x['stage'],x['lo'],x['hi'],x['confidence'],x['month'],'','',' '.join(x['sources'])])
    for r in bt: w.writerow(['date that came due',r['name'],r['note'],r['mw'],r['claimed'],'',r['stage'],r.get('lo'),r.get('hi'),'','','',r['actual'],r['days'],r['claim_url']+' '+r['actual_url']])
if __name__=='__main__':
    print(out['rate'],out['scored'],out['with_loose'],out['due'],out['held'],out['unclear'],out['late'],out['powered'],out['new'],out['clock'])
    f=[r.get('first_run',r) for r in bt if r['scored'] and r['name'] not in('Corsicana, first substation','Garden City')]; print('first run',sum(x['inside'] for x in f),len(f),st.median(abs(x['rule_days']) for x in f))
    for x in sites: print(x['name'],x['claimed'],x['stage'],x['lo'],x['hi'],x['confidence'],x['month'],x['band'])
    for r in bt: print(r['name'],r['claimed'],r['actual'],r['days'],r.get('lo'),r.get('hi'),r.get('inside'),r.get('rule_days'))
