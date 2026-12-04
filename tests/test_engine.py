from engine import *
def test_catalog():
 df=pd.read_csv(DATA/'retail.csv'); assert len(df)==50000 and df.sku.nunique()==50000

def test_price():
 row=pd.read_csv(DATA/'retail.csv',nrows=1).iloc[0].to_dict(); models=joblib.load(DATA/'models.joblib'); result=optimize(row,models); assert result['price']>0 and result['revenue']>=0; row['inventory']=0; assert optimize(row,models)['revenue']==0
