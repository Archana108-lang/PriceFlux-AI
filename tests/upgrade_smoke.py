import sys,types,tempfile,sqlite3
from pathlib import Path
sys.path.insert(0,str(Path.cwd()))
x=types.ModuleType('xgboost'); x.XGBRegressor=object;sys.modules['xgboost']=x
p=types.ModuleType('prometheus_client')
class Metric:
 def __init__(self,*a,**kw): pass
 def time(self): return lambda f:f
 def inc(self,*a): pass
p.Counter=p.Histogram=Metric;p.generate_latest=lambda:b'';p.CONTENT_TYPE_LATEST='text/plain';sys.modules['prometheus_client']=p
import unittest
suite=unittest.defaultTestLoader.discover('tests',pattern='test_catalog.py')
assert unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful()
import api
from fastapi.testclient import TestClient
import pandas as pd
class Model:
 def predict(self,frame): return 40-frame.price.to_numpy()/1000
with tempfile.TemporaryDirectory() as temp:
 api.DATA=Path(temp)
 def db():
  c=sqlite3.connect(Path(temp)/'test.db');c.row_factory=sqlite3.Row
  c.execute('CREATE TABLE IF NOT EXISTS history(id INTEGER PRIMARY KEY, sku TEXT, ts REAL, result TEXT)')
  c.execute('CREATE TABLE IF NOT EXISTS state(sku TEXT PRIMARY KEY, payload TEXT)')
  return c
 api.db=db
 api.app.state.catalog=pd.read_csv('data/retail.csv').set_index('sku')
 api.app.state.models={'xgb':Model(),'rf':Model()}
 client=TestClient(api.app)
 assert client.get('/catalog').json()['total']==50000
 assert client.get('/catalog?q=SKU49999').json()['products'][0]['sku']=='SKU49999'
 assert client.get('/catalog?q=headphones').json()['total']>0
 assert client.get('/catalog?category=Fashion').json()['total']>0
 assert len(client.get('/skus').json())==50
 row=client.get('/product/SKU00000').json()
 assert row['product_name'].startswith('Auralyn')
 old={k:v for k,v in row.items() if k not in ['product_name','category','brand','image_path','competitor_name','original_price']}
 import json
 with db() as c: c.execute('INSERT INTO state VALUES (?,?)',('SKU00000',json.dumps(old)))
 assert client.get('/product/SKU00000').json()['original_price']==row['original_price']
 r=client.post('/price/SKU00000',json={'inventory':20,'clicks':950,'recent_orders':38})
 assert r.status_code==200,r.text
 result=r.json(); assert result['flash'] and result['expected_sales']<=20
 assert client.get('/product/SKU00000').json()['price']==result['price']
 hist=client.get('/history').json();assert len(hist)==1
 assert client.delete('/history/'+str(hist[0]['id'])).json()['deleted']==1
 assert client.get('/history').json()==[]
 assert client.get('/product/SKU00000').json()['price']==result['price']
 print('PASS: API catalog search, category filter, last SKU, old state migration, price save, history and deletion using temporary DB and deterministic model doubles.')
