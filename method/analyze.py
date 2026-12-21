import pandas as pd, json, sys
D=sys.argv[1]
o=pd.read_csv(f'{D}/objective.csv',low_memory=False)
a=pd.read_csv(f'{D}/actualwateruse.csv',low_memory=False)
cii=pd.read_csv(f'{D}/ciiclassification.csv',low_memory=False)
fy='2024-07-01'
o25=o[o.FY_START_DATE==fy].copy()
o25=o25[(o25.OBJ_FINAL_GAL>0)&(o25.AWU_TOTAL_OBJ_RELEVANT_DEMANDS_GAL>0)]
o25['ratio']=o25.AWU_TOTAL_OBJ_RELEVANT_DEMANDS_GAL/o25.OBJ_FINAL_GAL
m=o25[o25.SUPPLIER_NAME.str.strip()=='Marina Coast Water District'].iloc[0]
print('n suppliers FY25',len(o25),'MCWD ratio',round(m.ratio,3),'pctile (share with lower ratio)',round((o25.ratio<m.ratio).mean(),3),'median',round(o25.ratio.median(),3),'share over 1.0',round((o25.ratio>1).mean(),3))
# LAM-excluded irrigation share statewide
a25=a[a.FY_START_DATE==fy].copy()
for c in ['AWU_RES_LAM_EXCLUDED_IRR_GAL','AWU_POTABLE_TOTAL_RES_GAL']:
    a[c]=pd.to_numeric(a[c],errors='coerce'); a25[c]=pd.to_numeric(a25[c],errors='coerce')
a25['excl_share']=a25.AWU_RES_LAM_EXCLUDED_IRR_GAL/a25.AWU_POTABLE_TOTAL_RES_GAL
print('LAM-excluded share: suppliers reporting >0:',(a25.AWU_RES_LAM_EXCLUDED_IRR_GAL>0).sum(),'median among those',round(a25.loc[a25.AWU_RES_LAM_EXCLUDED_IRR_GAL>0,'excl_share'].median(),3))
ma=a[a.SUPPLIER_NAME.str.strip()=='Marina Coast Water District'].set_index('FY_START_DATE')
print('MCWD excl share',(ma.AWU_RES_LAM_EXCLUDED_IRR_GAL/ma.AWU_POTABLE_TOTAL_RES_GAL).round(3).to_dict())
# CII classification statewide FY25
c25=cii[cii.FY_START_DATE==fy].copy()
for c in ['CII_CLASS_NUM_CLASSIFIED_USERS','CII_CLASS_SC_TOTAL_NUM']: c25[c]=pd.to_numeric(c25[c],errors='coerce')
c25=c25[c25.CII_CLASS_SC_TOTAL_NUM>0]
c25['pct']=c25.CII_CLASS_NUM_CLASSIFIED_USERS/c25.CII_CLASS_SC_TOTAL_NUM
mc=c25[c25.SUPPLIER_NAME.str.strip()=='Marina Coast Water District'].iloc[0]
print('CII classified pct MCWD',round(mc.pct,3),'statewide median',round(c25.pct.median(),3),'n',len(c25),'share>=0.95',round((c25.pct>=0.95).mean(),3),'MCWD pctile',round((c25.pct<mc.pct).mean(),3))
# scenarios (gal) holding FY25 pop and use
G=1/325851
pop=38377; RO=m.OBJ_RO_BUDGET_GAL; CII=m.OBJ_CII_DIMS_BUDGET_GAL; WL=m.OBJ_RWL_BUDGET_GAL
use=m.AWU_TOTAL_OBJ_RELEVANT_DEMANDS_GAL
sc={}
sc['FY2024-25 as reported']=m.OBJ_FINAL_GAL
sc['Full year at 47 GPCD (2025 standard)']=pop*47*365+RO+CII+WL
sc['Indoor 42 GPCD (2030)']=pop*42*365+RO+CII+WL
sc['Indoor 42 + outdoor LEF 0.63 (2035)']=pop*42*365+RO*0.63/0.8+CII+WL
sc['Indoor 42 + outdoor LEF 0.55 (2040)']=pop*42*365+RO*0.55/0.8+CII+WL
rows=[]
for k,v in sc.items():
    rows.append(dict(scenario=k,objective_MG=round(v/1e6,1),use_MG=round(use/1e6,1),margin_MG=round((v-use)/1e6,1),margin_AF=round((v-use)*G),use_pct_of_obj=round(use/v*100,1)))
print(pd.DataFrame(rows).to_string())
swing=(ma.loc['2023-07-01','AWU_RES_LAM_EXCLUDED_IRR_GAL']-ma.loc['2024-07-01','AWU_RES_LAM_EXCLUDED_IRR_GAL'])
print('LAM-excluded swing MG',round(swing/1e6,1),'AF',round(swing*G))
json.dump(dict(rows=rows,swing_MG=round(swing/1e6,1),ratio=float(m.ratio)),open('/tmp/mcwd_scripts/out.json','w'))
