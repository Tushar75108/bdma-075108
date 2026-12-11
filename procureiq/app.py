import os
import hashlib
import streamlit as st
import pandas as pd
import plotly.express as px
from services.analytics import (build_match,load_snapshot,offline,validate,annual_growth,as_decimal,FILTERS)
from services.database import connect,run_live,live_options,get_collection
from services.supplier_intelligence import supplier_pipeline,offline_suppliers,validate_suppliers
from services.supplier_pages import render_competition,render_india
from services.commercial import commercial_pipeline,offline_commercial,validate_commercial
from services.strategy import strategy_pipeline,offline_strategy,metrics
from services.quality import quality_pipeline,offline_quality
from services.final_pages import render_commercial,render_strategy,render_technical

st.set_page_config(page_title='ProcureIQ | Market Intelligence',page_icon='◈',layout='wide')
st.markdown('''<style>[data-testid="stSidebar"] {background:#142638;} [data-testid="stSidebar"] label,[data-testid="stSidebar"] p,[data-testid="stSidebar"] h1,[data-testid="stSidebar"] h2,[data-testid="stSidebar"] h3 {color:#e5edf5;} [data-testid="stMetric"] {background:white;border:1px solid #dce4ec;border-radius:12px;padding:16px;} .eyebrow {letter-spacing:.15em;color:#426d92;font-size:.76rem;font-weight:700;} .stApp {background:#f5f7fa;} </style>''',unsafe_allow_html=True)
@st.cache_resource
def client(uri):return connect(uri)
@st.cache_data
def snapshot():return load_snapshot()
@st.cache_data(ttl=300)
def options_live(_client,source_key):return live_options(_client)
@st.cache_data(ttl=300)
def query_live(_client,q,source_key):return run_live(_client,q)
@st.cache_data(ttl=300)
def query_offline(q):return validate(offline(snapshot(),q))

@st.cache_data(ttl=300)
def supplier_live(_client,q,source_key):return next(get_collection(_client).aggregate(supplier_pipeline(q),maxTimeMS=30000))
@st.cache_data(ttl=300)
def supplier_offline(q):return offline_suppliers(snapshot(),q)

def money(v):
    v=float(as_decimal(v));return f'${v/1e9:,.2f}B' if v>=1e9 else f'${v/1e6:,.2f}M' if v>=1e6 else f'${v:,.0f}'
def frame(rows):return pd.DataFrame([{'Market':x['_id'] if x['_id'] is not None else 'Unclassified','Award value ($M)':float(as_decimal(x['value'])/1000000),'Contracts':x['contracts']} for x in rows])
def chart(rows,title,n=12):
    df=frame(rows[:n]);fig=px.bar(df,y='Market',x='Award value ($M)',orientation='h',hover_data=['Contracts'],color_discrete_sequence=['#426D92'],title=title)
    fig.update_yaxes(autorange='reversed',title=None);fig.update_layout(template='plotly_white',height=max(340,min(650,40*len(df)+120)),margin=dict(l=10,r=20,t=65,b=20));st.plotly_chart(fig,use_container_width=True)

def trends(r):
    df=pd.DataFrame(annual_growth(r['annual'])); a,b=st.columns(2)
    with a:st.plotly_chart(px.bar(df,x='Year',y='Award value ($M)',title='Historical annual award value',color_discrete_sequence=['#426D92']).update_xaxes(dtick=1),use_container_width=True)
    with b:st.plotly_chart(px.line(df,x='Year',y='Contracts',markers=True,title='Distinct contract volume',color_discrete_sequence=['#16836B']).update_xaxes(dtick=1),use_container_width=True)
    st.dataframe(df,hide_index=True,use_container_width=True);st.caption('YoY is shown only when consecutive selected years both have data; no missing years are treated as zero.')

st.sidebar.title('ProcureIQ');st.sidebar.caption('GLOBAL PROCUREMENT INTELLIGENCE')
page=st.sidebar.radio('Workspace',['Executive Overview','PS01 · Market Intelligence','PS02 · Competitive Intelligence','PS03 · Indian Supplier Intelligence','PS04 · Commercial Intelligence','PS05 · Strategic Opportunity Ranking','Technical Evidence & Data Quality'])
uri=os.environ.get('MONGODB_URI','')
if not uri:
    try:uri=st.secrets.get('MONGODB_URI','')
    except Exception:pass
mode=st.sidebar.radio('Data source',['Live Atlas','Offline snapshot'],index=0 if uri else 1)
if mode=='Live Atlas':
    if not uri:st.error('Live mode needs MONGODB_URI in Streamlit Secrets or the environment. Select Offline snapshot to continue.');st.stop()
    try:dbclient=client(uri);source_key=hashlib.sha256(uri.encode()).hexdigest();opts=options_live(dbclient,source_key)
    except Exception:st.error('Atlas connection failed. Check credentials and network access, or select Offline snapshot.');st.stop()
else:
    rows=snapshot();opts={k:sorted({d[f] for d in rows if isinstance(d.get(f),str)}) for k,f in FILTERS.items()}
years=st.sidebar.multiselect('Fiscal year',[2024,2025,2026],default=[2024,2025,2026]);selected={}
for k,label in [('market','Borrower market'),('region','Region'),('method','Procurement method')]:
    selected[k]=st.sidebar.selectbox(label,[None]+opts[k],format_func=lambda x:'All' if x is None else x)
target=st.sidebar.checkbox('Target segment · $1M–$20M')
if st.sidebar.button('Refresh analytical cache'):st.cache_data.clear();st.rerun()
@st.cache_data(ttl=300)
def final_live(_client,kind,q,source_key):
    c=get_collection(_client)
    if kind=='strategy':return metrics(list(c.aggregate(strategy_pipeline(),maxTimeMS=30000)))
    if kind=='quality':return next(c.aggregate(quality_pipeline(),maxTimeMS=30000))
    return next(c.aggregate(commercial_pipeline(q),maxTimeMS=30000))
@st.cache_data(ttl=300)
def final_offline(kind,q=None):
    if kind=='strategy':return metrics(offline_strategy(snapshot()))
    if kind=='quality':return offline_quality(snapshot())
    return offline_commercial(snapshot(),q)
if page.startswith('PS05') or page.startswith('Technical'):
    st.title(page);st.caption(mode+' · fixed full-scope analysis; sidebar descriptive filters ignored')
    kind='strategy' if page.startswith('PS05') else 'quality'
    try:result=final_live(dbclient,kind,None,source_key) if mode=='Live Atlas' else final_offline(kind)
    except Exception:st.error('Fixed-scope analytical query failed.');st.stop()
    if kind=='strategy':render_strategy(result)
    else:render_technical({k:v for k,v in result.items() if k!='_id'})
    st.stop()
if not years:st.warning('Select at least one fiscal year.');st.stop()
q=build_match(years,**selected,target=target)
try:r=query_live(dbclient,q,source_key) if mode=='Live Atlas' else query_offline(q)
except Exception:st.error('Analytical query or reconciliation failed. No unverified results displayed.');st.stop()
st.markdown('<div class="eyebrow">PROCUREIQ / PROCUREMENT INTELLIGENCE</div>',unsafe_allow_html=True);st.title(page)
st.caption(('LIVE ATLAS · server-side aggregation' if mode=='Live Atlas' else 'OFFLINE SNAPSHOT · local calculations on exported Lite records')+' | Works · FY2024–FY2026 source scope | Historical award values, USD')
if not r['overview']:st.info('No matching contracts. Change filters to continue.');st.stop()
o=r['overview'][0];s=r['suppliers'][0];value=as_decimal(o['value']);india=as_decimal(s['india']);share=100*india/value if value else 0
if page=='Executive Overview':
    a,b,c,d=st.columns(4);a.metric('Award value',money(value));b.metric('Distinct contracts',f"{o['contracts']:,}");c.metric('Indian allocated value',money(india),f'{share:.2f}% of filtered awards',delta_color='off');d.metric('Target-size demand',money(o['targetValue']),f"{o['targetContracts']:,} contracts",delta_color='off')
    trends(r);chart(r['regions'],'Regional award distribution',8)
    st.subheader('Strategic shortlist · fixed baseline PS05');st.caption('Fixed FY24–FY26, $1M–$20M, 30-country scoring universe. Not affected by descriptive filters.')
    st.dataframe(pd.DataFrame({'Country':['Ethiopia','Tanzania','Mozambique'],'Opportunity score':[84.31,83.28,70.17],'Historical target contracts':[142,253,102]}),hide_index=True,use_container_width=True)
    st.info('Proposed $30,000 market-screening pilot, not a forecast of revenue or tender success.')
elif page.startswith('PS01'):
    a,b,c,d=st.columns(4);a.metric('Award value',money(value));b.metric('Contracts',f"{o['contracts']:,}");c.metric('Average contract',money(value/o['contracts']));d.metric('Referenced projects',f"{o['projects']:,}")
    trends(r);chart(r['markets'],'Leading borrower market labels');chart(r['regions'],'Regional demand',8);chart(r['practices'],'Global practice classifications')
    st.caption('Regional borrower labels are not countries. Combined practice labels are preserved; missing practice is Unclassified.')
    st.subheader('Market detail');df=frame(r['markets']);st.dataframe(df,hide_index=True,use_container_width=True);st.download_button('Download filtered market table',df.to_csv(index=False).encode(),'procureiq_market_intelligence.csv','text/csv')
elif page.startswith('PS04'):
    try:cr=validate_commercial(final_live(dbclient,'commercial',q,source_key) if mode=='Live Atlas' else final_offline('commercial',q),o)
    except Exception:st.error('Commercial analytics or reconciliation failed.');st.stop()
    render_commercial(cr,mode=='Live Atlas')
else:
    try:
        sr=validate_suppliers(supplier_live(dbclient,q,source_key) if mode=='Live Atlas' else supplier_offline(q),value,india)
    except Exception:
        st.error('Supplier analytics or reconciliation failed.');st.stop()
    if page.startswith('PS02'):render_competition(sr)
    else:render_india(sr)
st.divider();st.caption('Source: World Bank contract award data, ProcureIQ Lite export (10 Dec 2026). Award values are not realized revenue.')
