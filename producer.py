import os,json,random,time
from kafka import KafkaProducer
p=KafkaProducer(bootstrap_servers=os.getenv('KAFKA_BOOTSTRAP','localhost:9092'),value_serializer=lambda v:json.dumps(v).encode())
while True:
 p.send('market-signals',{'sku':f'SKU{random.randrange(50000):05d}','clicks':random.randint(10,1000),'recent_orders':random.randint(0,40),'inventory':random.randint(0,300)}).get(timeout=10); time.sleep(2)
