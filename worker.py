import os,json,time,requests
from kafka import KafkaConsumer
while True:
 try:
  consumer=KafkaConsumer('market-signals',bootstrap_servers=os.getenv('KAFKA_BOOTSTRAP','localhost:9092'),group_id='pricing',auto_offset_reset='earliest',enable_auto_commit=False,value_deserializer=lambda x:json.loads(x)); break
 except Exception: time.sleep(3)
for msg in consumer:
 try:
  event=msg.value; sku=event.pop('sku'); r=requests.post(os.getenv('API_URL','http://localhost:8000')+'/price/'+sku,json=event,timeout=30); r.raise_for_status(); consumer.commit()
 except Exception as e: print(e,flush=True); raise
