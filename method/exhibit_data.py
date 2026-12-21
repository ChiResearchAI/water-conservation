import pandas as pd, json, sys
D=sys.argv[1]
num=lambda df,cols:[df.__setitem__(c,pd.to_numeric(df[c],errors='coerce')) for c in cols]
o=pd.read_csv(f'{D}/objective.csv',low_memory=False)
a=pd.read_csv(f'{D}/actualwateruse.csv',low_memory=False)
cii=pd.read_csv(f'{D}/ciiclassification.csv',low_memory=False)
wl=pd.read_csv(f'{D}/reportedrealwaterloss.csv',low_memory=False)
G=1/325851; MG=1e6
isM=lambda df: df.SUPPLIER_NAME.str.strip()=='Marina Coast Water District'
out={}
# MCWD components both years
mo=o[isM(o)].set_index('FY_START_DATE')
comp={}
for fy,lab in [('2023-07-01','FY2023-24'),('2024-07-01','FY2024-25')]:
    r=mo.loc[fy]
    comp[lab]=dict(obj_RI=r.OBJ_RI_BUDGET_GAL/MG,obj_RO=r.OBJ_RO_BUDGET_GAL/MG,obj_CII=r.OBJ_CII_DIMS_BUDGET_GAL/MG,obj_WL=r.OBJ_RWL_BUDGET_GAL/MG,
        obj_final=r.OBJ_FINAL_GAL/MG,use_res=r.AWU_POTABLE_TOTAL_RES_GAL/MG,use_cii=r.AWU_POTABLE_CII_DIMS_GAL/MG,use_wl=r.AWU_RWL_TOTAL_GAL/MG,use_total=r.AWU_TOTAL_OBJ_RELEVANT_DEMANDS_GAL/MG)
out['components']={k:{kk:round(vv,1) for kk,vv in v.items()} for k,v in comp.items()}
# statewide ratio FY25
o25=o[o.FY_START_DATE=='2024-07-01'].copy()
o25=o25[(o25.OBJ_FINAL_GAL>0)&(o25.AWU_TOTAL_OBJ_RELEVANT_DEMANDS_GAL>0)]
o25['ratio']=o25.AWU_TOTAL_OBJ_RELEVANT_DEMANDS_GAL/o25.OBJ_FINAL_GAL
bins=[i/20 for i in range(8,27)]  # 0.40..1.30
r=o25.ratio.clip(0.4,1.2999)
h=pd.cut(r,bins=bins,right=False).value_counts().sort_index()
out['ratio_hist']=[dict(lo=round(i.left,2),hi=round(i.right,2),n=int(n)) for i,n in h.items()]
out['ratio_stats']=dict(n=len(o25),median=round(o25.ratio.median(),3),over1=round((o25.ratio>1).mean(),3),mcwd=round(float(o25[isM(o25)].ratio.iloc[0]),3),share_lower=round(float((o25.ratio<o25[isM(o25)].ratio.iloc[0]).mean()),3),
   below_04=int((o25.ratio<0.4).sum()),above_13=int((o25.ratio>=1.3).sum()))
# scenarios: change only adopted residential standards; CII DIM budget held constant
# (23 CCR 968: CII DIM budget equals actual deliveries through June 30, 2028)
m=o25[isM(o25)].iloc[0]; pop=38377
RO=m.OBJ_RO_BUDGET_GAL; CII=m.OBJ_CII_DIMS_BUDGET_GAL; WL=m.OBJ_RWL_BUDGET_GAL; use=m.AWU_TOTAL_OBJ_RELEVANT_DEMANDS_GAL
sc=[('FY2024-25 as reported',m.OBJ_FINAL_GAL),
    ('Full year at 47 GPCD',pop*47*365+RO+CII+WL),
    ('2030: indoor 42 GPCD',pop*42*365+RO+CII+WL),
    ('2035: + residential outdoor 0.63',pop*42*365+RO*.63/.8+CII+WL),
    ('2040: + residential outdoor 0.55',pop*42*365+RO*.55/.8+CII+WL)]
out['scenarios']=[dict(label=k,obj=round(v/MG,1),use=round(use/MG,1),margin=round((v-use)/MG,1),margin_af=round((v-use)*G),pct=round(use/v*100,1)) for k,v in sc]
# LAM exclusion
num(a,['AWU_RES_LAM_EXCLUDED_IRR_GAL','AWU_POTABLE_TOTAL_RES_GAL'])
ma=a[isM(a)].set_index('FY_START_DATE')
out['lam']={lab:dict(excl=round(ma.loc[fy].AWU_RES_LAM_EXCLUDED_IRR_GAL/MG,1),res=round(ma.loc[fy].AWU_POTABLE_TOTAL_RES_GAL/MG,1)) for fy,lab in [('2023-07-01','FY2023-24'),('2024-07-01','FY2024-25')]}
a25=a[a.FY_START_DATE=='2024-07-01'].copy(); a25['s']=a25.AWU_RES_LAM_EXCLUDED_IRR_GAL/a25.AWU_POTABLE_TOTAL_RES_GAL
pos=a25[a25.AWU_RES_LAM_EXCLUDED_IRR_GAL>0]
out['lam_state']=dict(n_suppliers=int(a25.SUPPLIER_NAME.nunique()),n_report=int(len(pos)),median_share=round(float(pos.s.median()),3))
# CII
c25=cii[cii.FY_START_DATE=='2024-07-01'].copy(); num(c25,['CII_CLASS_NUM_CLASSIFIED_USERS','CII_CLASS_SC_TOTAL_NUM'])
c25=c25[c25.CII_CLASS_SC_TOTAL_NUM>0]; c25['p']=c25.CII_CLASS_NUM_CLASSIFIED_USERS/c25.CII_CLASS_SC_TOTAL_NUM
mc=c25[isM(c25)].iloc[0]
out['cii']=dict(classified=int(mc.CII_CLASS_NUM_CLASSIFIED_USERS),total=int(mc.CII_CLASS_SC_TOTAL_NUM),pct=round(float(mc.p),3),median=round(float(c25.p.median()),3),n=len(c25),share95=round(float((c25.p>=.95).mean()),3))
json.dump(out,open(sys.argv[2] if len(sys.argv)>2 else 'exhibit.json','w'),indent=1)
print(json.dumps(out,indent=1))
