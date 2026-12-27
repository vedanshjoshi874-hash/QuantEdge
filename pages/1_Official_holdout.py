"""Read-only comparison of saved reports. No market downloads or simulations."""
import json
from pathlib import Path
import pandas as pd
import streamlit as st
import holdout

root = Path(__file__).resolve().parents[1] / 'results'
final = root / 'holdout'
st.set_page_config(page_title='QuantEdge | Official holdout', layout='wide')
st.title('Official holdout · 2026')
if not holdout.completed(final):
    st.info('No verified official result is available. Do not repeat the evaluation.')
    st.stop()

record = json.loads((final / 'complete.json').read_text())
st.caption(f"{record['first_session']} — {record['last_session']} · {record['sessions']} sessions · Frozen revision {record['commit'][:12]}")
research = root / 'research' / 'volume'
folders = {'Development 2022–24': research / 'development',
           'Diagnostic 2025': research / 'validation', 'Official 2026': final}
reports = {label: json.loads((path/'metrics.json').read_text())
           for label, path in folders.items() if (path/'metrics.json').is_file()}
m = reports['Official 2026']
cols = st.columns(4)
cols[0].metric('Ending value', f"₹{holdout.engine.STRATEGY['initial_capital']*(1+m['net_return']):,.2f}")
cols[1].metric('Net return', f"{m['net_return']:+.2%}")
cols[2].metric('Gap vs Nifty 50', f"{100*(m['net_return']-m['benchmark_return']):+.2f} pp")
cols[3].metric('Gap vs equal weight', f"{100*(m['net_return']-m['equal_weight_return']):+.2f} pp")
st.subheader('Independent starting capital of ₹100,000 per window')
fields = {'net_return':'Net return','benchmark_return':'Nifty 50','equal_weight_return':'Equal weight',
          'max_drawdown':'Max drawdown','avg_invested':'Average invested','win_rate':'Win rate',
          'cagr':'CAGR','sharpe':'Sharpe','sharpe_rf6':'Sharpe at 6%','profit_factor':'Profit factor'}
def summary(r):
    rows = {}
    for k,label in fields.items():
        value = r.get(k)
        fmt = '.3f' if k in ('sharpe','sharpe_rf6','profit_factor') else '.2%'
        rows[label] = '—' if value is None else format(value,fmt)
    rows['Trades'] = str(r['trade_count'])
    rows['Months ≥ 2%'] = f"{r['target_months']} / {r['months']}"
    return rows
st.table(pd.DataFrame({k:summary(v) for k,v in reports.items()}))
st.caption('Returns cover unequal periods. The 6% annual hurdle is hypothetical. Cash earns zero. December 2026 ends on the 24th.')
st.subheader('Official monthly returns')
monthly = pd.Series(m['monthly_returns'], name='Net return (%)') * 100
st.bar_chart(monthly)
st.warning('Reliance and JFSL · The effect of the July 2023 demerger on the development strategy and basket remains unresolved. No speculative credit was added.')
st.subheader('Separate diagnostics · cumulative net returns')
st.caption('The 2026 variants were run after the official evaluation. They do not change its result or the frozen strategy.')
for name, key in [('ablation','experiment'),('costs','bps')]:
    table = {}
    for label,path in folders.items():
        file = (root / 'post_holdout_diagnostics' if path == final else path) / (name+'.csv')
        if file.is_file():
            table[label] = pd.read_csv(file).set_index(key).net_return
    if table:
        st.write('Remove one factor' if key=='experiment' else 'Cost per side in basis points')
        st.table(pd.DataFrame(table).style.format('{:.2%}'))
