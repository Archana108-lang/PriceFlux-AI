import json,time,os
from contextlib import asynccontextmanager
from fastapi import FastAPI,HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse,Response
from pydantic import BaseModel,Field
from prometheus_client import Counter,Histogram,generate_latest,CONTENT_TYPE_LATEST
from engine import *
from catalog import enrich
COUNT=Counter('pricing_updates_total','Pricing updates'); LAT=Histogram('pricing_latency_seconds','Pricing latency'); FLASH=Counter('pricing_flash_total','Flash detections')
@asynccontextmanager
async def lifespan(app):
 if not (DATA/'retail.csv').exists(): generate()
 if not (DATA/'models.joblib').exists(): train()
 df=pd.read_csv(DATA/'retail.csv'); df=enrich(df) if 'product_name' not in df else df; app.state.catalog=df.set_index('sku'); app.state.models=joblib.load(DATA/'models.joblib'); yield
app=FastAPI(title='PriceFlux AI',lifespan=lifespan)
app.mount('/static',StaticFiles(directory=ROOT/'static'),name='static')
class Signals(BaseModel):
 clicks:int|None=Field(None,ge=0); recent_orders:int|None=Field(None,ge=0); inventory:int|None=Field(None,ge=0); competitor:float|None=Field(None,gt=0); season:float|None=Field(None,gt=0); hour:int|None=Field(None,ge=0,le=23); segment:int|None=Field(None,ge=0,le=2)
def row_for(sku):
 if sku not in app.state.catalog.index: raise HTTPException(404,'Unknown SKU')
 with db() as c: saved=c.execute('SELECT payload FROM state WHERE sku=?',(sku,)).fetchone()
 original=app.state.catalog.loc[sku].to_dict()
 state={**original,**(json.loads(saved[0]) if saved else {})}
 for key in ('original_price','product_name','category','brand','image_path','competitor_name'):
  state[key]=original[key]
 return state
@app.get('/')
def home(): return FileResponse(ROOT/'static/index.html')
@app.get('/skus')
def skus(offset:int=0,limit:int=50): return list(app.state.catalog.index[max(0,offset):max(0,offset)+min(500,max(1,limit))])
@app.get('/catalog')
def search_catalog(q:str='',category:str='',offset:int=0,limit:int=50):
 df=app.state.catalog.reset_index()
 if category: df=df[df.category==category]
 if q.strip():
  matches=pd.Series(False,index=df.index)
  for field in ('sku','product_name','category','brand'):
   matches |= df[field].str.contains(q.strip(),case=False,regex=False)
  df=df[matches]
 offset=max(0,offset); limit=min(500,max(1,limit))
 return {'total':len(df),'categories':sorted(app.state.catalog.category.unique().tolist()),'products':df.iloc[offset:offset+limit][['sku','product_name','category','brand','original_price','image_path']].to_dict('records')}
@app.get('/product/{sku}')
def product(sku:str): return row_for(sku)
@app.post('/price/{sku}')
@LAT.time()
def price(sku:str,signals:Signals):
 row=row_for(sku); row.update(signals.model_dump(exclude_none=True)); result=optimize(row,app.state.models); result['old_price']=row['price']; row['price']=result['price']; result['sku']=sku; result['original_price']=row['original_price']; result['competitor_price']=row['competitor']; result['product_name']=row['product_name']
 with db() as c:
  c.execute('INSERT INTO history(sku,ts,result) VALUES(?,?,?)',(sku,time.time(),json.dumps(result))); c.execute('INSERT OR REPLACE INTO state VALUES(?,?)',(sku,json.dumps(row)))
 COUNT.inc(); FLASH.inc(int(result['flash']))
 if os.getenv('REDIS_URL'):
  try:
   import redis
   redis.Redis.from_url(os.environ['REDIS_URL'],socket_timeout=.2).setex('price:'+sku,60,json.dumps(result))
  except Exception: pass
 return result
@app.get('/history')
def history():
 with db() as c: return [dict(id=r['id'],ts=r['ts'],**json.loads(r['result'])) for r in c.execute('SELECT * FROM history ORDER BY id DESC LIMIT 200')]
@app.delete('/history/{id}')
def delete(id:int):
 with db() as c: return {'deleted':c.execute('DELETE FROM history WHERE id=?',(id,)).rowcount}
@app.get('/explain/{sku}')
def explain(sku:str):
 import shap
 row=row_for(sku); frame=pd.DataFrame([row])[FEATURES]; values=shap.TreeExplainer(app.state.models['xgb'])(frame).values[0]; return dict(zip(FEATURES,map(float,values)))
@app.get('/metrics')
def metrics(): return Response(generate_latest(),media_type=CONTENT_TYPE_LATEST)
@app.post('/reload')
def reload(): app.state.models=joblib.load(DATA/'models.joblib'); return {'loaded':True}
