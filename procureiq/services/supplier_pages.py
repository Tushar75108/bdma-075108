import streamlit as st
import pandas as pd
import plotly.express as px
from .analytics import as_decimal
BLUE='#426D92'; TEAL='#16836B'
def number(v):return float(as_decimal(v)) if v is not None else None
def market(x):return x['_id']['market'] or 'Unclassified'
def render_competition(r):
    df=pd.DataFrame([{'Market':market(x),'Code':x['_id']['code'],'Demand ($M)':number(x['total'])/1e6,'Identified suppliers':x['knownSuppliers'],'HHI':number(x['hhi']),'CR5 (%)':number(x['cr5']),'Identity coverage (%)':number(x['coverage'])} for x in r['competition']]); valid=df.dropna(subset=['HHI']); a,b,c=st.columns(3);a.metric('Borrower market groups',len(df));b.metric('Identified market groups',len(valid));c.metric('Award value',f"${df['Demand ($M)'].sum():,.2f}M")
    st.caption('HHI and CR5 use identified supplier award value as denominator. Supplier IDs are not consolidated corporate groups. Regional borrower labels are retained.')
    if not valid.empty:
        top=valid.nlargest(15,'Demand ($M)');a,b=st.columns(2)
        with a:st.plotly_chart(px.bar(top.sort_values('HHI'),x='HHI',y='Market',orientation='h',title='HHI · largest 15 markets',color_discrete_sequence=[BLUE]),use_container_width=True)
        with b:st.plotly_chart(px.bar(top.sort_values('CR5 (%)'),x='CR5 (%)',y='Market',orientation='h',title='Top-five award share',color_discrete_sequence=[TEAL]),use_container_width=True)
        st.plotly_chart(px.scatter(valid,x='HHI',y='Demand ($M)',hover_name='Market',hover_data=['CR5 (%)','Identified suppliers','Identity coverage (%)'],title='Demand versus supplier concentration',color_discrete_sequence=[BLUE]),use_container_width=True)
    st.dataframe(df,hide_index=True,use_container_width=True);st.download_button('Download concentration data',df.to_csv(index=False),'supplier_concentration.csv','text/csv');st.info('Low concentration indicates diversified historical awards, not low entry barriers or a prediction of winning.')
def render_india(r):
    rows=r['markets']; total=sum(as_decimal(x['total']) for x in rows); india=sum(as_decimal(x['india']) for x in rows); allocations=sum(x['allocations'] for x in rows); a,b,c=st.columns(3);a.metric('Indian allocated value',f'${float(india)/1e6:,.2f}M');b.metric('Award-value share',f'{100*india/total:.2f}%' if total else 'N/A');c.metric('Indian allocations',allocations)
    df=pd.DataFrame([{'Market':market(x),'Code':x['_id']['code'],'Total ($M)':number(x['total'])/1e6,'Indian value ($M)':number(x['india'])/1e6,'Indian share (%)':100*number(x['india'])/number(x['total']) if number(x['total']) else None,'Allocations':x['allocations']} for x in rows]); pos=df[df['Indian value ($M)']>0]
    if not pos.empty:st.plotly_chart(px.bar(pos.head(15).iloc[::-1],y='Market',x='Indian value ($M)',orientation='h',hover_data=['Indian share (%)','Allocations'],title='Markets with observed Indian awards',color_discrete_sequence=[BLUE]),use_container_width=True)
    else:st.info('No positive Indian supplier award value in the selected filters.')
    annual=pd.DataFrame([{'Year':str(x['_id']),'Indian value ($M)':number(x['india'])/1e6,'Share (%)':100*number(x['india'])/number(x['total']) if number(x['total']) else None} for x in r['annual']]);a,b=st.columns(2)
    with a:st.plotly_chart(px.bar(annual,x='Year',y='Indian value ($M)',title='Annual Indian award value',color_discrete_sequence=[BLUE]),use_container_width=True)
    with b:st.plotly_chart(px.line(annual,x='Year',y='Share (%)',markers=True,title='Annual Indian award share',color_discrete_sequence=[TEAL]),use_container_width=True)
    if r['split']:
        split=pd.DataFrame([{'Borrower segment':x['_id'],'Value ($M)':number(x['value'])/1e6,'Allocations':x['allocations'],'Contracts':x['contracts']} for x in r['split']]);st.plotly_chart(px.pie(split,names='Borrower segment',values='Value ($M)',hole=.55,title='Domestic versus non-India borrower labels',color_discrete_sequence=[BLUE,TEAL]),use_container_width=True);st.dataframe(split,hide_index=True,use_container_width=True)
    q=r['quality'][0];st.caption(f"Missing supplier country: {q['unknownRows']} allocations; ${number(q['unknown'])/1e6:,.2f}M. Unknown registration is not automatically foreign. Non-India labels include regional entities.")
    st.dataframe(df,hide_index=True,use_container_width=True);st.download_button('Download Indian supplier table',df.to_csv(index=False),'indian_supplier_intelligence.csv','text/csv');st.info('Recorded Indian supplier registration is not nationality, realized revenue or bid success rate.')
