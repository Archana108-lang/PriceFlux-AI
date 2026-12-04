"""Deterministic fictional merchandising metadata; never changes ML inputs."""
from pathlib import Path
import pandas as pd
ROOT=Path(__file__).parent
GROUPS=[
 ("Electronics","Auralyn",["Wireless Headphones","Bluetooth Speaker","Gaming Headset"],"electronics"),
 ("Home & Kitchen","Havenova",["Electric Kettle","Cookware Set","Kitchen Mixer"],"home"),
 ("Fashion","Threadora",["Casual Jacket","Running Shoes","Travel Backpack"],"fashion"),
 ("Sports & Fitness","Fitvora",["Yoga Mat","Resistance Band Set","Training Dumbbells"],"sports"),
 ("Office & Study","Paperlyn",["Desk Organizer","Notebook Set","Study Lamp"],"office"),
 ("Beauty & Care","Glowvera",["Skin Care Kit","Hair Styling Brush","Personal Care Set"],"beauty"),
]
def enrich(df):
    rows=[]
    for sku,base in zip(df.sku,df.base_price):
        i=int(sku[3:])
        category,brand,names,image=GROUPS[i%len(GROUPS)]
        name=names[(i//len(GROUPS))%len(names)]
        variant=["Classic","Slate","Ocean","Sand","Forest"][(i//18)%5]
        rows.append((f"{brand} {name} – {variant} {i:05d}",category,brand,f"static/products/{image}.png",["Northstar Market","BlueCart Outlet","SilverBasket"][i%3]))
    result=df.copy()
    for j,key in enumerate(["product_name","category","brand","image_path","competitor_name"]):
        result[key]=[r[j] for r in rows]
    result["original_price"]=df.price
    return result

if __name__=="__main__":
    path=ROOT/"data/retail.csv"
    df=pd.read_csv(path)
    # Retain original reference even if this utility is run repeatedly.
    enriched=enrich(df)
    if "original_price" in df: enriched["original_price"]=df["original_price"]
    enriched.to_csv(path,index=False,float_format="%.17g")
