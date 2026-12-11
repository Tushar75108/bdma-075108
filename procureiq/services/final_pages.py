import json
from pathlib import Path
import pandas as pd
import plotly.express as px
import streamlit as st
from .analytics import as_decimal
from .strategy import rank,sensitivity,WEIGHTS
from .commercial import BOUNDS
ROOT=Path(__file__).resolve().parents[1]
def num(x):return float(as_decimal(x))
def render_commercial(r,live):
    o=r['summary'][0];tc=sum(x['targetContracts'] for x in r['methods']);tv=sum(num(x['targetValue']) for x in r['methods']);a,b,c=st.columns(3);a.metric('Target contracts',f'{tc:,}');b.metric('Target award value',f'${tv/1e6:,.2f}M');c.metric('Approx. median' if live else 'Exact snapshot median',f'${num(o["median"]):,.0f}')
    labels=dict(zip(BOUNDS[:-1],['$100K–500K','$500K–1M','$1M–5M','$5M–10M','$10M–20M','$20M–50M','$50M–100M']));labels['100M+']='$100M+'
    df=pd.DataFrame([{'Size':labels[x['_id']],'Contracts':x['contracts'],'Value ($M)':num(x['value'])/1e6} for x in r['sizes']]);st.plotly_chart(px.bar(df,x='Size',y='Contracts',hover_data=['Value ($M)'],title='Contract-size distribution',color_discrete_sequence=['#426D92']),use_container_width=True);st.caption('Buckets are lower inclusive, upper exclusive. Target range includes $20M.')
    m=pd.DataFrame([{'Method':x['_id'],'Contracts':x['contracts'],'Value ($M)':num(x['value'])/1e6,'Target contracts':x['targetContracts'],'Target value ($M)':num(x['targetValue'])/1e6} for x in r['methods']]);st.plotly_chart(px.bar(m,x='Target contracts',y='Method',orientation='h',title='Target contracts by procurement method',color_discrete_sequence=['#16836B']),use_container_width=True);st.dataframe(m,hide_index=True);st.download_button('Export commercial table',m.to_csv(index=False),'commercial.csv');st.info('Prioritize qualified Request for Bids notices; historical awards are not open tenders.')
def render_strategy(rows):
    st.caption('Fixed FY2024–FY2026, Works, $1M–$20M universe. Descriptive filters do not affect this page. Recognized ISO code outside India; minimum 30 contracts; ≥95% identity and country value coverage.')
    counts=[len(rows),sum(x['iso'] for x in rows),sum(x['iso'] and x['contracts']>=30 for x in rows),sum(x['eligible'] for x in rows)];st.plotly_chart(px.funnel(x=counts,y=['Borrower groups','Recognized non-India codes','≥30 contracts','Eligible'],title='Eligibility screening'),use_container_width=True)
    cols=st.columns(4);weights=[col.slider(label,0,100,w,5,key='strategy_'+label) for col,label,w in zip(cols,['Demand','Foreign','Indian','Diversification'],WEIGHTS)]
    if not sum(weights):st.warning('At least one weight must be positive.');return
    st.caption('Normalized weights: '+', '.join(f'{100*w/sum(weights):.1f}%' for w in weights));r=rank(rows,weights)
    if not r:st.warning('No eligible markets.');return
    df=pd.DataFrame([{'Country':' / '.join(x['labels']),'Code':x['_id'],'Contracts':x['contracts'],'Demand ($M)':num(x['demand'])/1e6,'Foreign (%)':100*num(x['foreignShare']),'Indian (%)':100*num(x['indiaShare']),'HHI':num(x['hhi']),'Score':x['score']} for x in r]);st.plotly_chart(px.bar(df.head(15).iloc[::-1],x='Score',y='Country',orientation='h',title='Market opportunity score',color_discrete_sequence=['#16836B']),use_container_width=True);st.dataframe(df,hide_index=True);st.download_button('Export ranking',df.to_csv(index=False),'market_ranking.csv')
    st.subheader('Sensitivity · approved baseline weights');s=sensitivity(rows);st.dataframe(pd.DataFrame([{'Scenario':x['scenario'],'Top three':', '.join(x['top'])} for x in s]),hide_index=True)
    st.subheader('Proposed pilot · current ranking');top=r[:3];st.dataframe(pd.DataFrame([{'Market':' / '.join(x['labels']),'Budget USD':10000,'Qualified notice target':5} for x in top]),hide_index=True);st.metric('Historical shortlist demand',f'${sum(num(x["demand"]) for x in top)/1e6:,.2f}M');st.caption('90-day hypothetical pilot; budget and notice targets are assumptions. Score is not a win probability. Ties receive average percentile ranks.')
    st.subheader('Excluded markets');st.dataframe(pd.DataFrame([{'Code':x['_id'],'Labels':' / '.join(x['labels']),'Contracts':x['contracts'],'Reason': 'Non-ISO or India' if not x['iso'] else 'Below 30 contracts' if x['contracts']<30 else 'Coverage or demand threshold'} for x in rows if not x['eligible']]),hide_index=True)
def render_technical(quality):
    st.caption('Fixed Hour 8 benchmark; quality reflects full dataset, independent of descriptive filters.')
    b=json.loads((ROOT/'evidence/benchmark_summary.json').read_text());a,c,d=st.columns(3);a.metric('Documents examined reduction',f'{b["documents_examined_reduction_percent"]:.2f}%');c.metric('Examination ratio','658×');d.metric('Added index storage','284 KiB');st.code('borrower_country_code: 1, fiscal_year: 1, contract_value_usd: -1');st.write('Before: COLLSCAN → SORT. After: IXSCAN → FETCH → LIMIT.');st.plotly_chart(px.bar(x=['Before','After'],y=[13160,20],labels={'x':'Index configuration','y':'Documents examined'},title='Observed query efficiency'),use_container_width=True);st.dataframe(pd.read_csv(ROOT/'evidence/benchmark_runs.csv'),hide_index=True);st.caption('0 ms is timer resolution; five runs per phase, no controlled load test. Result counts, not exact baseline IDs, were verified.')
    st.subheader('Data quality');st.dataframe(pd.DataFrame([{'Check':k,'Value':str(v)} for k,v in quality.items()]),hide_index=True);st.markdown('**Data model:** contract_awards embeds supplier allocations; project_id and supplier_id reference separate collections. Financial values use Decimal128 in Atlas.')
    for n in ['explain_before_extract.json','explain_after_extract.json','benchmark_summary.json']:
        st.download_button('Download '+n,(ROOT/'evidence'/n).read_bytes(),n,key=n)
