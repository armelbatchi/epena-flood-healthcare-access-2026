#!/usr/bin/env python3
"""Reproduce descriptive statistics from supplied aggregate observations."""
import csv
from pathlib import Path
from math import sqrt
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
R=Path(__file__).resolve().parents[1]
for folder in ('outputs','figures'):
    (R/folder).mkdir(exist_ok=True)
with (R/'data/reported_aggregate_results.csv').open(encoding='utf-8') as f:
    rows=list(csv.DictReader(f))
d={r['variable']:r['value'] for r in rows}
def v(k): return float(d[k])
def wilson(x,n):
    z=1.959963984540054; p=x/n; den=1+z*z/n
    c=(p+z*z/(2*n))/den; h=z*sqrt(p*(1-p)/n+z*z/(4*n*n))/den
    return c-h,c+h
out=[]
def add(metric,value,unit='proportion',lo='',hi=''):
    out.append([metric,value,unit,lo,hi])
def prop(metric,x,n):
    lo,hi=wilson(x,n); add(metric,x/n,'proportion',lo,hi)
def matrix(prefix,TP,FN,FP,TN,total):
    assert TP+FN+FP+TN==total
    for name,x,n in [('sensitivity',TP,TP+FN),('specificity',TN,TN+FP),('accuracy',TP+TN,total),('ppv',TP,TP+FP),('npv',TN,TN+FN)]: prop(prefix+'_'+name,x,n)
flood=[v('validation_'+k) for k in ['tp','fn','fp','tn']]
alert=[v('triage_'+k) for k in ['tp','fn','fp','tn']]
matrix('flood',*flood,v('validation_reference_points'))
matrix('alert',*alert,v('validation_village_weeks'))
add('july_august_rain_departure',(v('july_august_2026')/v('july_august_historical_median')-1)*100,'percent')
add('october_rain_departure',(v('oct9_24_2026')/v('oct9_24_hist_median')-1)*100,'percent')
add('affected_people_per_household',v('affected_people')/v('affected_households'),'people/household')
prop('village_indicator_sensitivity',v('flooded_villages_with_water_near_core'),v('flooded_villages'))
prop('village_indicator_specificity',v('total_villages')-v('flooded_villages')-v('other_villages_water_near_core'),v('total_villages')-v('flooded_villages'))
n=v('total_villages'); before=v('within_120_before'); during=v('within_120_during'); left=v('crossed_outside_120'); entered=v('crossed_inside_120')
assert before-left+entered==during
add('access_before',before/n); add('access_during',during/n); add('access_difference',(during-before)/n*100,'percentage points')
add('within_both_periods',before-left,'villages'); add('outside_both_periods',n-before-entered,'villages')
add('median_travel_time_difference',v('median_during')-v('median_before'),'minutes')
e0,e1,c0,c1=[v(k) for k in ['exposed_pre_consults','exposed_event_consults','comparison_pre_consults','comparison_event_consults']]
add('exposed_consultation_change',(e1/e0-1)*100,'percent'); add('comparison_consultation_change',(c1/c0-1)*100,'percent')
add('crude_ratio_of_relative_changes',(e1/e0)/(c1/c0),'ratio')
r0=v('referrals_completed_before')/101; r1=v('referrals_completed_event')/82
prop('referral_before',v('referrals_completed_before'),101); prop('referral_during',v('referrals_completed_event'),82); add('referral_difference',(r1-r0)*100,'percentage points')
add('alert_reference_prevalence',(alert[0]+alert[1])/sum(alert))
with (R/'outputs/derived_metrics.csv').open('w',newline='',encoding='utf-8') as f:
    w=csv.writer(f); w.writerow(['metric','value','unit','wilson_95_lower','wilson_95_upper']); w.writerows(out)
# Separate plots of aggregate quantities; no spatial maps are implied.
plt.rcParams.update({'font.size':11,'axes.spines.top':False,'axes.spines.right':False})
def save(fig,name):
    fig.tight_layout(); fig.savefig(R/'figures'/f'{name}.png',dpi=300,bbox_inches='tight'); fig.savefig(R/'figures'/f'{name}.svg',bbox_inches='tight'); plt.close(fig)
fig,ax=plt.subplots(figsize=(6.7,4)); x=[0,1]; ax.bar([i-.18 for i in x],[v('july_august_historical_median'),v('oct9_24_hist_median')],.36,label='Historical median'); ax.bar([i+.18 for i in x],[v('july_august_2026'),v('oct9_24_2026')],.36,label='2026'); ax.set_xticks(x,['July–August','October 9–24']); ax.set_ylabel('Rainfall (mm)'); ax.legend(frameon=False); save(fig,'Figure_1_Rainfall')
fig,ax=plt.subplots(figsize=(6.7,4)); ax.plot([0,1],[e0,e1],marker='o',label='Exposed (6 facilities)'); ax.plot([0,1],[c0,c1],marker='o',label='Comparison (6 facilities)'); ax.set_xticks([0,1],['Before flood','During flood']); ax.set_ylabel('Mean weekly consultations per facility'); ax.set_ylim(0,75); ax.legend(frameon=False); save(fig,'Figure_2_Consultations')
fig,ax=plt.subplots(figsize=(6.7,4)); ax.bar(['Before flood','During flood'],[before,during]); ax.set_ylim(0,n); ax.set_ylabel('Villages within 120 minutes of care'); ax.bar_label(ax.containers[0],fmt='%.0f'); save(fig,'Figure_3_Access')
print(f'Calculated {len(out)} descriptive metrics; output and three figures saved.')
