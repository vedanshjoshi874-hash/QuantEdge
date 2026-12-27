"""Read-only dashboard for completed, local backtest results."""
import json
from pathlib import Path
import pandas as pd
import engine
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go

ROOT=Path(__file__).resolve().parent
st.set_page_config(page_title='QuantEdge | Research Terminal',page_icon='📈',layout='wide')
st.title('QuantEdge | Trading Research Terminal')
st.caption('Historical simulation only. Five-factor signals, portfolio risk controls and transparent evaluation.')
research=ROOT/'results/research'
period=st.sidebar.radio('Research window',['validation','development'],
                        format_func=lambda x: '2025 · Validation' if x=='validation' else '2022–24 · Development')
path=research/'volume'/period/'metrics.json'
m=json.loads(path.read_text()); base=path.parent
st.sidebar.write(f"Cost per side: {m['cost_per_side']:.2%}")
st.sidebar.metric('Annualized Sharpe',f"{m['sharpe']:.2f}")
st.sidebar.caption(f"BUY ≥ {m['buy']}   ·   SELL ≤ {m['sell']}   ·   Next open")
names=dict(trend='Trend',momentum='Momentum',volume='Volume confirmation',
           volatility='Volatility',resilience='Relative Market Resilience')
for key,w in m['weights'].items():
    st.sidebar.write(f'{names[key]} · {w:.0%}')
st.sidebar.caption('Historical research only · Holdout sealed')
e=pd.read_csv(base/'equity.csv',parse_dates=['date']); t=pd.read_csv(base/'trades.csv'); s=pd.read_csv(base/'signals.csv',parse_dates=['date'])
cols=st.columns(5)
cols[0].metric('Net return',f"{m['net_return']:.2%}")
cols[1].metric('Benchmark',f"{m['benchmark_return']:.2%}")
cols[2].metric('Max drawdown',f"{m['max_drawdown']:.2%}")
cols[3].metric('Win rate',f"{m['win_rate']:.1%}" if m['win_rate'] is not None else 'N/A')
cols[4].metric('Closed trades',m['trade_count'])
over,scan,risk,lab,journal=st.tabs(['Performance','Signal explorer','Risk controls','Factor laboratory','Trade journal'])
with over:
    st.plotly_chart(px.line(e,x='date',y=['equity','benchmark'],title='Portfolio equity vs Nifty 50 price index',labels={'value':'INR','variable':'Series'}),width='stretch')
    monthly=pd.Series(m['monthly_returns'])
    monthly.index=pd.to_datetime(monthly.index)
    heat=monthly.groupby([monthly.index.year,monthly.index.month]).last().unstack()
    heat.columns=['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec']
    heat.index=heat.index.astype(str)
    fig=px.imshow(heat*100,text_auto='.2f',aspect='auto',color_continuous_midpoint=0,
                  color_continuous_scale=['#d95c65','#202d40','#13ae92'],title='Monthly returns (%)')
    fig.update_yaxes(type='category')
    st.plotly_chart(fig,width='stretch')
    st.caption(f"Return gap vs Nifty price index · {(m['net_return']-m['benchmark_return'])*100:+.2f} pp. Strategy includes dividends. Index excludes dividends.")
    st.write(f"Monthly target (2%): {m['target_months']} of {m['months']} months. Sharpe: {m['sharpe'] if m['sharpe'] is not None else 'N/A'}")
with scan:
    day=st.selectbox('Historical decision date',sorted(s.date.unique(),reverse=True),format_func=lambda d:pd.Timestamp(d).strftime('%d %b %Y'))
    ss=s[s.date==day]; st.dataframe(ss[['symbol','decision','score']],hide_index=True,width='stretch')
    sym=st.selectbox('Inspect stock',sorted(ss.symbol.unique())); r=ss[ss.symbol==sym].iloc[0]
    vals=pd.DataFrame({'factor':list(m['weights']),'score':[r[k] for k in m['weights']],'contribution':[r[k]*w for k,w in m['weights'].items()]})
    st.plotly_chart(px.bar(vals,x='factor',y='contribution',color='contribution',title=f'{sym}: weighted decision contributions'),width='stretch')
    st.markdown(f"**{r.decision} · {r.score:+.2f}**  |  Buy at +25 or above · Exit at zero or below")
    if r.decision=='HOLD':
        st.caption('The position remains open with its trailing stop.')
    elif r.decision=='STAY OUT':
        st.caption('No entry qualified under the score and portfolio rules.')
    if day==s.date.max():
        st.caption('Final close of this window. No further orders execute.')
    @st.cache_data
    def history(end):
        return engine.load_prices(engine.STRATEGY,end)
    bars=history(engine.STRATEGY[period][1])[sym].loc[:day].tail(90)
    chart=go.Figure(go.Candlestick(x=bars.index,open=bars.Open,high=bars.High,
                    low=bars.Low,close=bars.Close,name=sym))
    chart.update_layout(title=f'{sym} · Daily prices through selected close (INR)',
                        xaxis_rangeslider_visible=False)
    st.plotly_chart(chart,width='stretch')
    st.write(r.reason); st.caption('BUY and SELL signals are candidates for next-session execution; risk limits may prevent execution.')
with risk:
    st.plotly_chart(px.area(e,x='date',y='drawdown',title='Portfolio drawdown'),width='stretch')
    st.plotly_chart(px.line(e,x='date',y='positions',title='Concurrent positions'),width='stretch')
    st.write('Planned risk per trade: 1%; allocation cap: 20%; monthly loss trigger: 5%; portfolio drawdown trigger: 10%. Gaps can exceed these limits.')
    st.dataframe(e[e.risk_halt | e.monthly_halt],hide_index=True,width='stretch')
with lab:
    if (base/'ablation.csv').exists():
        a=pd.read_csv(base/'ablation.csv'); st.plotly_chart(px.bar(a,x='experiment',y='net_return',title='Remove-one-factor comparison'),width='stretch'); st.dataframe(a[['experiment','net_return','max_drawdown','sharpe','trade_count']],hide_index=True,width='stretch')
    else: st.info('Run the same experiment with --ablation to generate this comparison.')
    st.caption('Ablation measures contribution within this specific strategy, not causal proof.')
    if (base/'costs.csv').exists():
        costs=pd.read_csv(base/'costs.csv')
        fig=px.line(costs,x='bps',y='net_return',markers=True,title='Transaction costs per side',
                    labels={'bps':'Basis points','net_return':'Net return'})
        fig.update_yaxes(tickformat='.1%')
        st.plotly_chart(fig,width='stretch')
    grid=pd.read_csv(research/'grid.csv')
    profile=st.selectbox('Development weight profile',['low_trend','equal','original','resilience_focus'])
    matrix=grid[grid.weights==profile].pivot(index='sell',columns='buy',values='sharpe')
    fig=px.imshow(matrix,text_auto='.2f',aspect='auto',title='2022–24 only · Sharpe by entry and exit threshold')
    fig.update_xaxes(type='category')
    fig.update_yaxes(type='category')
    st.plotly_chart(fig,width='stretch')
with journal:
    t['entry_value_inr']=(t.quantity*t.entry_price).round(2)
    st.caption('Entry value excludes costs. Realized P&L includes fees and dividends.')
    st.dataframe(t,hide_index=True,width='stretch')
    st.download_button('Download trade journal',t.to_csv(index=False),'trades.csv','text/csv')
