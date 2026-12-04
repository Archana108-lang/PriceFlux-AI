from engine import *
models=joblib.load(DATA/'models.joblib'); df=pd.read_csv(DATA/'retail.csv').sample(100,random_state=17); times=[]; baseline=optimized=0
for row in df.to_dict('records'):
 t=time.perf_counter(); result=optimize(row,models); times.append(time.perf_counter()-t); optimized+=result['revenue']; baseline+=row['price']*min(row['inventory'],row['demand'])
print(json.dumps({'samples':len(times),'p95_engine_ms':float(np.percentile(times,95)*1000),'mean_engine_ms':float(np.mean(times)*1000),'predicted_optimized_revenue':optimized,'synthetic_observed_baseline':baseline,'warning':'Different demand estimators; not causal uplift evidence'},indent=2))
