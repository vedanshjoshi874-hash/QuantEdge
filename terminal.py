"""QuantEdge's read-only product interface. Run with streamlit run terminal.py."""
from html import escape
import calendar

import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st

import engine
import terminal_data as db
from terminal_data import CFG, PORTS, WINDOWS, NAMES

BLUE, GREEN, RED, GOLD = "#38BDF8", "#22C55E", "#EF4444", "#F59E0B"
WHITE, MUTED, LINE, VIOLET = "#F8FAFC", "#94A3B8", "#263349", "#A78BFA"
COLORS = [BLUE, VIOLET, GOLD]
DECISIONS = {"BUY":GREEN, "SELL":RED, "STAY OUT":GOLD, "HOLD":BLUE}
st.set_page_config(page_title="QuantEdge · Research terminal", layout="wide", page_icon=":material/monitoring:")
st.html("<style>"+(db.ROOT/"terminal.css").read_text()+"</style>")


def pct(x):
    return "—" if pd.isna(x) else f"{x:+.2%}" if x else "0.00%"


def money(x):
    return f"₹{x:,.2f}"


def tone(x):
    return MUTED if pd.isna(x) or x==0 else GREEN if x>0 else RED


def num(x):
    return "—" if pd.isna(x) else f"{x:.2f}"


def section(title, meta=""):
    st.html(f'<div class="qsection">{escape(title)}<small>{escape(meta)}</small></div>')


def note(text, color=BLUE):
    st.html(f'<div class="qnote" style="border-color:{color}">{escape(text)}</div>')


def cards(items, compact=False):
    css = "qgrid qstrip" if compact else "qgrid"
    html = f'<div class="{css}" style="--n:{len(items)}">'
    for label, value, color, *hint in items:
        html += f'<div class="qcard"><div class="qlabel">{escape(label)}</div><div class="qnum" style="color:{color}">{escape(str(value))}</div>'
        if hint:
            html += f'<div class="qhint">{escape(hint[0])}</div>'
        html += '</div>'
    return html+'</div>'


def plot(fig, height=300, hover="closest", key=None):
    fig.update_layout(template="plotly_dark", height=height, paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)", font=dict(family="Inter, Arial, sans-serif",size=12,color=MUTED),
        margin=dict(l=6,r=10,t=10,b=8), hovermode=hover, dragmode="zoom",
        hoverlabel=dict(bgcolor="#151F32",font_color=WHITE,bordercolor=LINE),
        legend=dict(orientation="h",y=1.03,yanchor="bottom",x=0,font=dict(size=11,color="#CBD5E1")))
    fig.update_xaxes(automargin=True,showgrid=False,zeroline=False,tickfont_size=11)
    fig.update_yaxes(automargin=True,gridcolor=LINE,zerolinecolor="#455670",tickfont_size=11)
    st.plotly_chart(fig,theme=None,width="stretch",key=key,config={"displaylogo":False,
        "responsive":True,"scrollZoom":False,"modeBarButtonsToRemove":["select2d","lasso2d"]})


def curve(f, daily):
    section("Portfolio equity", "Daily close" if daily else "Month-end · opening balance included")
    fig = go.Figure()
    for i,(key,label) in enumerate(PORTS.items()):
        fig.add_trace(go.Scatter(x=f.index,y=f[key],name=label,mode="lines",
            line=dict(color=COLORS[i],width=2.6 if not i else 1.7),
            hovertemplate="₹%{y:,.2f}<extra>"+label+"</extra>"))
    fig.update_yaxes(tickprefix="₹",tickformat=",.0f")
    fig.update_xaxes(nticks=6)
    plot(fig,310,"x unified")


def allocation(m):
    section("Capital allocation","Average at close")
    values = [m['avg_invested'], m['avg_cash']]
    fig = go.Figure(go.Pie(values=values,labels=["Invested","Cash"],hole=.79,sort=False,
        marker_colors=[BLUE,"#334664"],textinfo="none",showlegend=False,
        hovertemplate="%{label} · %{value:.2%}<extra></extra>"))
    fig.add_annotation(x=.5,y=.5,showarrow=False,text=f"<b>{values[0]:.1%}</b><br><span style='font-size:12px;color:{MUTED}'>Invested</span>",font_size=23,font_color=WHITE)
    plot(fig,199)
    st.html("".join(f'<div class="qlegend"><i style="background:{color}"></i>{label}<strong>{value:.2%}</strong></div>'
                    for color,label,value in zip([BLUE,"#64748B"],["Invested","Cash"],values)))


def drawdown(f,daily):
    section("Drawdown", "Daily" if daily else "Month-end observations")
    fig=go.Figure(go.Scatter(x=f.index,y=f.drawdown,mode="lines",fill="tozeroy",
        fillcolor="rgba(239,68,68,.13)",line=dict(color=RED,width=1.8),hovertemplate="%{y:.2%}<extra></extra>"))
    fig.update_yaxes(tickformat=".1%")
    fig.update_xaxes(nticks=6)
    plot(fig,195)
    if not daily:
        st.caption("Monthly observations can miss intramonth losses. The maximum drawdown card uses the saved daily result.")


def heat(matrix, fmt, xlabel="", ylabel="", height=260):
    fig=go.Figure(go.Heatmap(x=list(map(str,matrix.columns)),y=list(map(str,matrix.index)),z=matrix.values,
        zmid=0,colorscale=[[0,"#9D3542"],[.5,"#1C2C42"],[1,"#107B55"]],xgap=3,ygap=3,
        showscale=False,hoverongaps=False,texttemplate="%{z:"+fmt+"}",textfont=dict(color=WHITE,size=11),
        hovertemplate="%{y} · %{x}<br>%{z:"+fmt+"}<extra></extra>"))
    fig.update_xaxes(type="category",title=xlabel)
    fig.update_yaxes(type="category",title=ylabel,autorange="reversed")
    plot(fig,height)


def calendar_panel(period,m):
    with st.container(border=True):
        section("Monthly returns",f"{m['target_months']} of {m['months']} months reached 2%")
        monthly = pd.Series(m["monthly_returns"],dtype=float)
        if monthly.empty:
            st.info("No monthly summary available.")
            return
        idx=pd.to_datetime(monthly.index)
        grid=monthly.groupby([idx.year,idx.month]).last().unstack().reindex(columns=range(1,13))
        grid.columns=list(calendar.month_abbr)[1:]
        html=""
        for y,row in grid.iterrows():
            html+=f'<div class="qyear"><strong>{y}</strong><div class="qmonths">'
            for month,v in row.items():
                rgb="34,197,94" if v>0 else "239,68,68"
                alpha=min(.66,.12+abs(v)*14) if pd.notna(v) and v!=0 else 0
                html+=f'<div style="background:rgba({rgb},{alpha:.2f})"><span>{month}</span>{pct(v)}</div>'
            html+='</div></div>'
        st.html(html)
        if period=="test":
            st.caption("December includes sessions through 24 December only.")


def annual(period):
    data=db.monthly(period)
    if data.empty:
        st.info("Benchmark summary unavailable.")
        return
    annual=(1+data[list(PORTS)]).groupby(data.date.dt.year).prod()-1
    with st.container(border=True):
        section("Annual comparison","Through 24 Dec" if period=="test" else "Calendar years")
        fig=go.Figure()
        for (col,label),color in zip(PORTS.items(),COLORS):
            fig.add_bar(x=annual.index.astype(str),y=annual[col],name=label,marker_color=color,
                        texttemplate="%{y:.2%}",textposition="outside",cliponaxis=False,
                        hovertemplate="%{y:.2%}<extra>"+label+"</extra>")
        fig.update_xaxes(type="category")
        fig.update_yaxes(tickformat=".0%")
        fig.update_layout(bargap=.32)
        plot(fig,240)


def overview(p,m):
    ret=m["net_return"]
    initial=CFG["initial_capital"]
    top=[("Portfolio value",money(initial*(1+ret)),WHITE,"Starting capital "+money(initial)),
         ("Net return",pct(ret),tone(ret),f"{(ret-m['benchmark_return'])*100:+.2f} pp vs Nifty 50"),
         ("Nifty 50",pct(m['benchmark_return']),tone(m['benchmark_return']),"Price index"),
         ("Equal-weight basket",pct(m["equal_weight_return"]),tone(m["equal_weight_return"]),"Five stocks · buy and hold")]
    bottom=[("Max drawdown",pct(m["max_drawdown"]),tone(m["max_drawdown"])),
            ("Sharpe · 0% hurdle",num(m.get("sharpe")),tone(m.get("sharpe"))),
            ("Win rate",f"{m['win_rate']:.1%}" if m.get("win_rate") is not None else "—",WHITE),
            ("Closed trades",m["trade_count"],WHITE),("Average invested",f"{m['avg_invested']:.2%}",BLUE)]
    st.html(cards(top)+cards(bottom,True))
    f,daily=db.levels(p)
    left,right=st.columns([2.2,1])
    with left,st.container(border=True):
        if f.empty:
            st.info("Equity history unavailable. Summary metrics are shown above.")
        else:
            curve(f,daily)
    with right,st.container(border=True):
        allocation(m)
    with st.container(border=True):
        section("Research conclusion", WINDOWS[p])
        nifty_gap = 100 * (ret - m["benchmark_return"])
        basket_gap = 100 * (ret - m["equal_weight_return"])
        if nifty_gap < 0 and basket_gap < 0:
            st.write(f"QuantEdge returned {pct(ret)}, trailing Nifty 50 by {abs(nifty_gap):.2f} "
                     f"percentage points and equal weight by {abs(basket_gap):.2f} points.")
        else:
            st.write(f"QuantEdge returned {pct(ret)}. Gaps in percentage points were "
                     f"{nifty_gap:+.2f} versus Nifty 50 and {basket_gap:+.2f} versus equal weight.")
        if p == "test":
            st.caption("The official holdout showed no return advantage over either benchmark.")
    if not f.empty:
        with st.container(border=True):
            drawdown(f,daily)
    calendar_panel(p,m)
    annual(p)


def unavailable(kind):
    with st.container(border=True):
        section("Local records required","Historical data only")
        st.write(f"This view needs {kind}. The public release contains aggregate results only. Private market and execution records are excluded.")
        st.caption("Use Overview or Backtesting Lab for published returns. Local users can restore matching historical files. Never repeat the official holdout.")
        st.html(cards([("Universe",len(CFG["symbols"]),WHITE),("BUY threshold",CFG["buy"],GREEN),
                       ("SELL threshold",CFG["sell"],RED)], True))
        st.write(" · ".join(s.removesuffix(".NS") for s in CFG["symbols"]))


def session_picker(p,frame):
    dates=sorted(frame.date.unique(),reverse=True)
    previous=st.session_state.get("asof_"+p)
    if "day_"+p not in st.session_state and previous in dates:
        st.session_state["day_"+p]=previous
    day=st.selectbox("Historical session",dates,
                     format_func=lambda x:pd.Timestamp(x).strftime("%d %b %Y"),key="day_"+p)
    st.session_state["asof_"+p]=day
    return day


def decisions(df):
    def style(x):
        color=DECISIONS.get(x,MUTED)
        return f"color:{color};background-color:{color}16;font-weight:bold"
    return df.style.map(style,subset=["Decision"]).format(precision=1,na_rep="—")


def scanner(p,m):
    data=db.private(p,"signals")
    if data.empty:
        return unavailable("the date-level signal file")
    a,b,c=st.columns([1,1.3,1])
    with a:
        day=session_picker(p,data)
    with b:
        include=st.multiselect("Filter decisions",list(DECISIONS),placeholder="All decisions")
    with c:
        order=st.selectbox("Sort by",["Score","Symbol","Strength",*NAMES.values()])
    rows=data[data.date==day].copy()
    if include:
        rows=rows[rows.decision.isin(include)]
    st.caption("Historical close signals only. Strength is the absolute score out of 100, not a probability. Select a column header to sort.")
    if rows.empty:
        st.info("No stocks match these decisions on the selected date.")
        return
    rows[list(NAMES)]=rows[list(NAMES)].replace(-0.0,0.0)
    rows["Strength"]=rows.score.abs()
    rows["Session"]=pd.Timestamp(day).strftime("%d %b %Y")
    rows["Explanation"]=[db.explain(r,m) for _,r in rows.iterrows()]
    rows=rows.rename(columns={"symbol":"Symbol","decision":"Decision","score":"Score",**NAMES})
    rows=rows.sort_values(order,ascending=order=="Symbol")
    columns=["Symbol","Decision","Score","Strength",*NAMES.values(),"Session","Explanation"]
    st.dataframe(decisions(rows[columns]),hide_index=True,width="stretch",
        column_config={"Strength":st.column_config.ProgressColumn(min_value=0,max_value=100,format="%.1f"),
                       NAMES["resilience"]:st.column_config.NumberColumn("Resilience",format="%.1f")})
    section("Decision notes",f"{len(rows)} stocks")
    for _,row in rows.iterrows():
        color=DECISIONS.get(row.Decision,MUTED)
        st.html(f'<div class="qnote" style="border-color:{color}"><b>{escape(row.Symbol)}</b> &nbsp; <b style="color:{color}">{escape(row.Decision)}</b> &nbsp; {escape(row.Explanation)}</div>')
    st.caption("BUY queues a possible new position. SELL exits a long. HOLD retains one. STAY OUT keeps the stock unowned. The final close has no next-session execution.")


def contribution(row,m):
    labels=list(NAMES.values())
    raw=pd.Series({k:row[k] for k in NAMES})
    weighted=raw*pd.Series(m["weights"])
    fig=go.Figure(go.Bar(y=labels,x=weighted.values,orientation="h",marker_color=[tone(x) for x in weighted],
        customdata=raw.values,hovertemplate="%{y}<br>Raw %{customdata:.1f}<br>Weighted %{x:+.2f}<extra></extra>",
        texttemplate="%{x:+.1f}",textposition="outside",cliponaxis=False))
    span=max(5.,weighted.abs().max()*1.5)
    fig.update_xaxes(range=[-span,span])
    fig.update_yaxes(autorange="reversed",tickvals=labels,ticktext=labels[:-1]+["Resilience"])
    plot(fig,240)
    frame=pd.DataFrame({"Factor":labels,"Raw":raw.values,"Weight":[m["weights"][k] for k in NAMES],
                        "Contribution":weighted.values})
    st.dataframe(frame.style.format({"Raw":"{:+.1f}","Weight":"{:.0%}","Contribution":"{:+.2f}"}),hide_index=True,width="stretch")


def candles(p,sym,day,count):
    bars=db.candles(p,sym,day).tail(count)
    trades=db.private(p,"trades")
    if bars.empty:
        st.info("Local OHLCV unavailable or unverified. No price chart or fills can be shown.")
        return
    fig=make_subplots(rows=2,cols=1,shared_xaxes=True,row_heights=[.78,.22],vertical_spacing=.05)
    fig.add_trace(go.Candlestick(x=bars.index,open=bars.Open,high=bars.High,low=bars.Low,close=bars.Close,
        increasing_line_color=GREEN,decreasing_line_color=RED,name="OHLC"),row=1,col=1)
    for n,color in [(20,BLUE),(50,VIOLET)]:
        fig.add_trace(go.Scatter(x=bars.index,y=bars[f"EMA {n}"],name=f"EMA {n}",mode="lines",
            line=dict(color=color,width=1.6),hovertemplate="₹%{y:,.2f}"),row=1,col=1)
    fig.add_trace(go.Bar(x=bars.index,y=bars.Volume,name="Volume",marker_color=[
        GREEN if c>=o else RED for o,c in zip(bars.Open,bars.Close)],opacity=.65),row=2,col=1)
    if not trades.empty:
        for side,color,marker in [("entry",GREEN,"triangle-up"),("exit",RED,"triangle-down")]:
            fills=trades[(trades.symbol==sym)&trades[side+"_date"].isin(bars.index)]
            if not fills.empty:
                fig.add_trace(go.Scatter(x=fills[side+"_date"],y=fills[side+"_price"],mode="markers",
                    marker=dict(size=13,color=color,symbol=marker,line=dict(width=1,color=WHITE)),
                    name=side.title(),hovertemplate="%{x|%d %b %Y} · ₹%{y:,.2f}"),row=1,col=1)
    missing=pd.date_range(bars.index.min(),bars.index.max()).difference(bars.index)
    fig.update_xaxes(rangeslider_visible=False,nticks=6,rangebreaks=[dict(values=missing)])
    fig.update_yaxes(tickprefix="₹",row=1,col=1)
    plot(fig,430)
    st.caption("Markers use only recorded simulation fills inside the chart. No hypothetical price is plotted." if not trades.empty
               else "No verified local ledger. Execution markers are unavailable.")


def stock(p,m):
    data=db.private(p,"signals")
    if data.empty:
        return unavailable("historical stock signals and OHLCV")
    a,b,c=st.columns(3)
    with a:
        day=session_picker(p,data)
    with b:
        sym=st.selectbox("Stock",sorted(data.loc[data.date==day,"symbol"].unique()))
    with c:
        count=st.selectbox("Chart sessions",[30,60,120,240],index=1)
    hist=data[(data.symbol==sym)&(data.date<=day)].sort_values("date").tail(count)
    if hist.empty:
        return unavailable("the selected session")
    row=hist.iloc[-1]
    note(f"{row.decision}  ·  {sym}  ·  {num(row.score)}    {db.explain(row,m)}",DECISIONS.get(row.decision,BLUE))
    if day==data.date.max():
        st.caption("Last close of the experiment. No further orders execute.")
    with st.container(border=True):
        section("Price & volume","₹ · daily bars through selected close")
        candles(p,sym,day,count)
    left,right=st.columns([1.25,1])
    with left,st.container(border=True):
        section("Composite score","Closing signals")
        fig=go.Figure(go.Scatter(x=hist.date,y=hist.score,line_color=BLUE,hovertemplate="%{y:.2f}<extra></extra>"))
        for key,color in [("buy",GREEN),("sell",RED)]:
            fig.add_hline(y=m[key],line_dash="dot",line_color=color,
                          annotation_text=f"{key.upper()} {m[key]}",annotation_font_color=color)
        plot(fig,300)
        st.caption("Scores use closes within this window. Stops and risk limits can override the threshold decision.")
    with right,st.container(border=True):
        section("Weighted contributions","Score points")
        contribution(row,m)


def risk(p,m):
    st.html(cards([("Risk per trade",f"{engine.RISK:.0%}",BLUE),("Allocation cap",f"{engine.CAP:.0%}",WHITE),
                   ("Monthly loss trigger",f"{engine.MONTH_LIMIT:.0%}",GOLD),("Drawdown halt",f"{engine.DD_LIMIT:.0%}",RED)]))
    f,daily=db.levels(p)
    a,b=st.columns([1,1.65])
    with a,st.container(border=True):
        allocation(m)
    with b,st.container(border=True):
        if not f.empty:
            drawdown(f,daily)
        if daily:
            st.caption(f"Flagged closes · Monthly limit {int(f.monthly_halt.sum())}  /  Portfolio halt {int(f.risk_halt.sum())}")
        else:
            st.caption("Session-level halt flags require a local daily ledger.")
    if daily:
        with st.container(border=True):
            section("Capital use","Daily close")
            fig=go.Figure()
            for name,v,color in [("Invested",1-f.cash/f.equity,BLUE),("Cash",f.cash/f.equity,"#475A76")]:
                fig.add_scatter(x=f.index,y=v,name=name,stackgroup="allocation",line_width=.5,
                                line_color=color,hovertemplate="%{y:.1%}")
            fig.update_yaxes(tickformat=".0%",range=[0,1])
            plot(fig,230,"x unified")
    if not daily:
        st.caption("Daily allocation history is private. The allocation chart shows average closing exposure.")
    with st.container(border=True):
        section("Position sizing","Illustration only · no orders")
        st.caption("Change the hypothetical inputs below. Neither the saved portfolio nor any recorded trade will change.")
        inputs=st.columns(4)
        equity=inputs[0].number_input("Portfolio equity (₹)",min_value=1.,value=100000.,step=1000.)
        cash=inputs[1].number_input("Available cash (₹)",min_value=0.,value=50000.,step=1000.)
        price=inputs[2].number_input("Entry price (₹)",min_value=.01,value=1000.,step=10.)
        atr=inputs[3].number_input("Prior ATR (₹)",min_value=.01,value=20.,step=1.)
        result=db.size(equity,cash,price,atr,m["cost_per_side"])
        if cash>equity:
            st.warning("For this cash-only illustration, cash cannot exceed equity.")
        elif result is None:
            st.warning("Two ATRs must fit below the entry price to set a positive stop.")
        else:
            qty,stop,paid,loss,limit=result
            st.html(cards([("Shares",qty,BLUE),("Initial stop",money(stop),WHITE),
                           ("Entry incl. fee",money(paid),WHITE),("Planned loss",money(loss),GOLD)],True))
            st.caption(f"Binding constraint · {limit}. Whole shares only. Costs of {m['cost_per_side']:.2%} per side enter both sizing and planned loss.")
    st.write("The initial stop sits two average true ranges below entry. After each close it can rise to the close minus two ATRs, never fall. A gap can produce a larger loss. The monthly trigger resets next month. The peak-equity halt persists through the window.")


def diagnostic(name):
    df=db.diagnose(name)
    if df.empty:
        st.info("No saved diagnostic table.")
        return
    ablation=name=="ablation"
    section("Factor ablation" if ablation else "Transaction cost sensitivity","Cumulative returns")
    fig=go.Figure()
    for i,k in enumerate(df):
        opts=dict(x=df.index,y=df[k],name=["Development","Diagnostic","Post-holdout"][list(reversed(WINDOWS)).index(k)],
                  marker_color=COLORS[i],hovertemplate="%{y:+.2%}")
        if ablation:
            fig.add_bar(**opts)
        else:
            fig.add_scatter(**opts,mode="lines+markers",line=dict(color=COLORS[i]))
    fig.update_yaxes(tickformat=".0%")
    if not ablation:
        fig.update_xaxes(title="Basis points per side",dtick=10)
    plot(fig,320,"x unified")
    df=df.rename(columns={"development":"2022–24","validation":"2025","test":"2026 diagnostics"})
    st.dataframe(df.style.format("{:+.2%}",na_rep="—"),width="stretch")
    st.caption("2026 variants were calculated after the official evaluation. Only the all-five, 20 bps reference is official. No new simulations run here.")


def factors(p,m):
    ab=db.diagnose("ablation")
    with st.container(border=True):
        section("Relative Market Resilience","Custom factor · 60 sessions")
        st.write("How well did the stock hold up on days the Nifty fell? For each declining index day, subtract the index return from the stock return. Average those differences over the last 60 sessions, multiply by 10,000 and clip to ±100. At least five down days are required.")
        if {"all five","without resilience"}.issubset(ab.index):
            impact=ab.loc["without resilience"]-ab.loc["all five"]
            section("Return difference · without resilience minus all five","Percentage points")
            st.html(cards([("2026 · Post-holdout diagnostic" if k=="test" else WINDOWS[k],f"{v*100:+.2f} pp",tone(v)) for k,v in impact.items()]))
            if len(impact)==3 and (impact<0).all():
                st.write("The four-factor variant earned less in all three periods. In the post-holdout "
                         f"diagnostic it lost {abs(ab.loc['without resilience','test']):.2%}, compared with "
                         f"{abs(ab.loc['all five','test']):.2%} for the frozen strategy. Rescaling the other "
                         "weights also changed trade timing and turnover, so the gap cannot be attributed to resilience alone.")
        st.caption("Lower-beta stocks can outperform on down days simply by moving less. Resilience may overlap with the volatility factor.")
    with st.container(border=True):
        section("Weight versus dispersion","Development only · sample standard deviation")
        d=db.table(db.ROOT/"results/research/volume/development/dispersion.csv",["factor","raw_sd","weighted_sd"])
        if d.empty:
            st.info("Development dispersion report unavailable.")
        else:
            d["Weight"]=d.factor.map(m["weights"])
            d["Factor"]=d.factor.map(NAMES)
            st.dataframe(d[["Factor","Weight","raw_sd","weighted_sd"]].rename(columns={"raw_sd":"Raw SD","weighted_sd":"Weighted SD"}).style.format(
                {"Weight":"{:.0%}","Raw SD":"{:.2f}","Weighted SD":"{:.2f}"}),hide_index=True,width="stretch")
            fig=go.Figure(go.Bar(x=d.weighted_sd,y=d.factor.str.title(),orientation="h",marker_color=[
                BLUE if k=="resilience" else "#607998" for k in d.factor],texttemplate="%{x:.2f}",textposition="inside"))
            fig.update_xaxes(title="Weighted score dispersion")
            plot(fig,245)
            st.caption("3,695 development observations. Volatility varied most after weighting. Covariance, thresholds and allocation also influence outcomes.")
    with st.container(border=True):
        diagnostic("ablation")
    frame=db.private(p,"signals")
    if not frame.empty:
        with st.expander("Inspect individual contributions"):
            day=session_picker(p,frame)
            current=frame[frame.date==day]
            sym=st.selectbox("Company",sorted(current.symbol.unique()))
            contribution(current[current.symbol==sym].iloc[0],m)
    else:
        st.caption("Individual contributions require the local historical signal file.")


def comparison():
    results={}
    for p in reversed(WINDOWS):
        m=db.metrics(p)
        if m:
            results[WINDOWS[p].split(" · ")[0]]={
                "Portfolio value":money(CFG["initial_capital"]*(1+m["net_return"])),
                "Net return":pct(m["net_return"]),"Nifty 50":pct(m["benchmark_return"]),
                "Equal weight":pct(m["equal_weight_return"]),"CAGR":pct(m.get("cagr")),
                "Drawdown":pct(m["max_drawdown"]),"Sharpe":num(m.get("sharpe")),
                "Sharpe · 6%":num(m.get("sharpe_rf6")),"Win rate":pct(m.get("win_rate")).lstrip("+"),
                "Profit factor":num(m.get("profit_factor")),"Trades":str(m["trade_count"]),
                "Months ≥ 2%":f"{m['target_months']} / {m['months']}"}
    if results:
        st.dataframe(pd.DataFrame(results),width="stretch",height="content")
        st.caption("2022–24 development · 2025 diagnostic validation · 2026 official holdout. Each starts flat with ₹100,000. The 6% annual hurdle is hypothetical, with no interest credited to cash.")


def methodology():
    st.write("2021 supplied indicator warm-up. The development search compared 112 combinations on 2022–24 only. Eligibility required 30 closed trades, defined Sharpe and no worse than 10% drawdown. The ranking used 40% own Sharpe, 40% neighborhood median and 20% neighborhood minimum across eligible neighbors.")
    st.write("Prior results were visible for 2025, so it is diagnostic. The frozen strategy ran once for 1 January through 24 December 2026. Signals queue at close for the next open, sells first. Each experiment liquidates at its final close. The equal-weight basket buys at the first close and uses the same fees and dividend treatment. Nifty 50 excludes dividends.")


def lab(p,m):
    with st.container(border=True):
        section("Window comparison","Independent starting balances")
        comparison()
    with st.container(border=True):
        section("Parameter sensitivity","Development only · Sharpe")
        grid=db.table(db.ROOT/"results/research/grid.csv",["weights","buy","sell","sharpe"])
        if grid.empty:
            st.info("Archived sensitivity grid unavailable.")
        else:
            profiles=sorted(grid.weights.unique(),key=lambda v:v!="low_trend")
            profile=st.selectbox("Archived weight profile",profiles,format_func=lambda x:x.replace("_"," ").title())
            matrix=grid[grid.weights==profile].pivot(index="sell",columns="buy",values="sharpe")
            heat(matrix,".2f","BUY threshold","SELL threshold",310)
            st.caption("Saved research grid including ineligible combinations. The frozen profile is Low Trend at +25 / 0. This display never changes the active strategy.")
    with st.container(border=True):
        diagnostic("costs")
    section(WINDOWS[p],"Selected research period")
    annual(p)
    calendar_panel(p,m)
    with st.expander("Backtesting methodology"):
        methodology()


def journal(p,m):
    trades=db.private(p,"trades")
    if trades.empty:
        return unavailable("the private simulated trade ledger")
    a,b,c=st.columns(3)
    symbols=a.multiselect("Stock",sorted(trades.symbol.unique()),placeholder="All stocks")
    profit=b.selectbox("Outcome",["All trades","Profit","Loss","Flat"])
    reasons=c.multiselect("Exit reason",sorted(trades.reason.dropna().unique()),placeholder="All exits")
    left,right=st.columns(2)
    dates=left.date_input("Exit date range",value=tuple(pd.Timestamp(x).date() for x in CFG[p]),key="range_"+p)
    query=right.text_input("Search journal",placeholder="Stock, factor or exit reason").strip()
    t=trades.copy()
    if symbols:
        t=t[t.symbol.isin(symbols)]
    if reasons:
        t=t[t.reason.isin(reasons)]
    if profit!="All trades":
        t=t[{"Profit":t.pnl>0,"Loss":t.pnl<0,"Flat":t.pnl==0}[profit]]
    if len(dates)==2:
        t=t[t.exit_date.between(*map(pd.Timestamp,dates))]
    if query:
        t=t[t[["symbol","entry_reason","reason"]].apply(lambda col:col.str.contains(query,case=False,regex=False,na=False)).any(axis=1)]
    if t.empty:
        st.info("No completed trades match the filters.")
        return
    t=t.sort_values("exit_date",ascending=False)
    t["days"]=(t.exit_date-t.entry_date).dt.days
    t["entry_value"]=t.quantity*t.entry_price
    st.html(cards([("Matches",len(t),BLUE),("Net P&L",money(t.pnl.sum()),tone(t.pnl.sum())),
                  ("Win rate",f"{(t.pnl>0).mean():.1%}",WHITE),("Mean calendar days",f"{t.days.mean():.1f}",WHITE)],True))
    cols={"symbol":"Stock","entry_date":"Entry","exit_date":"Exit","quantity":"Qty","pnl":"Net P&L","days":"Days",
          "reason":"Exit reason","entry_price":"Entry ₹","exit_price":"Exit ₹","entry_value":"Entry value ₹","entry_reason":"Entry explanation"}
    display=t[list(cols)].rename(columns=cols)
    for key in ["Entry","Exit"]:
        display[key]=display[key].dt.strftime("%Y-%m-%d")
    st.dataframe(display.style.format({"Net P&L":money,"Entry ₹":"{:,.2f}","Exit ₹":"{:,.2f}","Entry value ₹":"{:,.2f}"}).map(
        lambda x:f"color:{tone(x)}",subset=["Net P&L"]),hide_index=True,width="stretch")
    i=st.selectbox("Inspect a completed trade",list(t.index),
        format_func=lambda v:f"{t.at[v,'symbol']} · {t.at[v,'entry_date']:%d %b %Y} → {t.at[v,'exit_date']:%d %b %Y}")
    r=t.loc[i]
    note(f"{int(r.quantity)} shares at {money(r.entry_price)}. Exit at {money(r.exit_price)} via {r.reason}. Net P&L {money(r.pnl)}.",tone(r.pnl))
    st.caption("Entry decision · saved raw scores and weighted contributions")
    signals=db.private(p,"signals")
    if not signals.empty:
        prior=signals[(signals.symbol==r.symbol)&(signals.date<r.entry_date)].sort_values("date")
        if not prior.empty and prior.iloc[-1].decision=="BUY":
            entry=prior.iloc[-1]
            st.write(f"{entry.date:%d %b %Y} · BUY {entry.score:+.1f}. {db.explain(entry,m)}")
    st.write(r.entry_reason)
    st.caption("Simulated fills only. Entry value excludes fees. Net P&L includes costs and dividend credits.")
    st.download_button("Export filtered journal",t.to_csv(index=False),f"quantedge-{p}.csv","text/csv")


def report(p,m):
    official=db.metrics("test")
    record=db.metadata()
    if official:
        note(f"Official holdout · {pct(official['net_return'])} net through 24 December 2026. The strategy lagged both benchmarks. The result was accepted without retuning.",RED)
    else:
        st.warning("Official metrics unavailable or inconsistent with completion metadata.")
    with st.container(border=True):
        section("Research record","Frozen v0.2.1")
        comparison()
        methodology()
    with st.container(border=True):
        section("Frozen configuration","Long only · five stocks")
        st.write(" · ".join(CFG["symbols"]))
        st.write(" · ".join(f"{NAMES[k]} {value:.0%}" for k,value in m["weights"].items()))
        st.write(f"BUY ≥ {m['buy']} · SELL ≤ {m['sell']} · {m['cost_per_side']:.2%} cost per side · 2 ATR stop · 1% risk · 20% allocation cap · 5% monthly and 10% portfolio loss triggers.")
        st.caption("The score combines EMA spread, RSI and return momentum, signed volume confirmation, ATR percentile and relative performance on declining Nifty days.")
    with st.container(border=True):
        section("Independent review & integrity","Recorded release checks")
        st.write("Claude identified holdout isolation, timestamp precision, queued exit reasons and benchmark limitations. Regression tests covered timezone-aware provider dates, altered history, risk exits, duplicate runs and incomplete output.")
        st.write("Dashboard release verification passed 35 local tests. The public copy passed 31 with four private-data skips. The original research release passed 27 local tests. The official audit verified nine manifest entries, six input hashes and four output hashes.")
        if official:
            st.caption(f"Local check passed for configuration and metrics hashes · {record['sessions']} sessions · completed {record['completed_utc'][:10]}")
            st.code(record["commit"],language=None)
        st.caption("The public distribution excludes vendor snapshots and daily ledgers. Release checks are historical records, not a new test run.")
    section("Limitations & disclosure")
    note("Unresolved Reliance corporate-action bias. Both development portfolios held Reliance across the July 2023 JFSL demerger. Vendor rebasing prevents reliable entitlement reconciliation. The direction and size of residual bias remain unknown.",GOLD)
    st.write("Fixed-universe selection and survivorship bias, correlated neighboring parameters, daily-bar fill uncertainty, simplified fees and ex-date dividend credits limit interpretation. The sample is small. Diagnostic ablations are not causal. The holdout is now observed and must not be reused for optimization.")
    st.write("AI disclosure · ChatGPT and Codex assisted development, reporting and tests. Claude provided independent review. The owner rejected unverifiable PEG data, an invented demerger credit and retuning after evaluation.")
    for name,title in [("FINAL_HOLDOUT_REPORT.md","Final research report"),("INDEPENDENT_AUDIT.md","Independent audit"),("AI_LOG.md","AI usage log")]:
        path=db.ROOT/name
        if path.is_file():
            st.download_button(title,path.read_bytes(),name,"text/markdown",icon=":material/download:")


PAGES=[
    ("Overview","space_dashboard",overview),("Market Scanner","radar",scanner),
    ("Stock Analysis","candlestick_chart",stock),("Risk Centre","shield",risk),
    ("Factor Laboratory","science",factors),("Backtesting Lab","query_stats",lab),
    ("Trade Journal","receipt_long",journal),("Research Report","description",report)]
LOGO="""<div class="qbrand"><i class="qmark" aria-hidden="true"></i>
<div>Quant<span>Edge</span></div></div><div class="qtag">Research-driven. Risk-aware. Explainable.</div>"""


def navigate(index):
    st.session_state.qe_page=index


def main():
    active=st.session_state.get("qe_page",0)
    title,_,render=PAGES[active]
    with st.sidebar:
        st.html(LOGO)
        options=[p for p in WINDOWS if db.metrics(p)]
        if not options:
            st.warning("No readable reports. Restore the published results directory.")
            return
        p=st.selectbox("Research period",options,format_func=WINDOWS.get,key="window")
        m=db.metrics(p)
        local=not db.public_only() and any(db.stamp(db.folder(p)/name) for name in ["signals.csv","equity.csv","trades.csv"])
        for i,(label,icon,_) in enumerate(PAGES):
            if i in (0,4):
                st.html(f'<div class="qmicro" style="padding:18px 10px 5px">{"Workspace" if i==0 else "Research"}</div>')
            st.button(label,icon=f":material/{icon}:",type="primary" if i==active else "secondary",
                      key=f"nav{i}",width="stretch",on_click=navigate,args=(i,))
        st.html(f'<div class="qside"><b>{"Local records" if local else "Public research mode"}</b><br>Strategy · v0.2.1 frozen<br>Cutoff · 24 Dec 2026</div>')
    start,end=map(pd.Timestamp,CFG[p])
    subtitle=f"{WINDOWS[p].split(' · ')[1]} &nbsp; / &nbsp; {start:%d %b %Y} – {end:%d %b %Y} &nbsp; / &nbsp; INR"
    if render in (lab,factors,report):
        subtitle="Cross-period research &nbsp; / &nbsp; Frozen v0.2.1 &nbsp; / &nbsp; Through 24 Dec 2026"
    st.html(f'<div class="qtop"><div><div class="qmobile"><i class="qmark"></i> QuantEdge</div><div class="qtitle">{title}</div><div class="qsub">{subtitle}</div></div><span class="qpill">Historical Simulation</span></div>')
    render(p,m)


# Explicit navigation suppresses automatic discovery of the legacy pages directory.
st.navigation([st.Page(main,title="QuantEdge",default=True)],position="hidden").run()
