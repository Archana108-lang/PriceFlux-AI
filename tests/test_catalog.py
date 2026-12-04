"""Catalog and optimizer regression checks; no changes to live databases."""
import unittest
from pathlib import Path
import pandas as pd
from catalog import enrich
from engine import optimize

class ConstantModel:
    def predict(self, frame):
        return 40 - frame.price.to_numpy()/1000

class UpgradeTests(unittest.TestCase):
    def test_catalog(self):
        root=Path(__file__).resolve().parents[1]
        df=pd.read_csv(root/'data/retail.csv')
        self.assertEqual(len(df),50000)
        self.assertEqual(df.sku.nunique(),50000)
        self.assertEqual(df.product_name.nunique(),50000)
        self.assertTrue(all((root/p).is_file() for p in df.image_path.unique()))
        self.assertTrue((df.original_price==df.price).all())
        self.assertEqual(enrich(df).product_name.tolist(),df.product_name.tolist())
    def test_diagnostics(self):
        row=pd.read_csv(Path(__file__).resolve().parents[1]/'data/retail.csv',nrows=1).iloc[0].to_dict()
        row.update(clicks=950,recent_orders=38,inventory=20)
        result=optimize(row,{'xgb':ConstantModel(),'rf':ConstantModel()})
        self.assertTrue(result['flash'])
        self.assertLessEqual(result['price'],row['price']*1.03+.01)
        self.assertLessEqual(result['expected_sales'],20)
        self.assertAlmostEqual(result['baseline_revenue'],row['price']*20,places=2)
        self.assertEqual(result['candidate_count'],21)
        row['inventory']=0
        self.assertEqual(optimize(row,{'xgb':ConstantModel(),'rf':ConstantModel()})['revenue'],0)

if __name__=='__main__': unittest.main()
