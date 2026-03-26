"""
WHU – Bulgaria ESI Monitor Dashboard
=====================================
pip install dash pandas plotly openpyxl
python dashboard_BG.py
-> http://127.0.0.1:8050
"""

import dash
from dash import dcc, html, Input, Output, dash_table
import plotly.graph_objects as go
import pandas as pd
import numpy as np

print("Loading data...")
df = pd.read_excel("BG_with_variables.xlsx")
df.columns = df.columns.str.replace('\n', ' ')

YEARS = [2020, 2021, 2022, 2023, 2024]
CATS = ['Scaler', 'HighGrowthFirm', 'ConsistentHighGrowthFirm',
        'VeryHighGrowthFirm', 'Gazelle', 'Mature', 'Scaleup', 'Superstar']
LBL = {'Scaler': 'Scalers', 'HighGrowthFirm': 'High-Growth Firms',
       'ConsistentHighGrowthFirm': 'Consistent HGFs',
       'VeryHighGrowthFirm': 'Very High-Growth Firms',
       'Gazelle': 'Gazelles', 'Mature': 'Mature HGFs',
       'Scaleup': 'Scaleups', 'Superstar': 'Superstars'}

for y in YEARS:
    for c in CATS:
        col = f'{c} {y}'
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce')
    df[f'Growth {y}'] = pd.to_numeric(df[f'Growth {y}'], errors='coerce')
    df[f'aagr {y}'] = pd.to_numeric(df[f'aagr {y}'], errors='coerce')

regions = sorted(df['Region in country clean'].dropna().unique().tolist())
nace_list = sorted(df['NACE Rev. 2 main section'].dropna().unique().tolist())
print(f"Loaded: {len(df):,} companies")

WHU = '#054696'; SKY = '#00A5DC'; LG = '#E6EBF0'; MG = '#8B9DAF'
BGC = '#F5F7FA'; W = '#FFFFFF'
PAL = ['#054696','#00A5DC','#2980B9','#1ABC9C','#E67E22','#E74C3C','#9B59B6','#27AE60']
F = 'Arial, Helvetica, sans-serif'

def base_layout(h=420, title=''):
    return dict(plot_bgcolor=W, paper_bgcolor=W, height=h,
                font=dict(family=F, color='#2C3E50', size=12),
                margin=dict(l=60, r=30, t=50, b=50),
                title=dict(text=title, font=dict(color=WHU, size=15)))

def box(ch):
    return html.Div(ch, style={'backgroundColor': W, 'borderRadius': '10px',
        'boxShadow': '0 2px 12px rgba(5,70,150,0.06)', 'padding': '28px'})

def kpi_card(label, val, color=SKY):
    return html.Div([
        html.Div(val, style={'fontSize': '28px', 'fontWeight': '800', 'color': WHU}),
        html.Div(label, style={'fontSize': '10px', 'fontWeight': '700', 'color': MG,
            'textTransform': 'uppercase', 'letterSpacing': '0.8px', 'marginTop': '6px'})
    ], style={'backgroundColor': W, 'borderRadius': '10px', 'padding': '20px',
        'textAlign': 'center', 'boxShadow': '0 2px 12px rgba(5,70,150,0.06)',
        'borderTop': f'4px solid {color}', 'flex': '1', 'minWidth': '120px'})

def stitle(t):
    return html.H3(t, style={'color': WHU, 'fontSize': '16px', 'fontWeight': '700', 'margin': '0 0 16px 0'})

TS = dict(style_header={'backgroundColor': WHU, 'color': W, 'fontWeight': '700',
    'fontSize': '12px', 'fontFamily': F, 'padding': '12px 16px', 'border': 'none'},
    style_cell={'fontFamily': F, 'fontSize': '13px', 'padding': '10px 16px',
        'border': 'none', 'borderBottom': f'1px solid {LG}'},
    style_data_conditional=[{'if': {'row_index': 'odd'}, 'backgroundColor': '#F8FAFC'}])

# =============================================================================
app = dash.Dash(__name__, title="WHU – Bulgaria ESI Monitor")
server = app.server
PAGES = [('Overview','overview'),('By Region','region'),('By Industry','industry'),('Growth','growth'),('Companies','companies')]

app.layout = html.Div(style={'backgroundColor': BGC, 'fontFamily': F, 'minHeight': '100vh'}, children=[
    dcc.Store(id='active-page', data='overview'),
    html.Div([
        html.Div([
            html.Div([
                html.H1("Bulgaria ESI Monitor", style={'color': W, 'margin': '0', 'fontSize': '28px', 'fontWeight': '800'}),
                html.P("Data Driven Entrepreneurship | WHU Otto Beisheim School of Management",
                    style={'color': SKY, 'margin': '4px 0 0 0', 'fontSize': '12px'})
            ]),
            html.Div("WHU", style={'color': W, 'fontSize': '20px', 'fontWeight': '800', 'letterSpacing': '3px',
                'border': f'2px solid {SKY}', 'padding': '6px 16px', 'borderRadius': '4px'})
        ], style={'display': 'flex', 'justifyContent': 'space-between', 'alignItems': 'center', 'marginBottom': '16px'}),
        html.Div([html.Button(l, id=f'btn-{v}', n_clicks=0, style={
            'background': 'none', 'border': 'none', 'color': 'rgba(255,255,255,0.5)',
            'padding': '12px 24px', 'fontWeight': '700', 'fontSize': '13px', 'fontFamily': F,
            'textTransform': 'uppercase', 'letterSpacing': '0.5px', 'cursor': 'pointer',
            'borderBottom': '3px solid transparent'}) for l, v in PAGES
        ], style={'display': 'flex', 'gap': '2px'})
    ], style={'background': f'linear-gradient(135deg, {WHU}, #0A3470)', 'padding': '24px 40px 0 40px'}),
    html.Div([
        html.Div([html.Label("Year", style={'fontWeight': '700', 'color': WHU, 'fontSize': '11px', 'textTransform': 'uppercase', 'marginBottom': '4px', 'display': 'block'}),
            dcc.Dropdown(id='f-yr', options=[{'label': str(y), 'value': y} for y in YEARS], value=2024, clearable=False, style={'width': '110px', 'fontFamily': F})]),
        html.Div([html.Label("Region", style={'fontWeight': '700', 'color': WHU, 'fontSize': '11px', 'textTransform': 'uppercase', 'marginBottom': '4px', 'display': 'block'}),
            dcc.Dropdown(id='f-reg', options=[{'label': 'All Regions', 'value': 'ALL'}]+[{'label': r, 'value': r} for r in regions], value='ALL', clearable=False, style={'width': '200px', 'fontFamily': F})]),
        html.Div([html.Label("Industry", style={'fontWeight': '700', 'color': WHU, 'fontSize': '11px', 'textTransform': 'uppercase', 'marginBottom': '4px', 'display': 'block'}),
            dcc.Dropdown(id='f-ind', options=[{'label': 'All Industries', 'value': 'ALL'}]+[{'label': n.split(' - ')[1][:45] if ' - ' in n else n, 'value': n} for n in nace_list], value='ALL', clearable=False, style={'width': '320px', 'fontFamily': F})]),
        html.Div(id='cat-wrapper', children=[html.Label("Category", style={'fontWeight': '700', 'color': WHU, 'fontSize': '11px', 'textTransform': 'uppercase', 'marginBottom': '4px', 'display': 'block'}),
            dcc.Dropdown(id='f-cat', options=[{'label': LBL[c], 'value': c} for c in CATS], value='Scaler', clearable=False, style={'width': '200px', 'fontFamily': F})]),
    ], style={'display': 'flex', 'gap': '20px', 'flexWrap': 'wrap', 'alignItems': 'flex-end', 'padding': '20px 40px', 'backgroundColor': W, 'borderBottom': f'1px solid {LG}'}),
    html.Div(id='content', style={'padding': '24px 40px', 'minHeight': '500px'}),
    html.Div(html.P("WHU – Otto Beisheim School of Management | Bulgaria ESI Monitor", style={'color': MG, 'fontSize': '11px', 'margin': '0'}),
        style={'background': f'linear-gradient(135deg, {WHU}, #0A3470)', 'padding': '14px 40px', 'textAlign': 'center', 'marginTop': '40px'})
])

@app.callback([Output('active-page','data')]+[Output(f'btn-{v}','style') for _,v in PAGES],
    [Input(f'btn-{v}','n_clicks') for _,v in PAGES], prevent_initial_call=False)
def nav(*clicks):
    ctx = dash.callback_context
    a = 'overview'
    if ctx.triggered and ctx.triggered[0]['prop_id'] != '.':
        a = ctx.triggered[0]['prop_id'].split('.')[0].replace('btn-','')
    return [a]+[{'background':'none','border':'none','color':W if v==a else 'rgba(255,255,255,0.5)',
        'padding':'12px 24px','fontWeight':'700','fontSize':'13px','fontFamily':F,
        'textTransform':'uppercase','letterSpacing':'0.5px','cursor':'pointer',
        'borderBottom':f'3px solid {SKY}' if v==a else '3px solid transparent'} for _,v in PAGES]

@app.callback(Output('cat-wrapper','style'), Input('active-page','data'))
def tc(p): return {'display':'none'} if p in ('overview','growth') else {}

@app.callback(Output('content','children'),
    [Input('active-page','data'),Input('f-yr','value'),Input('f-reg','value'),Input('f-ind','value'),Input('f-cat','value')])
def render(page,year,region,industry,category):
    if not year: year=2024
    if not category: category='Scaler'
    d=df.copy()
    if region and region!='ALL': d=d[d['Region in country clean']==region]
    if industry and industry!='ALL': d=d[d['NACE Rev. 2 main section']==industry]
    try:
        if page=='region': return pg_region(d,year,category)
        elif page=='industry': return pg_industry(d,year,category)
        elif page=='growth': return pg_growth(d,year)
        elif page=='companies': return pg_companies(d,year,category)
        else: return pg_overview(d,year)
    except Exception as e:
        import traceback
        return html.Div([html.H3("Error",style={'color':'#E74C3C'}),html.Pre(traceback.format_exc(),style={'color':'#E74C3C','whiteSpace':'pre-wrap','fontSize':'12px'})])

# =============================================================================
# OVERVIEW
# =============================================================================
def pg_overview(d, yr):
    total=len(d); valid=int(d[f'Scaler {yr}'].notna().sum())
    kpis=[kpi_card('Total Firms',f"{total:,}",MG), kpi_card('Valid Firms',f"{valid:,}",WHU)]
    for i,c in enumerate(CATS):
        kpis.append(kpi_card(LBL[c], f"{int(d[f'{c} {yr}'].sum()):,}", PAL[i]))

    fig_t=go.Figure()
    for i,c in enumerate(CATS):
        counts=[int(d[f'{c} {y}'].sum()) for y in YEARS]
        fig_t.add_trace(go.Scatter(x=YEARS, y=counts, mode='lines+markers', name=LBL[c],
            line=dict(color=PAL[i], width=2.5), marker=dict(size=7)))
    fig_t.update_layout(**base_layout(420, 'Classification Trend 2020–2024'),
        legend=dict(orientation='h', y=-0.15, font=dict(size=10)),
        xaxis=dict(dtick=1, gridcolor=LG), yaxis=dict(gridcolor=LG))

    srows=[{'cat': LBL[c], 'val': int(d[f'{c} {yr}'].sum())} for c in CATS]
    fig_p=go.Figure(go.Pie(labels=[r['cat'] for r in srows], values=[r['val'] for r in srows],
        hole=0.5, marker=dict(colors=PAL, line=dict(color=W, width=2)),
        textinfo='label+percent', textfont=dict(size=11)))
    fig_p.update_layout(**base_layout(420, f'Classification Share – {yr}'), showlegend=False)

    trows=[]
    for c in CATS:
        n=int(d[f'{c} {yr}'].sum()); v=int(d[f'{c} {yr}'].notna().sum())
        trows.append({'Category': LBL[c], 'Count': f"{n:,}", 'Valid': f"{v:,}", 'Share': f"{n/v*100:.2f}%" if v>0 else '0%'})
    tdf=pd.DataFrame(trows)

    return html.Div([
        html.Div(kpis, style={'display':'flex','gap':'12px','flexWrap':'wrap','marginBottom':'28px'}),
        html.Div([box([dcc.Graph(figure=fig_t,config={'displayModeBar':False})]),
                   box([dcc.Graph(figure=fig_p,config={'displayModeBar':False})])],
            style={'display':'grid','gridTemplateColumns':'1.5fr 1fr','gap':'24px','marginBottom':'24px'}),
        box([stitle(f'Detailed Breakdown – {yr}'),
             dash_table.DataTable(data=tdf.to_dict('records'), columns=[{'name':c,'id':c} for c in tdf.columns], **TS)])
    ])

# =============================================================================
# BY REGION
# =============================================================================
def pg_region(d, yr, cat):
    sub=d[d[f'{cat} {yr}']==1]
    rc=sub.groupby('Region in country clean').size().reset_index(name='Count').sort_values('Count')
    if rc.empty: return box([html.P("No data.")])

    fig_bar=go.Figure(go.Bar(x=rc['Count'].tolist(), y=rc['Region in country clean'].tolist(),
        orientation='h', marker_color=SKY, text=rc['Count'].tolist(), textposition='outside',
        textfont=dict(size=11, color=WHU)))
    fig_bar.update_layout(**base_layout(max(480,len(rc)*32), f'{LBL[cat]} by Region – {yr}'),
        yaxis=dict(title=''), xaxis=dict(gridcolor=LG), showlegend=False, bargap=0.3)

    top5=rc.nlargest(5,'Count')['Region in country clean'].tolist()
    fig_tr=go.Figure()
    for i,r in enumerate(top5):
        counts=[]
        for y in YEARS:
            s=d[d[f'{cat} {y}']==1]
            counts.append(int((s['Region in country clean']==r).sum()))
        fig_tr.add_trace(go.Scatter(x=YEARS, y=counts, mode='lines+markers', name=r,
            line=dict(color=PAL[i], width=3), marker=dict(size=7)))
    fig_tr.update_layout(**base_layout(420, f'Top 5 Regions Trend – {LBL[cat]}'),
        xaxis=dict(dtick=1, gridcolor=LG), yaxis=dict(gridcolor=LG),
        legend=dict(orientation='h', y=-0.2, font=dict(size=10)))

    top15=rc.nlargest(15,'Count')['Region in country clean'].tolist()
    z=[]; cat_names=[LBL[c] for c in CATS]
    for r in top15:
        row=[]
        for c in CATS:
            s=d[d[f'{c} {yr}']==1]
            row.append(int((s['Region in country clean']==r).sum()))
        z.append(row)
    fig_h=go.Figure(go.Heatmap(z=z, x=cat_names, y=top15,
        colorscale=[[0,'#F0F4F8'],[0.5,SKY],[1,WHU]],
        text=z, texttemplate='%{text}', textfont=dict(size=10)))
    fig_h.update_layout(**base_layout(max(400,len(top15)*35), f'All Categories × Top 15 Regions – {yr}'),
         xaxis=dict(tickangle=-35, tickfont=dict(size=10)))
    fig_h.update_layout(margin=dict(l=140,r=30,t=50,b=100))

    return html.Div([
        html.Div([box([dcc.Graph(figure=fig_bar,config={'displayModeBar':False})]),
                   box([dcc.Graph(figure=fig_tr,config={'displayModeBar':False})])],
            style={'display':'grid','gridTemplateColumns':'1fr 1fr','gap':'24px','marginBottom':'24px'}),
        box([dcc.Graph(figure=fig_h,config={'displayModeBar':False})])
    ])

# =============================================================================
# BY INDUSTRY
# =============================================================================
def pg_industry(d, yr, cat):
    sub=d[d[f'{cat} {yr}']==1]
    ic=sub.groupby('NACE Rev. 2 main section').size().reset_index(name='Count').sort_values('Count')
    ic['Short']=ic['NACE Rev. 2 main section'].apply(lambda x: x.split(' - ')[1][:40] if ' - ' in str(x) else str(x)[:40])
    if ic.empty: return box([html.P("No data.")])

    fig_bar=go.Figure(go.Bar(x=ic['Count'].tolist(), y=ic['Short'].tolist(),
        orientation='h', marker_color=WHU, text=ic['Count'].tolist(), textposition='outside',
        textfont=dict(size=11, color=WHU)))
    fig_bar.update_layout(**base_layout(max(480,len(ic)*34), f'{LBL[cat]} by Industry – {yr}'),
        yaxis=dict(title=''), xaxis=dict(gridcolor=LG), showlegend=False, bargap=0.3)

    top5=ic.nlargest(5,'Count')['NACE Rev. 2 main section'].tolist()
    fig_tr=go.Figure()
    for i,n in enumerate(top5):
        short=n.split(' - ')[1][:30] if ' - ' in n else n[:30]
        counts=[int((d[d[f'{cat} {y}']==1]['NACE Rev. 2 main section']==n).sum()) for y in YEARS]
        fig_tr.add_trace(go.Scatter(x=YEARS, y=counts, mode='lines+markers', name=short,
            line=dict(color=PAL[i], width=3), marker=dict(size=7)))
    fig_tr.update_layout(**base_layout(420, f'Top 5 Industries Trend – {LBL[cat]}'),
        xaxis=dict(dtick=1, gridcolor=LG), yaxis=dict(gridcolor=LG),
        legend=dict(orientation='h', y=-0.25, font=dict(size=10)))

    return html.Div([
        html.Div([box([dcc.Graph(figure=fig_bar,config={'displayModeBar':False})]),
                   box([dcc.Graph(figure=fig_tr,config={'displayModeBar':False})])],
            style={'display':'grid','gridTemplateColumns':'1.2fr 1fr','gap':'24px'})
    ])

# =============================================================================
# GROWTH
# =============================================================================
def pg_growth(d, yr):
    vals=d[f'Growth {yr}'].dropna(); med=vals.median(); vc=vals.clip(-1,3)

    fig_h=go.Figure(go.Histogram(x=vc.tolist(), nbinsx=100, marker_color=SKY))
    fig_h.add_vline(x=med, line_dash='dash', line_color='#E74C3C', line_width=2,
        annotation_text=f'Median: {med:.1%}', annotation_position='top right')
    fig_h.update_layout(**base_layout(420, f'Employee Growth Distribution – {yr}'),
        xaxis=dict(title='YoY Growth Rate', tickformat='.0%', gridcolor=LG),
        yaxis=dict(title='Firms', gridcolor=LG), showlegend=False, bargap=0.02)

    # Box plots manually
    fig_b=go.Figure()
    for i,y in enumerate(YEARS):
        v=d[f'Growth {y}'].dropna().clip(-1,3).tolist()
        fig_b.add_trace(go.Box(y=v, name=str(y), marker_color=PAL[i]))
    fig_b.update_layout(**base_layout(420, 'Growth Rate by Year'),
        yaxis=dict(title='Growth Rate', tickformat='.0%', gridcolor=LG), showlegend=False)

    aagr=d[f'aagr {yr}'].dropna().clip(-50,100)
    fig_a=go.Figure(go.Histogram(x=aagr.tolist(), nbinsx=100, marker_color=WHU))
    fig_a.add_vline(x=aagr.median(), line_dash='dash', line_color='#E74C3C', line_width=2,
        annotation_text=f'Median: {aagr.median():.1f}%', annotation_position='top right')
    fig_a.update_layout(**base_layout(420, f'Annualised Growth Rate (AAGR) – {yr}'),
        xaxis=dict(title='AAGR (%)', gridcolor=LG), yaxis=dict(title='Firms', gridcolor=LG),
        showlegend=False, bargap=0.02)

    stats=[]
    for y in YEARS:
        v=d[f'Growth {y}'].dropna(); a=d[f'aagr {y}'].dropna()
        stats.append({'Year':str(y), 'Median Growth':f"{v.median():.1%}", 'Mean Growth':f"{v.mean():.1%}",
            'Positive':f"{(v>0).sum():,}", 'Negative':f"{(v<0).sum():,}",
            'Median AAGR':f"{a.median():.1f}%", 'Firms':f"{len(v):,}"})
    sdf=pd.DataFrame(stats)

    return html.Div([
        html.Div([box([dcc.Graph(figure=fig_h,config={'displayModeBar':False})]),
                   box([dcc.Graph(figure=fig_b,config={'displayModeBar':False})])],
            style={'display':'grid','gridTemplateColumns':'1fr 1fr','gap':'24px','marginBottom':'24px'}),
        html.Div([box([dcc.Graph(figure=fig_a,config={'displayModeBar':False})]),
                   box([stitle('Growth Statistics'),
                        dash_table.DataTable(data=sdf.to_dict('records'), columns=[{'name':c,'id':c} for c in sdf.columns], **TS)])],
            style={'display':'grid','gridTemplateColumns':'1fr 1fr','gap':'24px'})
    ])

# =============================================================================
# COMPANIES
# =============================================================================
def pg_companies(d, yr, cat):
    sub=d[d[f'{cat} {yr}']==1].copy()
    dcols=['Company name Latin alphabet','Region in country clean','NACE Rev. 2 main section',
           f'Number of employees {yr}',f'Growth {yr}',f'aagr {yr}']
    dnames=['Company','Region','Industry','Employees','Growth','AAGR']
    avail=[c for c in dcols if c in sub.columns]
    show=sub[avail].head(500).copy()
    if f'Growth {yr}' in show.columns:
        show[f'Growth {yr}']=show[f'Growth {yr}'].apply(lambda x: f"{x:.1%}" if pd.notna(x) else '-')
    if f'aagr {yr}' in show.columns:
        show[f'aagr {yr}']=show[f'aagr {yr}'].apply(lambda x: f"{x:.1f}%" if pd.notna(x) else '-')
    if 'NACE Rev. 2 main section' in show.columns:
        show['NACE Rev. 2 main section']=show['NACE Rev. 2 main section'].apply(
            lambda x: x.split(' - ')[1][:45] if pd.notna(x) and ' - ' in str(x) else str(x)[:45])
    show=show.rename(columns=dict(zip(avail, dnames[:len(avail)])))
    return html.Div([box([stitle(f'{LBL[cat]} – {yr} ({len(sub):,} firms)'),
        html.P("Sortable & filterable.", style={'color':MG,'fontSize':'12px','marginBottom':'16px'}),
        dash_table.DataTable(data=show.to_dict('records'), columns=[{'name':c,'id':c} for c in show.columns],
            page_size=30, sort_action='native', filter_action='native',
            style_cell={'fontFamily':F,'fontSize':'12px','padding':'10px 14px','border':'none',
                'borderBottom':f'1px solid {LG}','textAlign':'left','maxWidth':'280px','overflow':'hidden','textOverflow':'ellipsis'},
            style_header={'backgroundColor':WHU,'color':W,'fontWeight':'700','fontSize':'12px','fontFamily':F,'padding':'12px 14px','border':'none'},
            style_data_conditional=[{'if':{'row_index':'odd'},'backgroundColor':'#F8FAFC'}],
            style_filter={'fontFamily':F,'fontSize':'12px','backgroundColor':LG})])])

if __name__=='__main__':
    print("\n"+"="*50+"\n  WHU Bulgaria ESI Monitor Dashboard\n  Open: http://127.0.0.1:8050\n"+"="*50+"\n")
    
import os

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 8050))
    app.run(debug=False, host='0.0.0.0', port=port)