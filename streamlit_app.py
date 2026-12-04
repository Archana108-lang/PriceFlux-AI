import os
from pathlib import Path
import requests
import pandas as pd
import streamlit as st

st.set_page_config(page_title='PriceFlux AI', page_icon='📈', layout='wide')
API = os.getenv('API_URL', 'http://127.0.0.1:8000').rstrip('/')
st.markdown('''<style>
.stApp {background: #0b1220; color: #e2e8f0;}
[data-testid="stSidebar"] {background: #111c30;}
[data-testid="stSidebar"] * {color: #e2e8f0;}
[data-testid="stMetric"] {background:#142238;border:1px solid #29405d;border-radius:16px;padding:18px;}
[data-testid="stMetricLabel"] p {color:#a9c1dc;}
[data-testid="stMetricValue"] {color:#f1f5f9;}
[data-testid="stHeading"] h2, [data-testid="stHeading"] h3 {color:#e2e8f0;}
.hero {background:linear-gradient(115deg,#173b59,#173b36);border:1px solid #365e72;border-radius:20px;padding:28px;margin-bottom:24px;color:#f8fafc;}
.hero h1 {font-size:2.5rem;margin:8px 0;color:#fff;}
.hero p {color:#c6dce9;margin:0;}
.kicker {font-size:.75rem;letter-spacing:.18em;color:#6ee7b7;font-weight:700;}
.stButton button, .stFormSubmitButton button {border-radius:10px;font-weight:600;}
.stButton button[kind="primary"], .stFormSubmitButton button[kind="primary"] {background:#087f70;color:white;border:0;}
.block-container {padding-top:2rem;max-width:1350px;}
</style>''', unsafe_allow_html=True)

def call(method, path, **kwargs):
    try:
        r = requests.request(method, API + path, timeout=60, **kwargs)
        r.raise_for_status()
        return r.json()
    except requests.exceptions.ConnectionError:
        st.error('Backend offline. Start FastAPI in Terminal 1 on port 8000.')
    except (requests.exceptions.RequestException, ValueError) as exc:
        st.error(f'API request failed: {exc}')
    return None

def money(x):
    return f'₹{float(x):,.2f}'

st.markdown('''<div class="hero"><div class="kicker">RETAIL INTELLIGENCE / AI PRICING</div><h1>PriceFlux AI</h1><p>Predict demand. Adapt prices. Maximize revenue.</p></div>''', unsafe_allow_html=True)
with st.sidebar:
    st.header('PriceFlux / Workspace')
    page = st.radio('Navigation', ['Price optimizer','Pricing history','About the system'])
    st.divider()
    st.caption('Local AI engine • XGBoost + Random Forest')
    st.caption('Synthetic retail catalog · 50,000 SKUs')
    st.caption('Currency display: INR (assumed for demo)')

if page == 'Price optimizer':
    st.subheader('Market signals')
    st.caption("Search the full synthetic catalog by SKU, name, brand or category.")
    query = st.text_input("Search products", placeholder="Try Headphones, Threadora or SKU49999")
    categories = ["All categories", "Electronics", "Home & Kitchen", "Fashion", "Sports & Fitness", "Office & Study", "Beauty & Care"]
    category = st.selectbox("Category", categories)
    page_number = st.number_input("Results page (100 items per page)", min_value=1, max_value=500, value=1, key=f"page_{query}_{category}")
    catalog = call("GET", "/catalog", params={"q":query, "category":"" if category=="All categories" else category,"offset":(page_number-1)*100,"limit":100})
    if catalog is None:
        st.stop()
    st.caption(f"{catalog['total']:,} matching products")
    if not catalog["products"]:
        st.info("No products on this page. Try another search or page.")
        st.stop()
    labels = {p["sku"]:f"{p['product_name']} | {p['sku']}" for p in catalog["products"]}
    sku = st.selectbox("Select product", list(labels), format_func=labels.get, key=f"product_{query}_{category}_{page_number}")
    product = call('GET', f'/product/{sku}')
    if product is None:
        st.stop()
    image, details = st.columns([1,3])
    with image:
        st.image(str(Path(__file__).parent / product['image_path']), use_container_width=True)
    with details:
        st.subheader(product['product_name'])
        st.caption(f"{sku} · {product['category']} · Fictional brand: {product['brand']}")
        st.caption("Synthetic catalog")
        stock=int(product['inventory'])
        if stock==0: st.error("Out of stock")
        elif stock<=20: st.warning(f"Low inventory · {stock} units")
        else: st.success(f"In stock · {stock} units")
        st.caption("Stock indicators use demo thresholds; stock snapshots are manually supplied or simulated.")
    st.caption(f"Simulated competitor: {product['competitor_name']} (fictional marketplace, not a live quote)")
    a,b,c,d = st.columns(4)
    d.metric('Original catalog price', money(product['original_price']))
    a.metric('Current price', money(product['price']))
    b.metric('Simulated competitor', money(product['competitor']))
    c.metric('Current inventory', int(product['inventory']))
    with st.form('signals_'+sku):
        a,b,c = st.columns(3)
        clicks = a.number_input('Customer clicks', min_value=0, value=int(product['clicks']))
        inventory = b.number_input('Available inventory', min_value=0, value=int(product['inventory']))
        orders = c.number_input('Recent orders', min_value=0, value=int(product['recent_orders']))
        a,b,c = st.columns(3)
        competitor = a.number_input('Competitor price (₹)', min_value=0.01, value=float(product['competitor']))
        season = b.number_input('Seasonal demand factor', min_value=0.01, value=float(product['season']))
        hour = c.slider('Hour of day', 0, 23, int(product['hour']))
        submitted = st.form_submit_button('Optimize and save price', type='primary', use_container_width=True)
    if submitted:
        with st.spinner('Evaluating candidate prices...'):
            result = call('POST', f'/price/{sku}', json=dict(clicks=clicks,inventory=inventory,recent_orders=orders,competitor=competitor,season=season,hour=hour))
        if result is not None:
            st.session_state['result'] = result
            st.session_state.pop('explanation', None)
            st.rerun()
    result = st.session_state.get('result')
    if result and result.get('sku') == sku:
        st.subheader('Optimization results')
        old,new = result['old_price'],result['price']
        a,b,c,d = st.columns(4)
        a.metric('Optimized price', money(new), f'{(new-old)/old*100:+.2f}%' if old else None)
        b.metric('Predicted demand', f"{result['demand']:.2f} units")
        c.metric('Estimated revenue', money(result['revenue']))
        d.metric('Price elasticity', f"{result['elasticity']:.3f}")
        if result['flash']:
            st.warning('Flash sale detected: price increase is restricted by the engine.')
        else:
            st.success('Normal demand conditions. Pricing decision saved.')
        a,b = st.columns(2)
        with a:
            st.markdown('**Price comparison (₹)**')
            st.bar_chart(pd.DataFrame({'Price':[product['original_price'],old,new,result.get('competitor_price',product['competitor'])]},index=['Original','Previous','Optimized','Competitor']))
        with b:
            st.markdown('**Inventory and predicted demand**')
            st.bar_chart(pd.DataFrame({'Units':[result['inventory'],result['demand']]},index=['Stock','Demand']))
        if 'baseline_revenue' in result:
            st.subheader("Why this price?")
            base_rev=result['baseline_revenue']
            a,b,c=st.columns(3)
            a.metric("Forecast at previous price", f"{result['baseline_demand']:.2f} units")
            b.metric("Previous-price projected revenue",money(base_rev))
            c.metric("Expected sales (stock-capped)",f"{result['expected_sales']:.2f} units")
            st.write(f"The optimizer examined {result['candidate_count']} candidate prices between {money(result['price_min'])} and {money(result['price_max'])}.")
            direction="increased" if new>old else "decreased" if new<old else "held"
            st.write(f"The selling price was {direction}. Predicted revenue changed by {money(result['revenue']-base_rev)} under the same market inputs. The decision score balances revenue against unmet demand and excess inventory.")
            if result['inventory']==0: st.warning("No stock: the optimizer cannot generate sales.")
            elif result['demand']>result['inventory']: st.warning("Forecast demand exceeds available stock; consider restocking.")
            else: st.info("Forecast demand fits available inventory.")
            st.caption("Model estimates, not realized revenue or a causal business result.")
        st.caption('Predicted revenue is not actual sales revenue. The price update is already saved to SQLite.')
    st.subheader('Explainable AI')
    if st.button('Explain current demand prediction', key=f'explain_{sku}'):
        with st.spinner('Computing SHAP values...'):
            values = call('GET', f'/explain/{sku}')
        if values is not None:
            st.session_state['explanation'] = (sku,values)
    exp = st.session_state.get('explanation')
    if exp and exp[0] == sku:
        df = pd.DataFrame(list(exp[1].items()), columns=['Feature','Contribution']).set_index('Feature')
        df=df.reindex(df.Contribution.abs().sort_values(ascending=False).index)
        st.bar_chart(df)
        for feature, value in df.Contribution.head(3).items():
            st.write(f"{feature.replace('_',' ').title()}: {value:+.2f} predicted demand units ({'raises' if value>0 else 'lowers' if value<0 else 'does not change'} prediction relative to SHAP baseline).")
        st.caption('SHAP values explain the XGBoost demand prediction at the saved product state, not the full pricing optimizer.')
elif page == 'Pricing history':
    st.subheader('Pricing activity')
    records = call('GET','/history')
    if records:
        df = pd.DataFrame(records)
        df['ts'] = pd.to_datetime(df['ts'],unit='s',utc=True)
        st.metric('Recent records',len(df))
        st.dataframe(df,use_container_width=True,hide_index=True)
        st.download_button('Export history CSV',df.to_csv(index=False),'pricing_history.csv','text/csv')
        st.divider()
        record = st.selectbox('History record to delete',df['id'].tolist())
        confirm = st.checkbox('Confirm deletion of this history record')
        if st.button('Delete record',disabled=not confirm):
            if call('DELETE',f'/history/{record}') is not None:
                st.rerun()
        st.caption('Deleting history does not revert the saved product price.')
    elif records == []:
        st.info('No pricing history yet. Optimize a product to create a record.')
else:
    st.subheader('How PriceFlux works')
    st.markdown('''**1. Market signals:** clicks, recent orders, stock, competitor price and season.\n\n**2. Demand prediction:** XGBoost and Random Forest estimate demand at candidate prices.\n\n**3. Optimization:** the engine balances expected revenue, inventory and pricing limits.\n\n**4. Explainability:** SHAP shows contributions to XGBoost demand predictions.\n\n**5. History:** pricing decisions are stored in SQLite.\n\nThis is a synthetic-data prototype, not a live retail integration. Revenue uplift and stockout reduction targets have not been validated.''')
