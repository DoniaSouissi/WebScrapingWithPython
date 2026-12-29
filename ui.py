"""Visual design of the dashboard: styles, animated header, cards and chart theme."""
import streamlit as st

COLORS = ["#7c5cff", "#22d3ee", "#f472b6", "#34d399", "#fbbf24"]

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Space+Grotesk:wght@500;700&display=swap');
html, body, .stApp, input, button, textarea {font-family:'Inter',sans-serif;}
h1,h2,h3,.hero-title,.kpi-value {font-family:'Space Grotesk',sans-serif !important;}

/* animated aurora background */
.stApp {background:#070914;}
.stApp::before {content:""; position:fixed; inset:-20%; pointer-events:none;
  background:
   radial-gradient(circle at 20% 20%, rgba(124,92,255,.30), transparent 35%),
   radial-gradient(circle at 80% 15%, rgba(34,211,238,.20), transparent 32%),
   radial-gradient(circle at 60% 85%, rgba(244,114,182,.18), transparent 35%);
  animation:aurora 18s ease-in-out infinite alternate;}
@keyframes aurora {to {transform:translate3d(5%,4%,0) rotate(8deg) scale(1.08);}}

[data-testid="stHeader"] {background:transparent;}
[data-testid="stAppDeployButton"], [data-testid="stMainMenu"], [data-testid="stDecoration"], footer {display:none;}
.block-container {padding-top:2.2rem; max-width:1300px;}

/* glass surfaces */
[data-testid="stSidebar"] {background:rgba(17,20,42,.72); backdrop-filter:blur(22px);
  border-right:1px solid rgba(255,255,255,.08);}
.st-key-filters, [data-testid="stPlotlyChart"], [data-testid="stDataFrame"] {
  background:rgba(255,255,255,.045); border:1px solid rgba(255,255,255,.10); border-radius:20px;
  backdrop-filter:blur(16px); box-shadow:0 18px 45px rgba(0,0,0,.35);}
.st-key-filters {padding:1.1rem 1.3rem;}
[data-testid="stPlotlyChart"] {overflow:hidden; animation:rise .8s ease both;
  transition:transform .35s, border-color .35s, box-shadow .35s;}
[data-testid="stPlotlyChart"]:hover {transform:translateY(-5px); border-color:rgba(124,92,255,.55);
  box-shadow:0 24px 60px rgba(124,92,255,.25);}
@keyframes rise {from {opacity:0; transform:translateY(28px);} to {opacity:1; transform:none;}}

/* buttons */
.stButton button, .stDownloadButton button {border:0; border-radius:14px; color:#fff; font-weight:600;
  background:linear-gradient(110deg,#7c5cff,#22d3ee,#f472b6,#7c5cff); background-size:300% 100%;
  animation:shine 6s linear infinite; box-shadow:0 10px 28px rgba(124,92,255,.45);
  transition:transform .2s;}
.stButton button:hover, .stDownloadButton button:hover {transform:translateY(-3px) scale(1.02); color:#fff;}
@keyframes shine {to {background-position:300% 0;}}

/* hero */
.hero {position:relative; display:flex; align-items:center; justify-content:space-between; gap:2rem;
  padding:2.4rem 2.8rem; margin-bottom:1.4rem; border-radius:28px; overflow:hidden;
  background:linear-gradient(135deg,rgba(124,92,255,.20),rgba(34,211,238,.07));
  border:1px solid rgba(255,255,255,.12); backdrop-filter:blur(20px); animation:rise .7s ease both;}
.badge {display:inline-block; padding:5px 14px; border-radius:99px; font-size:.78rem;
  border:1px solid rgba(34,211,238,.45); color:#8beafa; letter-spacing:.04em;}
.hero-title {font-size:clamp(1.9rem,3.6vw,3.1rem); font-weight:700; line-height:1.12; margin:.8rem 0 .5rem;
  background:linear-gradient(100deg,#fff 20%,#b4a3ff,#67e8f9,#fff 80%); background-size:250% 100%;
  -webkit-background-clip:text; background-clip:text; color:transparent; animation:shine 9s linear infinite;}
.hero p {color:#aab0d6; margin:0; max-width:34rem;}

/* rotating 3D cube */
.scene {width:110px; height:110px; perspective:600px; margin-right:1.5rem; flex-shrink:0;}
.cube {width:100%; height:100%; position:relative; transform-style:preserve-3d; animation:spin 14s linear infinite;}
.cube i {position:absolute; inset:0; border-radius:16px; border:1px solid rgba(180,163,255,.75);
  background:linear-gradient(135deg,rgba(124,92,255,.30),rgba(34,211,238,.10));
  box-shadow:inset 0 0 30px rgba(124,92,255,.45);}
.cube i:nth-child(1){transform:translateZ(55px)} .cube i:nth-child(2){transform:rotateY(180deg) translateZ(55px)}
.cube i:nth-child(3){transform:rotateY(90deg) translateZ(55px)} .cube i:nth-child(4){transform:rotateY(-90deg) translateZ(55px)}
.cube i:nth-child(5){transform:rotateX(90deg) translateZ(55px)} .cube i:nth-child(6){transform:rotateX(-90deg) translateZ(55px)}
@keyframes spin {from{transform:rotateX(-20deg) rotateY(0)} to{transform:rotateX(340deg) rotateY(360deg)}}
@media (max-width:700px){.scene{display:none}}

/* KPI cards with counting numbers and 3D tilt */
@property --n {syntax:'<integer>'; initial-value:0; inherits:false;}
.kpis {display:grid; grid-template-columns:repeat(auto-fit,minmax(210px,1fr)); gap:18px; margin:1.2rem 0;
  perspective:900px;}
.kpi {padding:1.3rem 1.5rem; border-radius:22px; background:rgba(255,255,255,.055);
  border:1px solid rgba(255,255,255,.11); border-top:3px solid var(--accent); backdrop-filter:blur(16px);
  box-shadow:0 18px 40px rgba(0,0,0,.35); transition:transform .35s, box-shadow .35s; animation:rise .8s ease both;}
.kpi:hover {transform:rotateX(8deg) rotateY(-8deg) translateY(-6px); box-shadow:0 26px 55px var(--glow);}
.kpi-label {color:#9aa1cc; font-size:.85rem; text-transform:uppercase; letter-spacing:.08em;}
.kpi-value {font-size:2.3rem; font-weight:700; color:#fff;}
.count {animation:count 1.6s cubic-bezier(.2,.8,.2,1) forwards; counter-reset:n var(--n);}
.count::after {content:counter(n);}
@keyframes count {from{--n:0} to{--n:var(--to)}}

@media (prefers-reduced-motion:reduce) {*, *::before {animation-duration:.01s !important; animation-iteration-count:1 !important;}}
</style>
"""


def header():
    st.markdown(CSS, unsafe_allow_html=True)
    st.markdown(
        '<div class="hero"><div><span class="badge">● MARKET INTELLIGENCE</span>'
        '<div class="hero-title">Price Scope<br>Scrape. Analyse. Decide.</div>'
        '<p>Collect product listings from a website and turn them into an interactive price dashboard.</p></div>'
        '<div class="scene"><div class="cube"><i></i><i></i><i></i><i></i><i></i><i></i></div></div></div>',
        unsafe_allow_html=True)


def kpis(items):
    """items: list of (label, number). Numbers are shown as whole values."""
    cards = ""
    for (label, value), color in zip(items, COLORS):
        cards += (f'<div class="kpi" style="--accent:{color};--glow:{color}55">'
                  f'<div class="kpi-label">{label}</div>'
                  f'<div class="kpi-value"><span class="count" style="--to:{round(value)}"></span></div></div>')
    st.markdown(f'<div class="kpis">{cards}</div>', unsafe_allow_html=True)


def chart(figure, where=st, height=380):
    figure.update_layout(
        template="plotly_dark", height=height, colorway=COLORS,
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, sans-serif", color="#cdd2f5"),
        title_font=dict(family="Space Grotesk, sans-serif", size=17),
        margin=dict(l=20, r=20, t=60, b=20))
    where.plotly_chart(figure, theme=None)
