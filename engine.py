import os, sqlite3, time, json
from pathlib import Path
import numpy as np
import pandas as pd
import joblib
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error
from xgboost import XGBRegressor
ROOT=Path(__file__).parent
DATA=ROOT/'data'; DATA.mkdir(exist_ok=True)
FEATURES=['price','base_price','competitor','inventory','clicks','season','hour','segment','recent_orders']
def generate(n=50000):
 r=np.random.default_rng(42); base=r.uniform(100,5000,n); price=base*r.uniform(.8,1.2,n); competitor=base*r.uniform(.85,1.15,n); inventory=r.integers(0,300,n); clicks=r.integers(10,1000,n); season=r.uniform(.7,1.8,n); hour=r.integers(0,24,n); segment=r.integers(0,3,n); recent=r.integers(0,40,n)
 demand=np.maximum(0,(clicks*.025+recent*.4+3)*season*(price/base)**-1.7*(competitor/base)**.7*(1+segment*.08)*(1+.15*np.cos((hour-18)*np.pi/12))+r.normal(0,2,n))
 df=pd.DataFrame(dict(sku=[f'SKU{i:05d}' for i in range(n)],price=price,base_price=base,competitor=competitor,inventory=inventory,clicks=clicks,season=season,hour=hour,segment=segment,recent_orders=recent,demand=demand)); from catalog import enrich; df=enrich(df); df.to_csv(DATA/'retail.csv',index=False); return df

def train():
 df=pd.read_csv(DATA/'retail.csv') if (DATA/'retail.csv').exists() else generate(); train=df.sample(frac=.8,random_state=42); test=df.drop(train.index); models={'xgb':XGBRegressor(n_estimators=100,max_depth=5,n_jobs=2,random_state=42),'rf':RandomForestRegressor(n_estimators=60,max_depth=12,n_jobs=2,random_state=42)}; metrics={}
 for name,m in models.items():
  m.fit(train[FEATURES],train.demand); metrics[name]=float(mean_absolute_error(test.demand,m.predict(test[FEATURES])))
 joblib.dump(models,DATA/'models.tmp'); os.replace(DATA/'models.tmp',DATA/'models.joblib'); (DATA/'metrics.json').write_text(json.dumps(metrics,indent=2)); return metrics

def optimize(row,models):
 base=float(row['base_price']); current=float(row['price']); stock=int(row['inventory']); flash=row['clicks']>800 and row['recent_orders']>30
 lo=max(base*.75,current*.9); hi=min(base*1.25,current*1.1,float(row['competitor'])*1.1)
 if flash: hi=min(hi,current*1.03)
 if hi<lo: lo=hi=current
 prices=np.linspace(lo,hi,21); frame=pd.DataFrame([dict(row,price=p) for p in prices])[FEATURES]; demand=np.maximum(0,(models['xgb'].predict(frame)+models['rf'].predict(frame))/2); sold=np.minimum(stock,demand); score=prices*sold-.15*base*np.maximum(demand-stock,0)-.02*base*np.maximum(stock-sold,0); i=int(np.argmax(score)) if stock else int(np.argmin(abs(prices-current))); elasticity=float(np.log(max(demand[-1],.01)/max(demand[0],.01))/np.log(prices[-1]/prices[0])) if prices[-1]!=prices[0] else 0.; baseline_frame=pd.DataFrame([dict(row,price=current)])[FEATURES]; baseline_demand=max(0.,float((models['xgb'].predict(baseline_frame)[0]+models['rf'].predict(baseline_frame)[0])/2)); baseline_revenue=current*min(stock,baseline_demand); baseline_score=baseline_revenue-.15*base*max(baseline_demand-stock,0)-.02*base*max(stock-baseline_demand,0); return dict(baseline_demand=round(baseline_demand,2),baseline_revenue=round(baseline_revenue,2),baseline_score=round(baseline_score,2),optimized_score=round(float(score[i]),2),candidate_count=len(prices),price_min=round(float(lo),2),price_max=round(float(hi),2),expected_sales=round(float(sold[i]),2),price=round(float(prices[i]),2),demand=round(float(demand[i]),2),revenue=round(float(prices[i]*sold[i]),2),elasticity=round(elasticity,3),flash=bool(flash),inventory=stock)

def db():
 c=sqlite3.connect(DATA/'history.db',timeout=15); c.row_factory=sqlite3.Row; c.execute('CREATE TABLE IF NOT EXISTS history(id INTEGER PRIMARY KEY, sku TEXT, ts REAL, result TEXT)'); c.execute('CREATE TABLE IF NOT EXISTS state(sku TEXT PRIMARY KEY, payload TEXT)'); return c
if __name__=='__main__':
 import sys
 print(generate().shape if '--generate' in sys.argv else train())
