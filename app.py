import pandas as pd
import os
import streamlit as st
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import requests, json, warnings
from datetime import datetime
warnings.filterwarnings("ignore")

# ── Load survey dataset ──────────────────────────────────────────────────────
# Maps app country names → CSV country values (CSV has 10 countries)
SURVEY_COUNTRY_MAP = {
    "United States": "USA", "USA": "USA", "United States of America": "USA",
    "Australia": "Australia",
    "United Kingdom": "UK", "UK": "UK", "Britain": "UK", "England": "UK",
    "South Africa": "South Africa",
    "Canada": "Canada",
    "Germany": "Germany",
    "Brazil": "Brazil",
    "Japan": "Japan",
    "France": "France",
    "India": "India",
}

@st.cache_data
def load_survey_data():
    base = os.path.dirname(os.path.abspath(__file__))
    csv_name = "women_empowerment_normalized.csv"
    path = os.path.join(base, csv_name)
    if os.path.exists(path):
        return pd.read_csv(path)
    # fallback: scan folder
    for fname in os.listdir(base):
        if fname.endswith(".csv"):
            try:
                _df = pd.read_csv(os.path.join(base, fname))
                if "country" in _df.columns:
                    return _df
            except Exception:
                continue
    return pd.DataFrame()

df = load_survey_data()

st.set_page_config(page_title="EmpowerHer Analytics", page_icon="🌸",
                   layout="wide", initial_sidebar_state="collapsed")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&family=Merriweather:wght@700;900&display=swap');

/* ── Base — Dark Navy Study Mode ── */
html, body, [class*="css"] { font-family:"Inter",sans-serif; background:#0F1623 !important; color:#E2E8F0 !important; }
.stApp {
    background: #0F1623;
    background-image:
        radial-gradient(ellipse 80% 60% at 10% 0%,   rgba(56,189,248,0.07) 0%, transparent 60%),
        radial-gradient(ellipse 60% 50% at 90% 100%,  rgba(99,102,241,0.08) 0%, transparent 55%),
        radial-gradient(ellipse 50% 40% at 80% 10%,   rgba(139,92,246,0.05) 0%, transparent 50%),
        radial-gradient(ellipse 40% 35% at 20% 85%,   rgba(34,211,238,0.05) 0%, transparent 50%);
    min-height:100vh;
}
[data-testid="stAppViewContainer"] > * { position:relative; z-index:1; }
[data-testid="stHeader"] { background:rgba(15,22,35,0.92) !important; backdrop-filter:blur(14px); border-bottom:1px solid rgba(56,189,248,0.15); }
[data-testid="stSidebar"] { display:none !important; }

/* Streamlit widget overrides for light mode */
.stButton > button {
    background:linear-gradient(135deg,#38BDF8,#6366F1) !important;
    color:#0F1623 !important; border:none !important; border-radius:10px !important;
    font-weight:700 !important; font-size:.82rem !important;
    transition:all .2s !important;
}
.stButton > button:hover { transform:translateY(-1px); box-shadow:0 6px 22px rgba(56,189,248,.35) !important; }
.stSelectbox > div > div { background:rgba(30,41,59,0.95) !important; border:1.5px solid rgba(56,189,248,0.3) !important; border-radius:10px !important; color:#E2E8F0 !important; backdrop-filter:blur(8px); }
.stSpinner > div { color:#38BDF8 !important; }

/* ── Topbar ── */
.topbar {
    display:flex; align-items:center; justify-content:space-between;
    padding:1rem 2rem; margin-bottom:1.5rem;
    background:rgba(15,22,35,0.88); border-bottom:1.5px solid rgba(56,189,248,0.15);
    border-radius:0 0 20px 20px;
    box-shadow:0 4px 24px rgba(0,0,0,.40);
    backdrop-filter:blur(16px);
}
.logo { font-family:"Merriweather",serif; font-size:1.4rem; font-weight:900;
    background:linear-gradient(135deg,#38BDF8,#818CF8,#34D399);
    -webkit-background-clip:text; -webkit-text-fill-color:transparent; }
.tagline { font-size:.7rem; color:#94A3B8; letter-spacing:.15em; text-transform:uppercase; }

/* ── Hero ── */
.hero {
    text-align:center; padding:3rem 2rem 2rem;
    background:rgba(17,28,46,0.85); border-radius:20px; margin-bottom:1.5rem;
    border:1px solid rgba(56,189,248,0.15);
    box-shadow:0 8px 32px rgba(0,0,0,.35);
    backdrop-filter:blur(12px);
}
.hero-title {
    font-family:"Merriweather",serif; font-size:2.8rem; font-weight:900;
    background:linear-gradient(135deg,#38BDF8 0%,#818CF8 50%,#34D399 100%);
    -webkit-background-clip:text; -webkit-text-fill-color:transparent;
    line-height:1.25; margin-bottom:.8rem;
}
.hero-sub { font-size:.95rem; color:#94A3B8; max-width:600px; margin:0 auto 2rem; line-height:1.8; }

/* ── Story cards (global insights) ── */
.story-grid { display:flex; gap:1rem; flex-wrap:wrap; margin-bottom:2rem; }
.story-card {
    flex:1; min-width:220px;
    background:rgba(17,28,46,0.80);
    border:1.5px solid rgba(56,189,248,0.12);
    border-radius:16px; padding:1.4rem 1.6rem;
    border-top:4px solid;
    box-shadow:0 2px 14px rgba(0,0,0,.30);
    backdrop-filter:blur(10px);
    transition:transform .2s, box-shadow .2s;
}
.story-card:hover { transform:translateY(-2px); box-shadow:0 8px 28px rgba(56,189,248,.15); }
.story-card.purple { border-top-color:#7C3AED; }
.story-card.rose   { border-top-color:#E8426A; }
.story-card.gold   { border-top-color:#D97706; }
.story-card.teal   { border-top-color:#0D9488; }
.story-card.blue   { border-top-color:#3B82F6; }
.story-card.pink   { border-top-color:#EC4899; }
.story-num {
    font-family:"Merriweather",serif; font-size:2.2rem; font-weight:900; color:#E2E8F0;
    margin-bottom:.3rem;
}
.story-label { font-size:.68rem; color:#94A3B8; text-transform:uppercase; letter-spacing:.1em; margin-bottom:.5rem; }
.story-text  { font-size:.82rem; color:#94A3B8; line-height:1.65; }

/* ── Region cards ── */
.region-grid { display:flex; gap:1.2rem; flex-wrap:wrap; margin:1rem 0 2rem; }
.region-card {
    flex:1; min-width:280px;
    background:rgba(17,28,46,0.80);
    border:1.5px solid rgba(56,189,248,0.12);
    border-radius:20px; padding:1.6rem 1.8rem;
    cursor:pointer; transition:all .25s;
    position:relative; overflow:hidden;
    box-shadow:0 2px 14px rgba(0,0,0,.30);
    backdrop-filter:blur(10px);
}
.region-card:hover {
    background:rgba(23,40,66,0.95);
    border-color:rgba(56,189,248,0.35);
    transform:translateY(-3px);
    box-shadow:0 14px 36px rgba(56,189,248,.12);
}
.region-emoji { font-size:2rem; margin-bottom:.6rem; }
.region-name  {
    font-family:"Merriweather",serif; font-size:1.2rem; font-weight:900;
    color:#E2E8F0; margin-bottom:.3rem;
}
.region-tagline { font-size:.73rem; color:#94A3B8; margin-bottom:1rem; }
.region-stat  { display:flex; justify-content:space-between; margin-bottom:.3rem; }
.stat-key     { font-size:.72rem; color:#94A3B8; }
.stat-val     { font-size:.72rem; color:#CBD5E1; font-weight:600; }
.click-hint   {
    margin-top:1rem; font-size:.68rem;
    color:#6366F1; letter-spacing:.08em; text-transform:uppercase; font-weight:600;
}

/* ── Back button ── */
.back-btn {
    display:inline-flex; align-items:center; gap:.4rem;
    background:rgba(17,28,46,0.85); border:1.5px solid rgba(56,189,248,0.25);
    border-radius:20px; padding:.4rem 1rem; font-size:.78rem;
    color:#38BDF8; cursor:pointer; margin-bottom:1.5rem;
    text-decoration:none; font-weight:500;
    box-shadow:0 2px 8px rgba(124,58,237,.1);
    backdrop-filter:blur(8px);
    transition:all .2s;
}
.back-btn:hover { background:rgba(23,40,66,0.95); border-color:rgba(56,189,248,0.45); }

/* ── Region detail page ── */
.region-hero {
    padding:2rem 2.5rem; border-radius:20px; margin-bottom:1.5rem;
    position:relative; overflow:hidden;
    border:1.5px solid #E0E7FF;
    box-shadow:0 4px 20px rgba(79,70,229,.1);
}
.region-hero-title {
    font-family:"Merriweather",serif; font-size:2rem; font-weight:900;
    color:white; margin-bottom:.3rem;
}
.region-hero-sub { font-size:.85rem; color:#E2E8F0; }

/* ── Insight pill ── */
.chart-explain {
    background:rgba(23,40,66,0.80); border-radius:10px;
    padding:.6rem 1rem; margin-bottom:.5rem;
    font-size:.78rem; color:#94A3B8; line-height:1.65;
    border-left:3px solid #C7D2FE;
    border:1px solid rgba(56,189,248,0.15); border-left:3px solid #818CF8;
}
.chart-explain b { color:#E2E8F0; }
.insight {
    background:rgba(23,40,66,0.85); border-left:3px solid #38BDF8;
    border-radius:10px; padding:.8rem 1.1rem;
    font-size:.83rem; color:#BAE6FD; line-height:1.65;
    margin:.5rem 0 1rem;
    backdrop-filter:blur(6px);
}
.insight.good   { border-color:#059669; background:rgba(5,150,105,0.15); color:#6EE7B7; }
.insight.warn   { border-color:#D97706; background:rgba(217,119,6,0.15); color:#FCD34D; }
.insight.danger { border-color:#DC2626; background:rgba(220,38,38,0.15); color:#FCA5A5; }

/* ── Section title ── */
.sec { font-family:"Merriweather",serif; font-size:1.05rem; color:#E2E8F0; font-weight:700;
    margin:1.6rem 0 .6rem; display:flex; align-items:center; gap:.6rem; }
.sec::after { content:""; flex:1; height:2px;
    background:linear-gradient(90deg,#38BDF8,#818CF8,transparent); border-radius:2px; }

/* ── Metric row ── */
.mrow { display:flex; gap:.8rem; margin:.8rem 0 1.2rem; flex-wrap:wrap; }
.mtile {
    flex:1; min-width:130px;
    background:rgba(17,28,46,0.80); border-radius:12px;
    padding:.9rem 1.1rem; border-top:3px solid;
    border:1.5px solid rgba(56,189,248,0.12); border-top:3px solid;
    box-shadow:0 2px 10px rgba(0,0,0,.30);
    backdrop-filter:blur(8px);
}
.mnum { font-family:"Merriweather",serif; font-size:1.5rem; font-weight:900; color:#E2E8F0; }
.mlbl { font-size:.62rem; color:#94A3B8; text-transform:uppercase; letter-spacing:.08em; margin-top:.15rem; }

/* Plotly chart border */
.stPlotlyChart { border-radius:14px; overflow:hidden; border:1px solid rgba(56,189,248,0.15); box-shadow:0 2px 10px rgba(0,0,0,.20); }

/* ── Global Footer ── */
.app-footer {
    margin-top:3rem; padding:2rem 2rem 1.5rem;
    border-top:2px solid rgba(56,189,248,0.15);
    text-align:center; background:rgba(15,22,35,0.90);
    border-radius:16px; box-shadow:0 -4px 20px rgba(0,0,0,.40);
    backdrop-filter:blur(12px);
}
.footer-sources {
    display:flex; flex-wrap:wrap; gap:.5rem; justify-content:center; margin-bottom:1rem;
}
.footer-badge {
    background:rgba(23,40,66,0.80); border:1px solid rgba(56,189,248,0.25);
    border-radius:20px; padding:.25rem .75rem;
    font-size:.65rem; color:#38BDF8; letter-spacing:.05em; font-weight:500;
}
.footer-meta {
    font-size:.68rem; color:#94A3B8; line-height:2;
}

/* ── Back to top ── */
.back-to-top {
    position:fixed; bottom:1.5rem; right:1.5rem; z-index:9999;
    background:linear-gradient(135deg,#38BDF8,#6366F1); border:none;
    border-radius:50%; width:40px; height:40px;
    display:flex; align-items:center; justify-content:center;
    font-size:1rem; cursor:pointer; box-shadow:0 4px 20px rgba(56,189,248,.35);
    text-decoration:none; color:white;
    transition:all .2s;
}
.back-to-top:hover { transform:translateY(-2px); box-shadow:0 8px 24px rgba(124,58,237,.45); }

/* ── Breadcrumb ── */
.breadcrumb {
    display:flex; align-items:center; gap:.4rem; margin-bottom:1rem;
    font-size:.72rem; color:#94A3B8;
}
.breadcrumb a { color:#6366F1; text-decoration:none; font-weight:500; }
.breadcrumb a:hover { color:#4F46E5; text-decoration:underline; }
.breadcrumb-sep { color:#CBD5E1; }

/* ── Mobile responsive ── */
@media (max-width:768px) {
    .hero-title { font-size:2rem !important; }
    .hero-sub { font-size:.85rem !important; }
    .region-grid { flex-direction:column; }
    .region-card { min-width:unset !important; }
    .story-grid { flex-direction:column; }
    .story-card { min-width:unset !important; }
    .mrow { flex-direction:column; }
    .mtile { min-width:unset !important; }
    div[data-testid="column"] { min-width:100% !important; }
    .stDataFrame, .stTable { font-size:.7rem !important; overflow-x:auto; display:block; }
    .app-footer { padding:1.5rem 1rem 1rem; }
    .back-to-top { bottom:1rem; right:1rem; width:36px; height:36px; font-size:.85rem; }
}
@media (max-width:480px) {
    .hero-title { font-size:1.6rem !important; }
    .topbar { flex-direction:column; gap:.5rem; padding:.8rem 1rem; }
}

/* Hide default streamlit button styling from search selectbox label */
.stSelectbox label { display:none; }
</style>
""", unsafe_allow_html=True)

# ── Load data ──
import sys

# ══════════════════════════════════════════════════════════════════
# WORLD BANK LIVE API — fetch real-time women empowerment data
# Indicators fetched from World Bank; fallback to hardcoded 2023 data if offline
# ══════════════════════════════════════════════════════════════════

WB_BASE = "https://api.worldbank.org/v2"
WB_INDICATORS = {
    "labour":     "SL.TLF.CACT.FE.ZS",   # Female labour force participation %
    "parliament": "SG.GEN.PARL.ZS",       # Women in parliament %
    "literacy":   "SE.ADT.LITR.FE.ZS",    # Female adult literacy %
    "gdp":        "NY.GDP.PCAP.CD",        # GDP per capita USD
    "maternal":   "SH.STA.MMRT",          # Maternal mortality per 100k
    "life":       "SP.DYN.LE00.FE.IN",    # Female life expectancy
    "internet":   "IT.NET.USER.ZS",        # Internet users %
    "uni":        "SE.TER.ENRR.FE",       # Female tertiary enrollment %
}

# ISO2 → country name mapping
ISO2_NAME = {
    "ZA":"South Africa","NG":"Nigeria","KE":"Kenya","EG":"Egypt","ET":"Ethiopia",
    "RW":"Rwanda","GH":"Ghana","TZ":"Tanzania","MA":"Morocco","UG":"Uganda",
    "DZ":"Algeria","TN":"Tunisia","AO":"Angola","BJ":"Benin","BW":"Botswana",
    "BF":"Burkina Faso","BI":"Burundi","CM":"Cameroon","CV":"Cape Verde",
    "CF":"Central African Republic","TD":"Chad","KM":"Comoros","CD":"DR Congo",
    "CG":"Republic of the Congo","DJ":"Djibouti","GQ":"Equatorial Guinea","ER":"Eritrea",
    "SZ":"Eswatini","GA":"Gabon","GM":"Gambia","GN":"Guinea","GW":"Guinea-Bissau",
    "CI":"Ivory Coast","LS":"Lesotho","LR":"Liberia","LY":"Libya","MG":"Madagascar",
    "MW":"Malawi","ML":"Mali","MR":"Mauritania","MU":"Mauritius","MZ":"Mozambique",
    "NA":"Namibia","NE":"Niger","RE":"Reunion","ST":"Sao Tome and Principe","SN":"Senegal",
    "SC":"Seychelles","SL":"Sierra Leone","SO":"Somalia","SS":"South Sudan","SD":"Sudan",
    "TG":"Togo","ZM":"Zambia","ZW":"Zimbabwe",
    "IN":"India","CN":"China","JP":"Japan","BD":"Bangladesh","PK":"Pakistan",
    "PH":"Philippines","ID":"Indonesia","SA":"Saudi Arabia","VN":"Vietnam","KR":"South Korea",
    "TR":"Turkey","IL":"Israel","KH":"Cambodia","LK":"Sri Lanka","NP":"Nepal",
    "MM":"Myanmar","AF":"Afghanistan","IR":"Iran","AM":"Armenia","AZ":"Azerbaijan",
    "BH":"Bahrain","BT":"Bhutan","BN":"Brunei","CY":"Cyprus","GE":"Georgia",
    "IQ":"Iraq","JO":"Jordan","KZ":"Kazakhstan","KW":"Kuwait","KG":"Kyrgyzstan",
    "LA":"Laos","LB":"Lebanon","MY":"Malaysia","MV":"Maldives","MN":"Mongolia",
    "KP":"North Korea","OM":"Oman","PS":"Palestine","QA":"Qatar","RU":"Russia",
    "SG":"Singapore","SY":"Syria","TW":"Taiwan","TJ":"Tajikistan","TH":"Thailand",
    "TL":"Timor-Leste","TM":"Turkmenistan","AE":"United Arab Emirates","UZ":"Uzbekistan","YE":"Yemen",
    "DE":"Germany","FR":"France","GB":"United Kingdom","SE":"Sweden","NO":"Norway",
    "IS":"Iceland","FI":"Finland","PL":"Poland","ES":"Spain","IT":"Italy",
    "DK":"Denmark","NL":"Netherlands","PT":"Portugal","AL":"Albania","AT":"Austria",
    "BY":"Belarus","BE":"Belgium","BA":"Bosnia and Herzegovina","BG":"Bulgaria",
    "HR":"Croatia","CZ":"Czechia","EE":"Estonia","GR":"Greece","HU":"Hungary",
    "IE":"Ireland","LV":"Latvia","LT":"Lithuania","LU":"Luxembourg","MT":"Malta",
    "MD":"Moldova","ME":"Montenegro","RO":"Romania","RS":"Serbia","SK":"Slovakia",
    "SI":"Slovenia","CH":"Switzerland","UA":"Ukraine",
    "US":"United States","CA":"Canada","MX":"Mexico","CU":"Cuba","NI":"Nicaragua",
    "JM":"Jamaica","HT":"Haiti","DO":"Dominican Republic","AG":"Antigua and Barbuda",
    "BS":"Bahamas","BB":"Barbados","BZ":"Belize","CR":"Costa Rica","DM":"Dominica",
    "SV":"El Salvador","GD":"Grenada","GT":"Guatemala","HN":"Honduras","PA":"Panama",
    "KN":"Saint Kitts and Nevis","LC":"Saint Lucia","VC":"Saint Vincent and the Grenadines",
    "TT":"Trinidad and Tobago",
    "BR":"Brazil","AR":"Argentina","CO":"Colombia","CL":"Chile","BO":"Bolivia",
    "PE":"Peru","EC":"Ecuador","VE":"Venezuela","PY":"Paraguay","UY":"Uruguay",
    "GY":"Guyana","SR":"Suriname",
    "AU":"Australia","NZ":"New Zealand","FJ":"Fiji","PG":"Papua New Guinea",
    "WS":"Samoa","TO":"Tonga","KI":"Kiribati","MH":"Marshall Islands",
    "FM":"Micronesia","NR":"Nauru","PW":"Palau","SB":"Solomon Islands","TV":"Tuvalu","VU":"Vanuatu",
}
NAME_ISO2 = {v:k for k,v in ISO2_NAME.items()}

@st.cache_data(ttl=3600)
def fetch_wb_indicator(indicator_code, iso2_list):
    """Fetch one World Bank indicator for a list of countries. Returns {country_name: value}"""
    iso_str = ";".join(iso2_list)
    url = f"{WB_BASE}/country/{iso_str}/indicator/{indicator_code}?format=json&mrv=5&per_page=500"
    try:
        r = requests.get(url, timeout=10)
        if r.status_code != 200:
            return {}
        data = r.json()
        if len(data) < 2 or not data[1]:
            return {}
        result = {}
        for entry in data[1]:
            if entry.get("value") is None:
                continue
            iso2 = entry.get("countryiso3code","")[:2] or entry.get("country",{}).get("id","")
            name = ISO2_NAME.get(iso2) or ISO2_NAME.get(entry.get("country",{}).get("id",""))
            if name and name not in result:
                result[name] = round(float(entry["value"]), 2)
        return result
    except Exception:
        return {}

@st.cache_data(ttl=3600)
def fetch_all_live():
    """Fetch all indicators from World Bank for all countries. Returns nested dict."""
    all_iso = list(ISO2_NAME.keys())
    live = {}
    for key, code in WB_INDICATORS.items():
        live[key] = fetch_wb_indicator(code, all_iso)
    return live

def get_val(live_data, country, key, fallback=None):
    """Get live value, fallback to hardcoded if not available."""
    v = live_data.get(key, {}).get(country)
    if v is not None:
        return str(round(v, 1))
    if fallback and key in fallback:
        return fallback[key]
    return "N/A"

# ══════════════════════════════════════════════════════════════════
# ML — Simple linear regression for future predictions
# Uses historical trend (approximated from known data points)
# ══════════════════════════════════════════════════════════════════
def predict_future(current_val, indicator, years_ahead=10):
    """
    Predict future value using global trend rates per indicator.
    Returns dict: {year: predicted_value}
    """
    try:
        val = float(current_val)
    except (ValueError, TypeError):
        return {}

    # Annual improvement rates based on real global trends (WEF, World Bank)
    TREND_RATES = {
        "labour":     0.20,   # +0.2% per year (slow structural change)
        "parliament": 0.50,   # +0.5% per year (fastest growing indicator)
        "literacy":   0.30,   # +0.3% per year
        "internet":   1.50,   # +1.5% per year (fast in developing nations)
        "uni":        0.40,   # +0.4% per year
        "wef":        0.003,  # +0.003 score per year
        "maternal":  -3.00,   # -3 per year (declining = improving)
        "life":       0.15,   # +0.15 years per year
        "pay_gap":   -0.20,   # -0.2% per year (declining = improving)
    }

    rate = TREND_RATES.get(indicator, 0.0)
    current_year = 2024
    predictions = {}
    for y in range(1, years_ahead + 1):
        year = current_year + y
        predicted = val + (rate * y)
        # Clamp to valid ranges
        if indicator in ["labour", "parliament", "literacy", "internet", "uni"]:
            predicted = max(0, min(100, predicted))
        elif indicator == "wef":
            predicted = max(0, min(1, predicted))
        elif indicator == "maternal":
            predicted = max(0, predicted)
        elif indicator == "life":
            predicted = max(0, min(95, predicted))
        predictions[year] = round(predicted, 2)
    return predictions

def trend_insight(current, future_val, indicator, country):
    """Generate natural language insight about the trend."""
    try:
        curr = float(current)
        fut  = float(future_val)
        diff = fut - curr
    except:
        return ""

    label_map = {
        "labour": "female labour force participation",
        "parliament": "women in parliament",
        "literacy": "female literacy rate",
        "internet": "internet access",
        "uni": "female university enrollment",
        "maternal": "maternal mortality",
        "pay_gap": "gender pay gap",
        "life": "female life expectancy",
        "wef": "WEF gender equality score",
    }
    lbl = label_map.get(indicator, indicator)
    improving = diff > 0 if indicator not in ["maternal", "pay_gap"] else diff < 0

    if improving:
        return f"📈 By 2034, {country}'s {lbl} could reach **{fut:.1f}** — that's {abs(diff):.1f} points better than today."
    else:
        return f"⚠️ By 2034, {country}'s {lbl} could drop to **{fut:.1f}** — {abs(diff):.1f} points worse than today. Action is needed to turn this around."


# ══════════════════════════════════════════════════════════════
# REAL-WORLD COUNTRY DATA
# Sources: World Bank 2023, WEF GGI 2024, WHO, IPU Parline
# ══════════════════════════════════════════════════════════════
COUNTRY_DATA = {
    # ── AFRICA ──
    "South Africa":{"labour":"44.1","parliament":"46.4","literacy":"94.4","gdp":"$6,194","maternal":"127","life":"69.9","wef":"0.680","pay_gap":"17","internet":"68","uni":"68","insight":"South Africa leads Africa in female parliament (46.4%) but has the world's highest femicide rate — a woman is killed every 3 hours. The post-apartheid constitution guarantees gender equality yet deep economic inequality persists."},
    "Nigeria":{"labour":"48.0","parliament":"4.3","literacy":"79.0","gdp":"$2,184","maternal":"1047","life":"55.5","wef":"0.631","pay_gap":"23","internet":"43","uni":"18","insight":"One of the world's highest maternal mortality rates (1,047/100k). Only 4.3% women in parliament. Female literacy drops to under 40% in northern states due to early marriage. The north-south divide is stark."},
    "Kenya":{"labour":"72.4","parliament":"22.9","literacy":"81.5","gdp":"$1,838","maternal":"355","life":"68.1","wef":"0.676","pay_gap":"21","internet":"29","uni":"11","insight":"Kenya's 2010 constitution mandates no gender exceed 2/3 of elective posts. M-Pesa mobile money dramatically improved rural women's financial access and economic independence."},
    "Egypt":{"labour":"15.3","parliament":"27.7","literacy":"73.9","gdp":"$3,699","maternal":"17","life":"73.3","wef":"0.614","pay_gap":"34","internet":"72","uni":"45","insight":"One of the lowest female labour force participation rates in Africa (15.3%). Cultural norms restrict economic participation. Pay gap of 34% is among Africa's widest. Maternal care is relatively good."},
    "Ethiopia":{"labour":"76.6","parliament":"38.8","literacy":"51.8","gdp":"$925","maternal":"401","life":"67.2","wef":"0.672","pay_gap":"19","internet":"22","uni":"9","insight":"PM Abiy Ahmed appointed 50% female cabinet in 2018. High labour participation (76.6%) but mostly subsistence farming. Female literacy at 51.8% is critically low — improving but a major challenge."},
    "Rwanda":{"labour":"83.6","parliament":"61.3","literacy":"73.2","gdp":"$822","maternal":"259","life":"70.5","wef":"0.796","pay_gap":"7","internet":"30","uni":"8","insight":"#5 globally in gender equality and #1 in women in parliament (61.3%). After 1994, women rebuilt the nation and gained unprecedented political power. Pay gap just 7%. A global transformation model."},
    "Ghana":{"labour":"68.8","parliament":"14.5","literacy":"80.0","gdp":"$2,363","maternal":"263","life":"66.3","wef":"0.671","pay_gap":"20","internet":"53","uni":"19","insight":"High female labour participation (68.8%) largely in informal trade. Only 14.5% women in parliament despite strong civil society advocacy. National Gender Policy targets 40% female representation by 2030."},
    "Tanzania":{"labour":"80.5","parliament":"36.9","literacy":"76.7","gdp":"$1,136","maternal":"238","life":"68.0","wef":"0.683","pay_gap":"16","internet":"25","uni":"7","insight":"Highest female labour participation in Africa (80.5%), mostly smallholder farming. Women produce over 80% of Tanzania's food. 37% women in parliament backed by a robust quota system."},
    "Morocco":{"labour":"19.1","parliament":"24.3","literacy":"65.3","gdp":"$3,794","maternal":"70","life":"77.3","wef":"0.601","pay_gap":"26","internet":"88","uni":"39","insight":"The 2004 Family Code gave women landmark rights in marriage and divorce — a North African milestone. But female labour participation remains very low at 19.1% due to persistent cultural barriers."},
    "Uganda":{"labour":"71.4","parliament":"34.3","literacy":"73.0","gdp":"$883","maternal":"284","life":"69.4","wef":"0.682","pay_gap":"18","internet":"26","uni":"11","insight":"Mandates 33% minimum women in parliament via reservation system. Among the world's highest teen pregnancy rates (25%), severely limiting girls' education completion rates."},
    "Algeria":{"labour":"17.0","parliament":"7.0","literacy":"75.4","gdp":"$4,160","maternal":"112","life":"77.6","wef":"0.620","pay_gap":"30","internet":"71","uni":"50","insight":"Algeria has one of the lowest female labour force participation rates globally (17%). Women make up 50% of university students but only 17% of workers — a sharp education-to-employment gap persists."},
    "Tunisia":{"labour":"25.6","parliament":"24.0","literacy":"79.0","gdp":"$3,807","maternal":"40","life":"78.0","wef":"0.632","pay_gap":"24","internet":"63","uni":"49","insight":"Tunisia's 2014 constitution is among the most progressive in the Arab world on gender equality. Female university enrollment exceeds men (49%), but labour participation remains low at 25.6%."},
    # ── ASIA ──
    "India":{"labour":"32.8","parliament":"15.1","literacy":"70.3","gdp":"$2,389","maternal":"103","life":"71.8","wef":"0.641","pay_gap":"32","internet":"43","uni":"30","insight":"Women's Reservation Bill (2023) promises 33% parliament seats for women. Ranks 127/146 globally. Female literacy trails men by 18 points. Labour participation rebounded to 32.8% after falling to 25% in 2018."},
    "China":{"labour":"60.5","parliament":"24.9","literacy":"97.3","gdp":"$12,541","maternal":"23","life":"80.5","wef":"0.678","pay_gap":"22","internet":"73","uni":"58","insight":"Female university enrollment now exceeds men (58%). Women earn 78 cents per male dollar. The one-child policy created a severe gender imbalance at birth — 118 boys per 100 girls."},
    "Japan":{"labour":"53.5","parliament":"10.1","literacy":"99.0","gdp":"$33,815","maternal":"3","life":"87.9","wef":"0.647","pay_gap":"22","internet":"90","uni":"55","insight":"World's highest female life expectancy (87.9 yrs) and near-zero maternal mortality. Yet only 10% of parliament are women — lowest in the G7. Ranked 125/146 globally. 'Womenomics' policy is slowly working."},
    "Bangladesh":{"labour":"38.8","parliament":"21.0","literacy":"74.7","gdp":"$2,688","maternal":"123","life":"75.6","wef":"0.718","pay_gap":"14","internet":"39","uni":"44","insight":"Ranks #99 globally — punching above its weight. Garment industry employs 4M+ women (80% of workforce). Two women served as PM for 30+ combined years. Maternal mortality fell 70% since 2000."},
    "Pakistan":{"labour":"22.6","parliament":"20.4","literacy":"48.0","gdp":"$1,505","maternal":"154","life":"68.1","wef":"0.577","pay_gap":"36","internet":"35","uni":"17","insight":"Ranks 142/146 globally. Only 48% of women are literate — a 26-point gap behind men. Child marriage remains common in rural areas. Pay gap of 36% is among the world's highest."},
    "Philippines":{"labour":"50.6","parliament":"28.6","literacy":"91.6","gdp":"$3,623","maternal":"78","life":"73.7","wef":"0.791","pay_gap":"3","internet":"67","uni":"73","insight":"#16 globally — best in Asia. Pay gap just 3%. Women outnumber men in universities (73%). Two female presidents. Magna Carta of Women (2009) is one of the world's strongest gender equality laws."},
    "Indonesia":{"labour":"52.4","parliament":"21.9","literacy":"94.6","gdp":"$4,941","maternal":"173","life":"73.7","wef":"0.697","pay_gap":"19","internet":"62","uni":"40","insight":"Mandates 30% female electoral candidates, resulting in 21.9% women in parliament. Maternal mortality (173/100k) remains a challenge in remote islands. Islam plays a complex and varying role by region."},
    "Saudi Arabia":{"labour":"33.0","parliament":"19.9","literacy":"96.5","gdp":"$23,185","maternal":"16","life":"78.6","wef":"0.602","pay_gap":"29","internet":"98","uni":"68","insight":"Vision 2030: driving allowed (2018), female labour rose from 17% to 33% in 5 years. Internet access at 98% is among the world's highest. But the guardianship system still limits full autonomy."},
    "Vietnam":{"labour":"69.5","parliament":"30.3","literacy":"95.8","gdp":"$4,163","maternal":"46","life":"78.0","wef":"0.705","pay_gap":"13","internet":"73","uni":"38","insight":"Ranks 72/146. Female labour participation (69.5%) is among the highest in Asia. Maternal mortality fell 80% since 1990. Pay gap of 13% is modest by regional standards."},
    "South Korea":{"labour":"53.4","parliament":"19.1","literacy":"99.0","gdp":"$32,423","maternal":"11","life":"86.6","wef":"0.680","pay_gap":"31","internet":"96","uni":"72","insight":"Highest gender pay gap among OECD countries at 31%. Despite near-universal literacy and 72% university enrollment, a sharp motherhood penalty drops women from the workforce. Ranks 105/146 globally."},
    "Turkey":{"labour":"34.5","parliament":"17.6","literacy":"96.7","gdp":"$10,674","maternal":"17","life":"80.7","wef":"0.635","pay_gap":"26","internet":"82","uni":"59","insight":"Ranks 129/146. Withdrew from Istanbul Convention (protecting women from violence) in 2021 — sparking mass protests. Female labour participation at 34.5% is far below the OECD average."},
    "Israel":{"labour":"61.0","parliament":"26.7","literacy":"99.0","gdp":"$52,131","maternal":"3","life":"85.0","wef":"0.740","pay_gap":"22","internet":"90","uni":"65","insight":"Women serve in the military (IDF) including combat roles. Female labour participation at 61% and university enrollment at 65% are strong. Maternal mortality very low at 3/100k."},
    "Cambodia":{"labour":"78.8","parliament":"19.5","literacy":"85.1","gdp":"$1,787","maternal":"154","life":"72.3","wef":"0.681","pay_gap":"17","internet":"52","uni":"16","insight":"Cambodia has one of Southeast Asia's highest female labour force participation rates (78.8%), driven by garment manufacturing. But university enrollment for women remains low at 16%. Maternal mortality is improving but at 154/100k needs attention."},
    "Sri Lanka":{"labour":"33.3","parliament":"5.3","literacy":"93.6","gdp":"$3,820","maternal":"29","life":"79.6","wef":"0.673","pay_gap":"15","internet":"54","uni":"62","insight":"Sri Lanka has very low maternal mortality (29/100k) and high female literacy (93.6%), but only 5.3% women in parliament — one of Asia's lowest. Economic crisis has disproportionately impacted women's employment."},
    "Nepal":{"labour":"79.8","parliament":"33.5","literacy":"67.3","gdp":"$1,207","maternal":"151","life":"72.0","wef":"0.694","pay_gap":"20","internet":"40","uni":"18","insight":"Nepal mandates 33% women in parliament — a strong constitutional guarantee. Female labour participation is very high (79.8%) largely in agriculture. Female literacy at 67.3% still lags men significantly."},
    "Myanmar":{"labour":"47.3","parliament":"11.3","literacy":"89.2","gdp":"$1,210","maternal":"250","life":"68.9","wef":"0.655","pay_gap":"22","internet":"39","uni":"27","insight":"Myanmar's 2021 military coup has severely set back gender gains. Women in parliament fell from 16% to 11% under military rule. Maternal mortality at 250/100k reflects deteriorating healthcare access."},
    "Afghanistan":{"labour":"22.1","parliament":"0.0","literacy":"37.0","gdp":"$363","maternal":"620","life":"62.1","wef":"0.405","pay_gap":"45","internet":"18","uni":"4","insight":"Afghanistan under Taliban rule (2021-) has essentially eliminated women's rights: girls banned from secondary school and university, women banned from most employment. WEF score of 0.405 is the world's lowest. A humanitarian catastrophe for women."},
    "Iran":{"labour":"17.1","parliament":"5.6","literacy":"88.7","gdp":"$4,600","maternal":"16","life":"77.9","wef":"0.575","pay_gap":"36","internet":"79","uni":"55","insight":"Iran ranks 143/146 globally. 2022 protests ('Woman, Life, Freedom') erupted after Mahsa Amini was killed by morality police. Only 17.1% female labour force participation despite 55% female university enrollment — a massive untapped potential."},
    # ── EUROPE ──
    "Armenia":{"labour":"47.2","parliament":"26.5","literacy":"99.7","gdp":"$6,024","maternal":"27","life":"78.4","wef":"0.726","pay_gap":"24","internet":"79","uni":"55","insight":"Armenia ranks 83/146 globally. Female labour participation at 47.2% is moderate. Women make up 55% of university students. The Velvet Revolution (2018) brought more women into public life — 26.5% women in parliament is above regional average."},
    "Azerbaijan":{"labour":"65.1","parliament":"17.3","literacy":"99.8","gdp":"$7,509","maternal":"41","life":"76.4","wef":"0.677","pay_gap":"39","internet":"85","uni":"53","insight":"Azerbaijan has high female labour participation (65.1%) but one of the widest pay gaps in the region (39%). Only 17.3% women in parliament. Strong literacy and internet access contrast with limited political representation."},
    "Bahrain":{"labour":"35.3","parliament":"15.0","literacy":"98.2","gdp":"$26,563","maternal":"14","life":"78.8","wef":"0.636","pay_gap":"28","internet":"99","uni":"61","insight":"Bahrain has the highest female university enrollment in the Gulf (61%) with women outnumbering men in higher education. But female labour participation remains low at 35.3% and parliament representation at 15% lags behind. Maternal mortality is very low at 14/100k."},
    "Bhutan":{"labour":"57.7","parliament":"15.3","literacy":"77.6","gdp":"$3,318","maternal":"60","life":"73.4","wef":"0.681","pay_gap":"18","internet":"72","uni":"24","insight":"Bhutan's Gross National Happiness philosophy includes gender equity as a core value. Female labour participation (57.7%) is strong. But female literacy at 77.6% still lags men by 10 points, and only 15.3% women serve in parliament."},
    "Brunei":{"labour":"56.8","parliament":"9.1","literacy":"97.2","gdp":"$31,086","maternal":"31","life":"78.2","wef":"0.660","pay_gap":"11","internet":"96","uni":"72","insight":"Brunei has near-equal pay (11% gap) and high female university enrollment (72%). However, only 9.1% of parliament are women in this absolute monarchy. High oil wealth means strong public services including healthcare — maternal mortality is 31/100k."},
    "Cyprus":{"labour":"60.1","parliament":"19.6","literacy":"99.0","gdp":"$32,415","maternal":"5","life":"84.3","wef":"0.731","pay_gap":"13","internet":"92","uni":"63","insight":"Cyprus ranks 51/146 globally. Strong female labour participation (60.1%), very low maternal mortality (5/100k) and high literacy. But only 19.6% women in parliament despite the EU context. The ongoing division of the island creates different gender realities in the north and south."},
    "Georgia":{"labour":"57.4","parliament":"19.0","literacy":"99.7","gdp":"$6,883","maternal":"28","life":"78.8","wef":"0.726","pay_gap":"36","internet":"79","uni":"58","insight":"Georgia has strong female literacy (99.7%) and university enrollment (58%) but one of the region's widest pay gaps at 36%. The traditional patriarchal culture limits women's economic voice despite legal equality. Only 19% of parliament are women."},
    "Hong Kong":{"labour":"53.8","parliament":"17.5","literacy":"97.9","gdp":"$49,800","maternal":"2","life":"87.9","wef":"0.714","pay_gap":"21","internet":"93","uni":"64","insight":"Hong Kong has the world's joint-highest female life expectancy (87.9 yrs) alongside Japan. Very low maternal mortality (2/100k). Strong female labour participation and education. Political representation has become increasingly constrained under the new governance framework."},
    "Iraq":{"labour":"11.5","parliament":"29.0","literacy":"74.6","gdp":"$6,726","maternal":"76","life":"72.9","wef":"0.534","pay_gap":"38","internet":"75","uni":"28","insight":"Iraq ranks 144/146 globally — near the bottom. Female labour force participation at just 11.5% is one of the world's lowest. Yet 29% women in parliament is due to a reserved-seats quota. Decades of conflict have severely damaged women's economic and social participation."},
    "Jordan":{"labour":"14.0","parliament":"20.0","literacy":"95.6","gdp":"$4,311","maternal":"46","life":"76.7","wef":"0.604","pay_gap":"30","internet":"83","uni":"52","insight":"Jordan has one of the world's lowest female labour force participation rates (14%) despite 95.6% female literacy and 52% university enrollment — a massive education-to-employment gap. The gap is driven by cultural norms and limited childcare. Reserved seats give women 20% of parliament."},
    "Kazakhstan":{"labour":"65.6","parliament":"27.1","literacy":"99.8","gdp":"$12,307","maternal":"14","life":"76.6","wef":"0.722","pay_gap":"27","internet":"90","uni":"67","insight":"Kazakhstan has strong female labour participation (65.6%), very high literacy (99.8%), and low maternal mortality (14/100k). Women make up 67% of university students. Pay gap of 27% and traditional gender roles in leadership still constrain full equality."},
    "Kuwait":{"labour":"50.0","parliament":"3.5","literacy":"98.1","gdp":"$30,025","maternal":"7","life":"79.2","wef":"0.626","pay_gap":"22","internet":"99","uni":"73","insight":"Kuwait gave women the right to vote and stand for election only in 2005. Despite high oil wealth and 73% female university enrollment, only 3.5% of parliament are women. Female labour participation at 50% is high for the Gulf region."},
    "Kyrgyzstan":{"labour":"54.0","parliament":"19.2","literacy":"99.5","gdp":"$1,761","maternal":"60","life":"75.2","wef":"0.697","pay_gap":"27","internet":"77","uni":"58","insight":"Kyrgyzstan has high female literacy (99.5%) and labour participation (54%). But it is notorious for 'bride kidnapping' — a practice that persists despite being illegal, severely limiting women's autonomy. Maternal mortality at 60/100k needs continued reduction."},
    "Laos":{"labour":"77.4","parliament":"21.7","literacy":"84.7","gdp":"$2,639","maternal":"185","life":"68.7","wef":"0.675","pay_gap":"14","internet":"43","uni":"19","insight":"Laos has very high female labour force participation (77.4%) largely in agriculture and informal markets. However, maternal mortality at 185/100k remains very high. Female literacy at 84.7% still trails men. The pay gap of 14% is relatively low, partly due to compressed wage scales."},
    "Lebanon":{"labour":"22.7","parliament":"6.3","literacy":"94.0","gdp":"$4,150","maternal":"29","life":"80.2","wef":"0.596","pay_gap":"30","internet":"78","uni":"56","insight":"Lebanon ranks 145/146 globally in gender equality — second-lowest in the world. Only 6.3% women in parliament and 22.7% female labour participation despite 56% female university enrollment. The ongoing economic crisis has disproportionately impacted women's employment. Sectarian political system excludes women."},
    "Macau":{"labour":"63.3","parliament":"9.1","literacy":"96.5","gdp":"$43,900","maternal":"3","life":"84.6","wef":"0.698","pay_gap":"18","internet":"96","uni":"55","insight":"Macau's gaming economy employs many women (63.3% labour participation) but political representation is very low at 9.1%. Very low maternal mortality (3/100k) and high life expectancy (84.6 yrs) reflect excellent healthcare. High internet access at 96%."},
    "Malaysia":{"labour":"55.5","parliament":"14.3","literacy":"95.0","gdp":"$12,561","maternal":"25","life":"77.6","wef":"0.683","pay_gap":"16","internet":"89","uni":"52","insight":"Malaysia ranks 102/146. Female labour participation (55.5%) is growing and the pay gap (16%) is moderate. But only 14.3% of parliament are women — well below the 30% target. The government launched a 30% Women on Corporate Boards initiative in 2011 with mixed results."},
    "Maldives":{"labour":"43.5","parliament":"4.6","literacy":"99.3","gdp":"$10,956","maternal":"57","life":"80.0","wef":"0.674","pay_gap":"15","internet":"80","uni":"33","insight":"Maldives has very high female literacy (99.3%) and moderate GDP. But only 4.6% of parliament are women — one of the world's lowest. The conservative Islamic framework limits women's public roles. Climate change is an existential threat that disproportionately affects women as primary caregivers."},
    "Mongolia":{"labour":"57.6","parliament":"17.1","literacy":"98.7","gdp":"$4,749","maternal":"39","life":"74.1","wef":"0.717","pay_gap":"14","internet":"79","uni":"58","insight":"Mongolia has high female literacy (98.7%) and women make up 58% of university students. But only 17.1% women in parliament and traditional nomadic culture shapes gender roles. The pay gap of 14% is modest. Maternal mortality improved dramatically from 178 to 39/100k since 2000."},
    "North Korea":{"labour":"72.0","parliament":"17.6","literacy":"99.0","gdp":"$1,700","maternal":"89","life":"74.8","wef":"0.531","pay_gap":"40","internet":"0","uni":"N/A","insight":"North Korea is one of the most closed countries globally — data is extremely limited and state-reported figures are unreliable. Women are formally equal under the constitution but face extreme restrictions. Internet access is essentially 0% for ordinary citizens. WEF score reflects limited verifiable data."},
    "Oman":{"labour":"30.4","parliament":"2.3","literacy":"95.8","gdp":"$19,509","maternal":"17","life":"78.0","wef":"0.603","pay_gap":"26","internet":"96","uni":"57","insight":"Oman has made significant strides in women's education — 57% university enrollment — but translating this into employment (30.4%) and political representation (2.3%) remains the challenge. Vision 2040 includes specific gender equity targets. Maternal mortality is low at 17/100k."},
    "Palestine":{"labour":"18.0","parliament":"0.0","literacy":"98.1","gdp":"$3,789","maternal":"27","life":"75.5","wef":"0.565","pay_gap":"32","internet":"70","uni":"59","insight":"Palestinian women face compounded challenges — occupation, conflict, and conservative gender norms. Only 18% female labour participation despite 98.1% literacy and 59% university enrollment. Political representation has essentially collapsed. Conflict disrupts healthcare, education, and economic opportunity."},
    "Qatar":{"labour":"58.8","parliament":"4.4","literacy":"99.4","gdp":"$61,276","maternal":"8","life":"80.5","wef":"0.602","pay_gap":"15","internet":"100","uni":"78","insight":"Qatar has the world's highest GDP per capita in this dataset ($61,276) and 100% internet access. Women make up 78% of university students. But only 4.4% women in parliament in this monarchy. The kafala migrant labour system disproportionately affects female domestic workers."},
    "Russia":{"labour":"57.4","parliament":"16.8","literacy":"99.7","gdp":"$12,195","maternal":"17","life":"78.3","wef":"0.694","pay_gap":"37","internet":"89","uni":"67","insight":"Russia has high female education (67% university) and low maternal mortality (17/100k). But the pay gap of 37% is one of Europe's highest and only 16.8% of parliament are women. The ongoing war in Ukraine has increased domestic violence and economic hardship for women in both countries."},
    "Singapore":{"labour":"62.5","parliament":"29.8","literacy":"97.0","gdp":"$65,641","maternal":"2","life":"87.1","wef":"0.736","pay_gap":"14","internet":"96","uni":"64","insight":"Singapore has the world's second-lowest maternal mortality (2/100k) alongside Iceland. Very high GDP ($65,641) and female labour participation (62.5%). 29.8% women in parliament and pay gap of 14% are improving. Singapore's meritocratic system has benefited women in professional roles."},
    "Syria":{"labour":"12.8","parliament":"12.4","literacy":"84.0","gdp":"$533","maternal":"31","life":"69.6","wef":"0.564","pay_gap":"35","internet":"36","uni":"22","insight":"Syria's 13-year civil war has devastated women's lives — GDP collapsed from $5,000 to $533, female labour participation fell to 12.8%, and millions are displaced. Despite this, 84% female literacy reflects pre-war education investment. Rebuilding will require gender-sensitive reconstruction."},
    "Taiwan":{"labour":"51.5","parliament":"42.2","literacy":"99.0","gdp":"$32,756","maternal":"3","life":"84.2","wef":"0.742","pay_gap":"15","internet":"94","uni":"70","insight":"Taiwan ranks 38/146 globally. An impressive 42.2% of parliament are women — among Asia's highest. President Tsai Ing-wen (2016-2024) was Taiwan's first female president. Pay gap of 15% and very low maternal mortality (3/100k). Gender equality is actively promoted in policy."},
    "Tajikistan":{"labour":"40.0","parliament":"24.0","literacy":"99.7","gdp":"$1,144","maternal":"17","life":"72.5","wef":"0.686","pay_gap":"25","internet":"40","uni":"31","insight":"Tajikistan is Central Asia's poorest country (GDP $1,144) yet maintains very high female literacy (99.7%). Female labour participation at 40% is low partly due to high male labour migration. Early marriage remains common. Maternal mortality is surprisingly low at 17/100k given the GDP level."},
    "Thailand":{"labour":"60.2","parliament":"18.5","literacy":"93.1","gdp":"$7,233","maternal":"37","life":"80.9","wef":"0.709","pay_gap":"14","internet":"77","uni":"50","insight":"Thailand ranks 65/146 globally. Strong female labour participation (60.2%) and low pay gap (14%). But only 18.5% women in parliament — improving slowly. Buddhism's gender hierarchy and military influence limit women's political advancement. Female life expectancy of 80.9 yrs is among Southeast Asia's highest."},
    "Timor-Leste":{"labour":"25.4","parliament":"36.0","literacy":"68.1","gdp":"$2,017","maternal":"204","life":"69.5","wef":"0.679","pay_gap":"20","internet":"30","uni":"18","insight":"Timor-Leste (East Timor) has a striking contrast: 36% women in parliament (due to electoral quotas after independence) but only 25.4% female labour participation and 68.1% female literacy. Maternal mortality at 204/100k is among Southeast Asia's highest, reflecting healthcare challenges."},
    "Turkmenistan":{"labour":"44.8","parliament":"25.0","literacy":"99.7","gdp":"$9,109","maternal":"5","life":"73.4","wef":"0.644","pay_gap":"30","internet":"35","uni":"N/A","insight":"Turkmenistan is a highly authoritarian state with extremely limited independent data. The official maternal mortality figure (5/100k) is considered suspect by international observers. Female literacy is high (99.7%) from the Soviet era. The state tightly controls women's dress and movement."},
    "United Arab Emirates":{"labour":"52.0","parliament":"50.0","literacy":"97.4","gdp":"$43,103","maternal":"3","life":"78.5","wef":"0.651","pay_gap":"14","internet":"99","uni":"80","insight":"UAE has appointed 50% women to its Federal National Council (parliament). Women make up 80% of university students. Maternal mortality is very low (3/100k). But the WEF score (0.651) reflects limited political freedom and the kafala system's impact on migrant women workers."},
    "Uzbekistan":{"labour":"38.3","parliament":"24.0","literacy":"99.9","gdp":"$2,255","maternal":"29","life":"74.9","wef":"0.649","pay_gap":"33","internet":"75","uni":"29","insight":"Uzbekistan has near-universal female literacy (99.9%) from the Soviet era but low university enrollment (29%) and female labour participation (38.3%). President Mirziyoyev's reforms have improved some women's rights. Maternal mortality fell dramatically from 53 to 29/100k since 2010."},
    "Yemen":{"labour":"6.1","parliament":"0.4","literacy":"54.9","gdp":"$662","maternal":"164","life":"67.0","wef":"0.494","pay_gap":"50","internet":"27","uni":"11","insight":"Yemen ranks #146 globally — the world's lowest gender equality score (0.494). The ongoing civil war (since 2015) has created a humanitarian catastrophe: female labour participation collapsed to 6.1%, 0.4% women in parliament, and 54.9% female literacy. Maternal mortality at 164/100k is among the world's highest. An estimated 10M women face acute food insecurity."},
    "Germany":{"labour":"55.6","parliament":"35.1","literacy":"99.0","gdp":"$48,637","maternal":"3","life":"83.6","wef":"0.815","pay_gap":"18","internet":"91","uni":"54","insight":"Angela Merkel served as Chancellor for 16 years (2005-2021). Gender Equality Act mandates 30% women on supervisory boards. Pay gap of 18% is the highest in Western Europe — driven by part-time work patterns."},
    "France":{"labour":"50.2","parliament":"37.3","literacy":"99.0","gdp":"$42,399","maternal":"8","life":"85.7","wef":"0.807","pay_gap":"16","internet":"88","uni":"60","insight":"Parity law requires alternating male-female candidates on electoral lists. Highest female life expectancy in Europe (85.7 yrs). French women take the most maternity leave in the EU."},
    "United Kingdom":{"labour":"57.5","parliament":"35.0","literacy":"99.0","gdp":"$46,125","maternal":"9","life":"83.1","wef":"0.792","pay_gap":"15","internet":"97","uni":"57","insight":"Gender pay gap reporting is mandatory for companies with 250+ employees. Scotland's parliament is 45% female MSPs. Women hold 40% of FTSE 100 board positions."},
    "Sweden":{"labour":"60.6","parliament":"46.4","literacy":"99.0","gdp":"$55,427","maternal":"4","life":"84.7","wef":"0.815","pay_gap":"7","internet":"96","uni":"65","insight":"Pioneered gender-neutral parental leave in 1974 — both parents get 480 days. Pay gap just 7%. The 'daddy quota' encourages fathers to share childcare equally. Ranks 5th globally."},
    "Norway":{"labour":"61.1","parliament":"45.4","literacy":"99.0","gdp":"$101,103","maternal":"2","life":"84.9","wef":"0.879","pay_gap":"6","internet":"99","uni":"64","insight":"Ranks 2nd globally. First country to mandate 40% female board representation (2003). Pay gap just 6%. Sovereign wealth fund divests from companies with poor gender practices."},
    "Iceland":{"labour":"71.2","parliament":"47.6","literacy":"99.0","gdp":"$59,261","maternal":"3","life":"84.9","wef":"0.935","pay_gap":"5","internet":"99","uni":"73","insight":"#1 globally for 14 consecutive years. Equal Pay Law (2018) requires companies to prove equal pay. In 1975, 90% of Icelandic women went on strike — freezing the country for one day."},
    "Finland":{"labour":"57.0","parliament":"46.0","literacy":"99.0","gdp":"$50,678","maternal":"3","life":"84.4","wef":"0.878","pay_gap":"16","internet":"97","uni":"60","insight":"Ranks 3rd globally. Women voted since 1906 — first in Europe. Sanna Marin led a coalition where all 5 leaders were women (2019-2023). Universal daycare enables high female participation."},
    "Poland":{"labour":"47.0","parliament":"29.3","literacy":"99.0","gdp":"$18,000","maternal":"2","life":"81.7","wef":"0.737","pay_gap":"8","internet":"87","uni":"63","insight":"Lowest gender pay gap in the EU at 8%. Female university enrollment (63%) exceeds men. The 2020 near-total abortion ban ('Women's Strike') caused Poland's gender ranking to drop sharply."},
    "Spain":{"labour":"52.7","parliament":"47.4","literacy":"99.0","gdp":"$29,600","maternal":"3","life":"86.2","wef":"0.795","pay_gap":"11","internet":"95","uni":"60","insight":"Ranks 18th globally. Sanchez's 2020 cabinet was world's most gender-equal (14F:4M). Female life expectancy (86.2 yrs) is highest in continental Europe."},
    "Italy":{"labour":"42.5","parliament":"33.6","literacy":"99.0","gdp":"$34,099","maternal":"2","life":"85.1","wef":"0.733","pay_gap":"17","internet":"83","uni":"65","insight":"Ranks 79/146 — lowest in Western Europe. Female labour participation (42.5%) far below EU average. Elected first female PM (Giorgia Meloni) in 2022. The motherhood penalty is severe."},
    "Denmark":{"labour":"61.7","parliament":"39.1","literacy":"99.0","gdp":"$67,758","maternal":"4","life":"83.0","wef":"0.791","pay_gap":"14","internet":"99","uni":"62","insight":"Denmark ranks 14th globally. Flexible labour market ('flexicurity') benefits women's participation. Among the world's most generous parental leave systems. 99% internet access is among world's highest."},
    "Netherlands":{"labour":"60.1","parliament":"37.0","literacy":"99.0","gdp":"$57,768","maternal":"4","life":"83.6","wef":"0.780","pay_gap":"13","internet":"98","uni":"59","insight":"Netherlands ranks 28th globally. Strong part-time work culture — 73% of employed women work part-time (highest in EU). This boosts participation but limits career progression and pension accumulation."},
    "Portugal":{"labour":"53.4","parliament":"36.4","literacy":"96.3","gdp":"$24,557","maternal":"8","life":"84.0","wef":"0.768","pay_gap":"12","internet":"82","uni":"62","insight":"Portugal ranks 33rd globally with strong gender equality gains since democratization in 1974. Female university enrollment (62%) exceeds men. Parental leave is shared and well-supported by the state."},
    # ── NORTH AMERICA ──
    "United States":{"labour":"56.3","parliament":"28.9","literacy":"99.0","gdp":"$70,249","maternal":"23","life":"79.3","wef":"0.748","pay_gap":"18","internet":"92","uni":"63","insight":"Women earn $0.82 per $1 earned by men. One of 6 countries worldwide with NO guaranteed paid maternity leave. Maternal mortality (23/100k) is the highest among wealthy nations. Kamala Harris became first female VP in 2021."},
    "Canada":{"labour":"60.0","parliament":"29.6","literacy":"99.0","gdp":"$52,722","maternal":"8","life":"84.1","wef":"0.770","pay_gap":"18","internet":"93","uni":"64","insight":"First 50% female cabinet in 2015. Pay equity legislation passed in 2021. Female university enrollment (64%) exceeds men. Maternal mortality very low at 8/100k. National childcare strategy launched 2021."},
    "Mexico":{"labour":"45.2","parliament":"50.0","literacy":"95.7","gdp":"$10,045","maternal":"59","life":"77.4","wef":"0.762","pay_gap":"19","internet":"71","uni":"49","insight":"50% female parliament by constitutional amendment (2023) — a global milestone. But Mexico averages 10 femicides per day. The #NiUnaMás movement has driven massive national protests for change."},
    "Cuba":{"labour":"43.2","parliament":"55.7","literacy":"99.7","gdp":"$9,500","maternal":"36","life":"80.8","wef":"0.746","pay_gap":"10","internet":"65","uni":"64","insight":"Leads the Americas in women in parliament (55.7%) and ranks 26th globally. Near-universal literacy (99.7%). Socialist wage structure keeps pay gap low at 10%. Cuban Family Code (2022) enshrines gender equality."},
    "Nicaragua":{"labour":"43.0","parliament":"51.7","literacy":"82.0","gdp":"$2,142","maternal":"98","life":"78.0","wef":"0.811","pay_gap":"12","internet":"50","uni":"55","insight":"Ranks 7th globally — best in the Americas. 51.7% women in parliament. First Central American country to achieve majority female parliament. Gender parity mandated in all state institutions."},
    "Jamaica":{"labour":"57.9","parliament":"18.5","literacy":"92.3","gdp":"$5,559","maternal":"64","life":"75.1","wef":"0.714","pay_gap":"9","internet":"55","uni":"62","insight":"Unusual pattern: women earn nearly as much as men (9% gap) and far outperform in education (62% university enrollment vs 38% for men). But high gender-based violence and low political representation persist."},
    "Haiti":{"labour":"62.0","parliament":"4.2","literacy":"61.7","gdp":"$1,400","maternal":"480","life":"64.9","wef":"0.618","pay_gap":"28","internet":"38","uni":"5","insight":"Haiti has the highest maternal mortality rate in the Americas (480/100k) — a reflection of the severe healthcare system collapse after repeated disasters. Only 4.2% women in parliament. One of the most challenging environments for women's rights in the hemisphere."},
    "Dominican Republic":{"labour":"47.3","parliament":"25.0","literacy":"93.8","gdp":"$10,136","maternal":"107","life":"76.2","wef":"0.706","pay_gap":"20","internet":"74","uni":"52","insight":"Female university enrollment (52%) exceeds men in the Dominican Republic. Maternal mortality at 107/100k remains high. 25% women in parliament is below regional average despite strong legislation."},
    # ── SOUTH AMERICA ──
    "Brazil":{"labour":"53.4","parliament":"17.7","literacy":"93.5","gdp":"$8,917","maternal":"72","life":"80.3","wef":"0.726","pay_gap":"20","internet":"81","uni":"59","insight":"Had a female president (Dilma Rousseff 2011-2016) yet only 17.7% of parliament are women. Latin America's highest femicide rate. The Maria da Penha Law (2006) against domestic violence is a regional model."},
    "Argentina":{"labour":"50.0","parliament":"43.4","literacy":"99.0","gdp":"$10,636","maternal":"39","life":"80.0","wef":"0.744","pay_gap":"26","internet":"84","uni":"66","insight":"Ranks 32nd globally with 43.4% women in parliament — driven by the Gender Parity Law (2017). Legalized abortion in 2020, a watershed in Catholic Latin America. Female university enrollment (66%) far exceeds men."},
    "Colombia":{"labour":"52.6","parliament":"29.5","literacy":"95.6","gdp":"$6,104","maternal":"75","life":"78.4","wef":"0.738","pay_gap":"22","internet":"66","uni":"59","insight":"Ranks 33rd globally. The 2016 FARC peace agreement included gender provisions — 30% of Peace Commission are women. Female university enrollment (59%) exceeds men."},
    "Chile":{"labour":"50.5","parliament":"35.5","literacy":"97.4","gdp":"$15,346","maternal":"13","life":"82.9","wef":"0.754","pay_gap":"21","internet":"91","uni":"60","insight":"Ranks 27th globally. Boric's cabinet is 60% women. Proposed 2022 constitution would have been world's first fully gender-neutral. Maternal mortality (13/100k) very low for the region."},
    "Bolivia":{"labour":"67.7","parliament":"44.0","literacy":"92.5","gdp":"$3,552","maternal":"163","life":"72.7","wef":"0.793","pay_gap":"15","internet":"52","uni":"45","insight":"Ranks 25th globally — highest in South America. 44% women in parliament by constitutional quota. 75% of small farms are run by women. High maternal mortality due to geographic and infrastructure barriers."},
    "Peru":{"labour":"65.6","parliament":"31.6","literacy":"93.3","gdp":"$6,630","maternal":"69","life":"77.0","wef":"0.737","pay_gap":"24","internet":"65","uni":"47","insight":"Two female prime ministers but only 31.6% of parliament are women. Indigenous women face compounded discrimination. Criminalized femicide in 2011 but rates remain high."},
    "Ecuador":{"labour":"55.1","parliament":"38.0","literacy":"94.4","gdp":"$6,201","maternal":"59","life":"78.8","wef":"0.745","pay_gap":"18","internet":"57","uni":"43","insight":"Ranks 34th globally. Quota laws drove 38% female parliament. Elected first female VP (Verónica Abad) in 2023. Female labour participation at 55.1% is growing steadily."},
    "Venezuela":{"labour":"52.8","parliament":"22.2","literacy":"97.1","gdp":"$2,900","maternal":"93","life":"77.8","wef":"0.717","pay_gap":"22","internet":"72","uni":"52","insight":"Economic crisis disproportionately affects women — healthcare collapse raised maternal mortality from 70 to 93/100k. Mass emigration has broken family support structures across the country."},
    "Paraguay":{"labour":"57.3","parliament":"16.3","literacy":"94.5","gdp":"$5,814","maternal":"84","life":"76.6","wef":"0.708","pay_gap":"25","internet":"67","uni":"40","insight":"One of the lowest female parliament rates in South America (16.3%). Domestic violence affects 1 in 3 women. Female labour participation relatively high at 57.3% largely in informal markets."},
    "Uruguay":{"labour":"55.8","parliament":"22.2","literacy":"99.1","gdp":"$17,278","maternal":"19","life":"81.2","wef":"0.740","pay_gap":"16","internet":"88","uni":"65","insight":"Most gender-equal in South America. Very low maternal mortality (19/100k). Legalized abortion in 2012. Female university enrollment (65%) exceeds men. Strong social safety net protects women."},
    "Guyana":{"labour":"44.2","parliament":"35.7","literacy":"87.6","gdp":"$16,222","maternal":"112","life":"73.1","wef":"0.718","pay_gap":"19","internet":"52","uni":"21","insight":"Oil boom rapidly raised GDP ($16,222) but gender inequality persists — maternal mortality at 112/100k and domestic violence remain serious challenges. Women hold 35.7% of parliament seats."},
    "Suriname":{"labour":"46.1","parliament":"15.7","literacy":"93.3","gdp":"$6,100","maternal":"96","life":"74.2","wef":"0.703","pay_gap":"22","internet":"66","uni":"38","insight":"One of the lowest female parliament rates in South America (15.7%). Diverse ethnic communities with varying gender norms. Maternal mortality at 96/100k needs urgent attention and investment."},
    # ── OCEANIA ──
    "Australia":{"labour":"60.5","parliament":"38.2","literacy":"99.0","gdp":"$64,491","maternal":"4","life":"85.3","wef":"0.740","pay_gap":"13","internet":"96","uni":"60","insight":"Julia Gillard was first female PM (2010-2013). 38.2% women in parliament — a record high. Workplace Gender Equality Agency monitors corporate progress. Pay gap 13% is below OECD average."},
    "New Zealand":{"labour":"62.3","parliament":"50.0","literacy":"99.0","gdp":"$48,354","maternal":"8","life":"83.6","wef":"0.857","pay_gap":"9","internet":"96","uni":"61","insight":"Ranks 4th globally. First country to give women the vote (1893). Jacinda Ardern gave birth in office. 50% female parliament. Pay gap just 9%. A global model for empathetic political leadership."},
    "Fiji":{"labour":"32.9","parliament":"12.5","literacy":"93.7","gdp":"$5,162","maternal":"44","life":"73.5","wef":"0.681","pay_gap":"21","internet":"62","uni":"32","insight":"Ranks 74/146. Only 12.5% women in parliament. Domestic violence affects 64% of Fijian women — one of the world's highest rates. Geographic isolation limits rural women's access to services."},
    "Papua New Guinea":{"labour":"68.5","parliament":"4.0","literacy":"63.4","gdp":"$2,700","maternal":"145","life":"65.2","wef":"0.564","pay_gap":"30","internet":"11","uni":"6","insight":"Ranks 137/146. Only 4 women in 111-seat parliament (4%). One of the world's highest rates of gender-based violence. Geographic isolation makes healthcare extremely difficult to access."},
    "Samoa":{"labour":"34.1","parliament":"13.4","literacy":"99.0","gdp":"$4,300","maternal":"43","life":"74.7","wef":"0.679","pay_gap":"21","internet":"35","uni":"22","insight":"Samoa has made recent gains in female political participation driven by a reserved seat system that brought women above 10% in parliament. Cultural structures (fa'asamoa) shape gender roles strongly."},
    "Tonga":{"labour":"37.1","parliament":"2.6","literacy":"99.0","gdp":"$4,900","maternal":"52","life":"72.0","wef":"0.648","pay_gap":"24","internet":"41","uni":"18","insight":"Tonga has one of the world's lowest female parliament rates (2.6%) — almost no women in a tradition-dominated political system. High female literacy (99%) but very limited economic opportunities for women."},    "Angola":{"labour":"74.6", "parliament":"30.0", "literacy":"63.0", "gdp":"$3,492", "maternal":"222", "life":"65.5", "wef":"0.616", "pay_gap":"29", "internet":"33", "uni":"10", "insight":"Angola has high female labour participation (74.6%) mostly in agriculture, but maternal mortality (222/100k) is severe. Parliament at 30% is above African average due to gender quotas."},
    "Benin":{"labour":"68.8", "parliament":"7.2", "literacy":"45.3", "gdp":"$1,355", "maternal":"395", "life":"62.9", "wef":"0.598", "pay_gap":"22", "internet":"32", "uni":"8", "insight":"Benin has very high female labour participation but only 7.2% women in parliament. Female literacy at 45.3% is among West Africa's lowest. Maternal mortality (395/100k) reflects acute healthcare gaps."},
    "Botswana":{"labour":"73.2", "parliament":"11.1", "literacy":"89.1", "gdp":"$7,996", "maternal":"186", "life":"70.1", "wef":"0.676", "pay_gap":"15", "internet":"66", "uni":"26", "insight":"Botswana has high female literacy (89.1%) and a low pay gap (15%). Parliament (11.1%) lags. HIV prevalence continues to affect maternal and female health outcomes."},
    "Burkina Faso":{"labour":"76.9", "parliament":"15.3", "literacy":"31.9", "gdp":"$836", "maternal":"264", "life":"62.3", "wef":"0.589", "pay_gap":"N/A", "internet":"23", "uni":"5", "insight":"Burkina Faso has high female labour participation (76.9%) in subsistence agriculture, but female literacy is only 31.9%. Security crisis since 2015 has severely disrupted girls' education."},
    "Burundi":{"labour":"83.9", "parliament":"38.2", "literacy":"72.6", "gdp":"$264", "maternal":"494", "life":"62.7", "wef":"0.630", "pay_gap":"N/A", "internet":"5", "uni":"4", "insight":"Burundi has one of the world's highest female labour participation rates (83.9%) and impressive parliament representation (38.2%) from gender quotas. But it's among the world's poorest with only 5% internet access."},
    "Cameroon":{"labour":"73.5", "parliament":"31.1", "literacy":"76.2", "gdp":"$1,649", "maternal":"438", "life":"61.8", "wef":"0.613", "pay_gap":"20", "internet":"46", "uni":"13", "insight":"Cameroon has strong female labour participation and above-average parliament representation for Sub-Saharan Africa. Maternal mortality (438/100k) remains a critical issue."},
    "Cape Verde":{"labour":"50.5", "parliament":"38.2", "literacy":"89.3", "gdp":"$3,862", "maternal":"42", "life":"76.5", "wef":"0.685", "pay_gap":"N/A", "internet":"57", "uni":"27", "insight":"Cape Verde has 38.2% women in parliament and strong literacy (89.3%). Low maternal mortality (42/100k) makes this island nation a West African gender equality model."},
    "Central African Republic":{"labour":"72.1", "parliament":"8.6", "literacy":"24.0", "gdp":"$476", "maternal":"829", "life":"54.6", "wef":"0.537", "pay_gap":"N/A", "internet":"11", "uni":"3", "insight":"CAR has one of the world's highest maternal mortality rates (829/100k) and lowest female literacy globally (24%). Decades of conflict have destroyed healthcare and education. Life expectancy is only 54.6 years."},
    "Chad":{"labour":"64.8", "parliament":"14.9", "literacy":"22.3", "gdp":"$715", "maternal":"1140", "life":"55.8", "wef":"0.517", "pay_gap":"N/A", "internet":"22", "uni":"3", "insight":"Chad has the world's highest maternal mortality rate (1,140/100k). Female literacy is only 22.3%. Child marriage affects 52% of girls. Structural inequality is extreme."},
    "Comoros":{"labour":"38.2", "parliament":"6.0", "literacy":"73.7", "gdp":"$1,374", "maternal":"273", "life":"67.7", "wef":"0.581", "pay_gap":"N/A", "internet":"22", "uni":"5", "insight":"Comoros has very low female parliament representation (6%) and high maternal mortality (273/100k). As a small island state, economic opportunities for women are extremely limited."},
    "DR Congo":{"labour":"67.2", "parliament":"12.9", "literacy":"66.5", "gdp":"$557", "maternal":"547", "life":"62.9", "wef":"0.565", "pay_gap":"N/A", "internet":"19", "uni":"7", "insight":"DR Congo has maternal mortality of 547/100k. Decades of conflict have caused mass displacement and sexual violence. Female literacy is only 66.5%."},
    "Republic of the Congo":{"labour":"71.4", "parliament":"11.4", "literacy":"78.1", "gdp":"$2,474", "maternal":"378", "life":"65.2", "wef":"0.594", "pay_gap":"N/A", "internet":"30", "uni":"8", "insight":"Republic of Congo has high female labour participation but only 11.4% women in parliament. Maternal mortality (378/100k) remains dangerously high. Oil wealth has not translated to gender equality."},
    "Djibouti":{"labour":"31.3", "parliament":"26.2", "literacy":"58.4", "gdp":"$3,378", "maternal":"234", "life":"68.2", "wef":"0.579", "pay_gap":"N/A", "internet":"61", "uni":"6", "insight":"Djibouti has moderate parliament representation (26.2%) but very low female literacy (58.4%) and high maternal mortality (234/100k). Its strategic port creates some opportunity for women in services."},
    "Equatorial Guinea":{"labour":"84.1", "parliament":"20.0", "literacy":"93.1", "gdp":"$9,430", "maternal":"258", "life":"62.5", "wef":"0.580", "pay_gap":"N/A", "internet":"53", "uni":"10", "insight":"Equatorial Guinea has Africa's highest female labour participation (84.1%) and oil-driven GDP, but oil wealth is extremely concentrated. Maternal mortality (258/100k) remains high."},
    "Eritrea":{"labour":"79.5", "parliament":"22.0", "literacy":"73.8", "gdp":"$649", "maternal":"193", "life":"68.1", "wef":"0.527", "pay_gap":"N/A", "internet":"20", "uni":"4", "insight":"Eritrea has high female labour participation driven by necessity. Universal national service conscripts women, unique in Africa. Very low internet access (20%) limits information access."},
    "Eswatini":{"labour":"43.2", "parliament":"13.0", "literacy":"88.3", "gdp":"$4,439", "maternal":"419", "life":"57.7", "wef":"0.588", "pay_gap":"23", "internet":"47", "uni":"10", "insight":"Eswatini has the world's highest HIV prevalence, drastically reducing life expectancy (57.7 yrs) and contributing to high maternal mortality (419/100k). The absolute monarchy limits all democratic representation."},
    "Gabon":{"labour":"58.4", "parliament":"20.6", "literacy":"89.0", "gdp":"$9,099", "maternal":"227", "life":"68.9", "wef":"0.621", "pay_gap":"N/A", "internet":"62", "uni":"12", "insight":"Gabon has an oil-funded economy and above-average female literacy (89%). Maternal mortality (227/100k) remains high and political representation for women is limited."},
    "Gambia":{"labour":"68.2", "parliament":"8.1", "literacy":"58.8", "gdp":"$772", "maternal":"289", "life":"65.0", "wef":"0.597", "pay_gap":"N/A", "internet":"31", "uni":"6", "insight":"The Gambia has low female literacy (58.8%) and very low parliament representation (8.1%). FGM remains practiced despite a 2015 ban. Women are central to agriculture and small business."},
    "Guinea":{"labour":"65.4", "parliament":"17.0", "literacy":"30.6", "gdp":"$941", "maternal":"553", "life":"61.7", "wef":"0.551", "pay_gap":"N/A", "internet":"30", "uni":"9", "insight":"Guinea has female literacy of just 30.6%. Maternal mortality (553/100k) is catastrophic. FGM prevalence is among the world's highest at approximately 97%."},
    "Guinea-Bissau":{"labour":"61.5", "parliament":"13.7", "literacy":"52.6", "gdp":"$729", "maternal":"725", "life":"60.3", "wef":"0.542", "pay_gap":"N/A", "internet":"27", "uni":"3", "insight":"Guinea-Bissau has maternal mortality of 725/100k. Political instability (9 coups since independence) has prevented sustained investment in women's education and healthcare."},
    "Ivory Coast":{"labour":"47.6", "parliament":"14.2", "literacy":"50.8", "gdp":"$2,627", "maternal":"480", "life":"59.0", "wef":"0.586", "pay_gap":"N/A", "internet":"36", "uni":"9", "insight":"Ivory Coast has female literacy of only 50.8% and maternal mortality of 480/100k. Economic growth from cocoa and oil has not reached rural women. Only 14.2% of parliament are women."},
    "Lesotho":{"labour":"55.1", "parliament":"29.7", "literacy":"94.5", "gdp":"$1,020", "maternal":"556", "life":"55.7", "wef":"0.637", "pay_gap":"N/A", "internet":"29", "uni":"14", "insight":"Lesotho is unique — women have higher literacy (94.5%) than men, the continent's highest female-to-male literacy ratio. Yet maternal mortality (556/100k) and HIV prevalence remain devastating."},
    "Liberia":{"labour":"61.8", "parliament":"10.7", "literacy":"55.9", "gdp":"$618", "maternal":"652", "life":"64.6", "wef":"0.566", "pay_gap":"N/A", "internet":"27", "uni":"11", "insight":"Liberia had Africa's first female president (Ellen Johnson Sirleaf, 2006-2018). Yet maternal mortality (652/100k) is extreme and female literacy is only 55.9%."},
    "Libya":{"labour":"31.8", "parliament":"16.0", "literacy":"93.5", "gdp":"$10,003", "maternal":"72", "life":"73.5", "wef":"0.605", "pay_gap":"N/A", "internet":"82", "uni":"50", "insight":"Libya has relatively high female literacy (93.5%) and low maternal mortality — a legacy of Gaddafi-era healthcare. Political collapse since 2011 has severely set back women's rights."},
    "Madagascar":{"labour":"87.2", "parliament":"27.0", "literacy":"76.6", "gdp":"$534", "maternal":"392", "life":"67.8", "wef":"0.619", "pay_gap":"N/A", "internet":"20", "uni":"5", "insight":"Madagascar has the world's highest female labour participation (87.2%), almost entirely in subsistence agriculture. The island remains extremely poor with maternal mortality at 392/100k."},
    "Malawi":{"labour":"77.0", "parliament":"22.9", "literacy":"67.8", "gdp":"$608", "maternal":"381", "life":"65.7", "wef":"0.619", "pay_gap":"N/A", "internet":"15", "uni":"4", "insight":"Malawi banned child marriage in 2017. Female labour participation (77%) is high in agriculture. Maternal mortality (381/100k) and internet access (15%) remain critical gaps."},
    "Mali":{"labour":"49.7", "parliament":"27.9", "literacy":"30.6", "gdp":"$936", "maternal":"562", "life":"59.9", "wef":"0.567", "pay_gap":"N/A", "internet":"32", "uni":"5", "insight":"Mali has female literacy of only 30.6% and maternal mortality of 562/100k. Child marriage affects 52% of girls. Military coups since 2020 have disrupted women's rights gains."},
    "Mauritania":{"labour":"34.4", "parliament":"20.3", "literacy":"52.5", "gdp":"$2,068", "maternal":"465", "life":"65.5", "wef":"0.583", "pay_gap":"N/A", "internet":"33", "uni":"5", "insight":"Mauritania has high maternal mortality (465/100k) and female literacy of only 52.5%. Child marriage and gender-based violence remain widespread."},
    "Mauritius":{"labour":"44.5", "parliament":"20.0", "literacy":"91.3", "gdp":"$10,498", "maternal":"84", "life":"77.9", "wef":"0.712", "pay_gap":"17", "internet":"73", "uni":"38", "insight":"Mauritius is Sub-Saharan Africa's top gender equality performer. High literacy (91.3%), good life expectancy (77.9 yrs) and diversified economy. WEF score of 0.712 places it far ahead of regional peers."},
    "Mayotte":{"labour":"41.0", "parliament":"18.0", "literacy":"58.5", "gdp":"$10,500", "maternal":"63", "life":"75.0", "wef":"0.631", "pay_gap":"N/A", "internet":"44", "uni":"N/A", "insight":"Mayotte is a French overseas territory with significant immigration from Comoros. Female literacy (58.5%) is well below metropolitan France. Limited internet access (44%) reflects development challenges."},
    "Mozambique":{"labour":"80.9", "parliament":"42.4", "literacy":"55.1", "gdp":"$511", "maternal":"289", "life":"62.9", "wef":"0.621", "pay_gap":"N/A", "internet":"17", "uni":"5", "insight":"Mozambique has impressive 42.4% women in parliament (gender quota system) but female literacy is only 55.1%. Cyclones and floods disproportionately affect women in this extremely poor country."},
    "Namibia":{"labour":"59.6", "parliament":"46.2", "literacy":"91.5", "gdp":"$5,837", "maternal":"215", "life":"65.7", "wef":"0.681", "pay_gap":"15", "internet":"57", "uni":"17", "insight":"Namibia has 46.2% women in parliament — one of Africa's highest — driven by SWAPO party's zebra list system. High literacy (91.5%) and low pay gap (15%) make it a regional gender equality leader."},
    "Niger":{"labour":"38.4", "parliament":"17.0", "literacy":"19.1", "gdp":"$567", "maternal":"441", "life":"62.2", "wef":"0.504", "pay_gap":"N/A", "internet":"20", "uni":"4", "insight":"Niger has the world's lowest female literacy (19.1%) and highest child marriage rate (76%). WEF gender gap score of 0.504 is among the world's worst. Military coup in 2023 further disrupted women's rights."},
    "Reunion":{"labour":"47.3", "parliament":"38.0", "literacy":"88.0", "gdp":"$25,000", "maternal":"10", "life":"82.3", "wef":"0.724", "pay_gap":"12", "internet":"80", "uni":"35", "insight":"Reunion is a French overseas territory with European-standard healthcare (maternal mortality 10/100k) and strong female life expectancy (82.3 yrs). High female unemployment exceeding 30% is a key challenge."},
    "Sao Tome and Principe":{"labour":"62.8", "parliament":"23.1", "literacy":"78.3", "gdp":"$2,215", "maternal":"130", "life":"70.6", "wef":"0.624", "pay_gap":"N/A", "internet":"45", "uni":"8", "insight":"This small island nation has moderate gender indicators for Central Africa. Female labour participation (62.8%) is driven by the informal economy, cocoa and tourism sectors."},
    "Senegal":{"labour":"40.4", "parliament":"44.2", "literacy":"55.7", "gdp":"$1,621", "maternal":"261", "life":"68.9", "wef":"0.641", "pay_gap":"N/A", "internet":"46", "uni":"11", "insight":"Senegal passed a landmark gender parity law in 2010, boosting parliament representation to 44.2%. Yet female literacy (55.7%) and maternal mortality (261/100k) remain serious challenges."},
    "Seychelles":{"labour":"62.8", "parliament":"21.2", "literacy":"95.6", "gdp":"$16,936", "maternal":"53", "life":"77.9", "wef":"0.711", "pay_gap":"12", "internet":"80", "uni":"32", "insight":"Seychelles is one of Africa's most gender-equal and wealthiest countries. High literacy (95.6%), good life expectancy and a small pay gap (12%) make it a regional standout."},
    "Sierra Leone":{"labour":"64.7", "parliament":"12.3", "literacy":"51.4", "gdp":"$448", "maternal":"375", "life":"61.4", "wef":"0.547", "pay_gap":"N/A", "internet":"14", "uni":"5", "insight":"Sierra Leone has very low female literacy (51.4%) and high maternal mortality (375/100k). FGM affects approximately 83% of women. The 2014-16 Ebola crisis set back women's health and economic progress."},
    "Somalia":{"labour":"26.1", "parliament":"24.4", "literacy":"37.8", "gdp":"$587", "maternal":"621", "life":"57.4", "wef":"0.503", "pay_gap":"N/A", "internet":"21", "uni":"3", "insight":"Somalia has maternal mortality of 621/100k and female literacy of only 37.8%. Three decades of conflict have destroyed institutions. Al-Shabaab controls areas where women face extreme restrictions."},
    "South Sudan":{"labour":"74.9", "parliament":"32.0", "literacy":"34.5", "gdp":"$442", "maternal":"1223", "life":"55.5", "wef":"0.525", "pay_gap":"N/A", "internet":"8", "uni":"3", "insight":"South Sudan has the world's highest maternal mortality (1,223/100k) — a woman dies every 2 hours from childbirth-related causes. Female literacy is only 34.5%. It's among the most dangerous countries for women."},
    "Sudan":{"labour":"28.5", "parliament":"31.0", "literacy":"60.2", "gdp":"$985", "maternal":"270", "life":"67.6", "wef":"0.561", "pay_gap":"N/A", "internet":"28", "uni":"19", "insight":"Sudan's 2019 revolution saw women on the frontlines. Since the 2023 military conflict, women face severe violence, displacement and collapsed healthcare. Maternal mortality (270/100k) is likely worsening."},
    "Togo":{"labour":"77.4", "parliament":"20.0", "literacy":"55.2", "gdp":"$892", "maternal":"399", "life":"63.1", "wef":"0.597", "pay_gap":"N/A", "internet":"23", "uni":"9", "insight":"Togo has high female labour participation (77.4%) in informal markets and agriculture. Female literacy (55.2%) and maternal mortality (399/100k) require major investment."},
    "Western Sahara":{"labour":"22.0", "parliament":"N/A", "literacy":"52.0", "gdp":"$2,500", "maternal":"N/A", "life":"70.0", "wef":"N/A", "pay_gap":"N/A", "internet":"28", "uni":"N/A", "insight":"Western Sahara is a disputed territory administered by Morocco. Reliable gender data is extremely difficult to obtain due to the unresolved political status and limited institutional presence."},
    "Zambia":{"labour":"70.3", "parliament":"15.0", "literacy":"70.9", "gdp":"$1,144", "maternal":"278", "life":"64.7", "wef":"0.622", "pay_gap":"N/A", "internet":"22", "uni":"4", "insight":"Zambia has high female labour participation (70.3%) mostly in subsistence farming. Parliament representation (15%) is low. Maternal mortality (278/100k) and internet access (22%) are critical development challenges."},
    "Zimbabwe":{"labour":"83.5", "parliament":"34.6", "literacy":"86.0", "gdp":"$1,768", "maternal":"357", "life":"62.3", "wef":"0.633", "pay_gap":"N/A", "internet":"35", "uni":"7", "insight":"Zimbabwe has high female literacy (86%) and labour participation (83.5%) from its strong post-independence education system. Economic collapse has pushed women into informal work. Parliament (34.6%) is improving."},
    "Albania":{"labour":"46.2", "parliament":"35.7", "literacy":"98.7", "gdp":"$7,001", "maternal":"15", "life":"80.4", "wef":"0.693", "pay_gap":"18", "internet":"72", "uni":"55", "insight":"Albania has 35.7% women in parliament following a gender quota law. Female labour participation (46.2%) lags EU averages. A significant diaspora means many women manage households while partners work abroad."},
    "Andorra":{"labour":"55.0", "parliament":"39.3", "literacy":"100.0", "gdp":"$43,047", "maternal":"0", "life":"84.2", "wef":"0.734", "pay_gap":"7", "internet":"99", "uni":"N/A", "insight":"Andorra has near-zero maternal mortality, perfect literacy and 100% internet access. With 39.3% women in parliament and a tiny pay gap (7%), this micro-state is one of Europe's gender equality leaders."},
    "Austria":{"labour":"59.3", "parliament":"39.9", "literacy":"99.0", "gdp":"$53,637", "maternal":"3", "life":"84.0", "wef":"0.720", "pay_gap":"19", "internet":"90", "uni":"57", "insight":"Austria has extremely low maternal mortality (3/100k) and strong parliamentary representation (39.9%). A persistent 19% pay gap — one of the EU's largest — is driven by part-time work patterns."},
    "Belarus":{"labour":"60.4", "parliament":"35.3", "literacy":"99.7", "gdp":"$7,998", "maternal":"2", "life":"79.6", "wef":"0.718", "pay_gap":"27", "internet":"83", "uni":"72", "insight":"Belarus has extremely low maternal mortality (2/100k) and 99.7% female literacy. Women outnumber men in universities (72%). Lukashenko's government has cracked down on women-led protests since 2020."},
    "Belgium":{"labour":"56.8", "parliament":"45.3", "literacy":"99.0", "gdp":"$51,765", "maternal":"5", "life":"83.9", "wef":"0.751", "pay_gap":"6", "internet":"92", "uni":"58", "insight":"Belgium has one of Europe's smallest pay gaps (6%) and strong parliament (45.3%). Near-equal male-female labour participation. High life expectancy and very low maternal mortality."},
    "Bosnia and Herzegovina":{"labour":"36.2", "parliament":"21.4", "literacy":"99.1", "gdp":"$8,009", "maternal":"6", "life":"79.0", "wef":"0.703", "pay_gap":"9", "internet":"79", "uni":"50", "insight":"Bosnia has very low maternal mortality (6/100k) and a small pay gap (9%). Female labour participation (36.2%) is the region's lowest. Post-war reconstruction has been slow to address gender equality."},
    "Bulgaria":{"labour":"58.7", "parliament":"26.5", "literacy":"98.4", "gdp":"$14,218", "maternal":"6", "life":"77.9", "wef":"0.713", "pay_gap":"13", "internet":"83", "uni":"58", "insight":"Bulgaria has one of Europe's smallest pay gaps (13%) and strong female university enrollment (58%). The socialist era created lasting gains in women's education and employment."},
    "Croatia":{"labour":"53.5", "parliament":"33.9", "literacy":"99.3", "gdp":"$20,274", "maternal":"8", "life":"80.9", "wef":"0.726", "pay_gap":"11", "internet":"87", "uni":"60", "insight":"Croatia's women outnumber men at university (60%) and have a small pay gap (11%). Parliament improved to 33.9% after 2020 reforms. EU membership has driven gender equality legislation."},
    "Czech Republic":{"labour":"58.7", "parliament":"22.7", "literacy":"99.0", "gdp":"$27,188", "maternal":"3", "life":"82.1", "wef":"0.693", "pay_gap":"16", "internet":"87", "uni":"58", "insight":"Czech Republic has very low maternal mortality (3/100k) but one of Europe's lower parliament rates (22.7%). A 16% pay gap persists. Women dominate healthcare and education sectors."},
    "Estonia":{"labour":"62.1", "parliament":"30.0", "literacy":"99.9", "gdp":"$28,018", "maternal":"3", "life":"81.8", "wef":"0.739", "pay_gap":"14", "internet":"94", "uni":"61", "insight":"Estonia leads Baltic states in gender equality with near-perfect literacy and 94% internet access. The digital-first economy has created new opportunities for women."},
    "Greece":{"labour":"44.5", "parliament":"22.0", "literacy":"97.8", "gdp":"$20,192", "maternal":"3", "life":"84.2", "wef":"0.681", "pay_gap":"11", "internet":"81", "uni":"67", "insight":"Greece has high female university enrollment (67%) but low labour participation (44.5%) reflecting the lingering impact of the 2010-2015 debt crisis. Parliament (22%) lags EU peers."},
    "Hungary":{"labour":"57.1", "parliament":"13.4", "literacy":"99.3", "gdp":"$20,028", "maternal":"13", "life":"79.4", "wef":"0.681", "pay_gap":"18", "internet":"89", "uni":"52", "insight":"Hungary has Europe's lowest female parliament (13.4%) — a dramatic decline under the Orban government. Despite strong female education and employment, political representation has regressed."},
    "Ireland":{"labour":"61.3", "parliament":"22.2", "literacy":"99.0", "gdp":"$99,013", "maternal":"5", "life":"83.4", "wef":"0.733", "pay_gap":"11", "internet":"93", "uni":"62", "insight":"Ireland has extremely high GDP. Very low maternal mortality (5/100k) and strong university enrollment (62%). Parliament (22.2%) is below EU average despite equality legislation."},
    "Isle of Man":{"labour":"53.0", "parliament":"33.0", "literacy":"99.0", "gdp":"$85,000", "maternal":"0", "life":"83.0", "wef":"0.740", "pay_gap":"8", "internet":"98", "uni":"N/A", "insight":"Isle of Man is a self-governing British Crown dependency with high income from financial services. Strong female parliament (33%) and near-zero maternal mortality. Near-perfect literacy and almost universal internet access."},
    "Jersey":{"labour":"54.0", "parliament":"37.0", "literacy":"99.0", "gdp":"$60,000", "maternal":"0", "life":"83.5", "wef":"0.742", "pay_gap":"7", "internet":"97", "uni":"N/A", "insight":"Jersey is a British Crown dependency and offshore financial center. High female parliament (37%), very low maternal mortality and near-perfect literacy characterize this prosperous island."},
    "Latvia":{"labour":"63.1", "parliament":"31.0", "literacy":"99.9", "gdp":"$20,632", "maternal":"19", "life":"79.0", "wef":"0.748", "pay_gap":"22", "internet":"90", "uni":"65", "insight":"Latvia has one of Europe's highest female university enrollment rates (65%) and labour participation (63.1%). A persistent 22% pay gap remains. Latvia was among first EU countries to achieve gender parity in senior public sector roles."},
    "Liechtenstein":{"labour":"58.0", "parliament":"24.0", "literacy":"100.0", "gdp":"$180,367", "maternal":"0", "life":"84.0", "wef":"0.720", "pay_gap":"10", "internet":"98", "uni":"N/A", "insight":"Liechtenstein has the world's highest GDP per capita and perfect literacy. Women only gained the right to vote in 1984 — one of the last in Europe — but rapid progress has since been made."},
    "Lithuania":{"labour":"63.4", "parliament":"28.0", "literacy":"99.8", "gdp":"$22,306", "maternal":"3", "life":"80.4", "wef":"0.742", "pay_gap":"24", "internet":"88", "uni":"66", "insight":"Lithuania has extremely high female literacy and labour participation. Women greatly outnumber men at university. A 24% pay gap driven by occupational segregation persists despite strong overall performance."},
    "Luxembourg":{"labour":"60.8", "parliament":"34.3", "literacy":"99.0", "gdp":"$133,590", "maternal":"7", "life":"84.8", "wef":"0.749", "pay_gap":"4", "internet":"98", "uni":"52", "insight":"Luxembourg has Europe's smallest pay gap (4%) and world's highest GDP per capita. Extremely high internet access (98%) and very low maternal mortality. A financial center where women increasingly hold senior roles."},
    "Malta":{"labour":"55.6", "parliament":"13.4", "literacy":"98.2", "gdp":"$33,388", "maternal":"6", "life":"83.9", "wef":"0.707", "pay_gap":"9", "internet":"88", "uni":"57", "insight":"Malta has very low maternal mortality (6/100k) and a small pay gap (9%). Parliament (13.4%) is among the EU's lowest, partly reflecting traditional Catholic social norms. Female labour participation has surged recently."},
    "Moldova":{"labour":"42.0", "parliament":"26.8", "literacy":"99.5", "gdp":"$4,518", "maternal":"19", "life":"74.7", "wef":"0.713", "pay_gap":"14", "internet":"78", "uni":"56", "insight":"Moldova has near-perfect female literacy and a small pay gap (14%). A major emigration crisis means many women head single-parent households as men work abroad."},
    "Monaco":{"labour":"52.0", "parliament":"20.8", "literacy":"99.0", "gdp":"$234,315", "maternal":"0", "life":"85.7", "wef":"0.710", "pay_gap":"8", "internet":"98", "uni":"N/A", "insight":"Monaco has the world's highest life expectancy (85.7 yrs), zero maternal mortality, and the world's second-highest GDP per capita. A small but influential city-state where women increasingly hold leadership roles."},
    "Montenegro":{"labour":"43.0", "parliament":"27.7", "literacy":"98.7", "gdp":"$10,077", "maternal":"6", "life":"78.7", "wef":"0.719", "pay_gap":"8", "internet":"79", "uni":"54", "insight":"Montenegro has very low maternal mortality (6/100k) and a small pay gap (8%). As an EU candidate, gender equality legislation has accelerated. Parliament (27.7%) is growing."},
    "Romania":{"labour":"51.2", "parliament":"19.6", "literacy":"97.3", "gdp":"$16,072", "maternal":"10", "life":"79.1", "wef":"0.694", "pay_gap":"3", "internet":"85", "uni":"57", "insight":"Romania has Europe's smallest pay gap (3%) — largely because women dominate lower-paid public sector jobs where wages are more equal. Parliament (19.6%) is among the EU's lowest."},
    "San Marino":{"labour":"54.0", "parliament":"31.3", "literacy":"99.9", "gdp":"$50,521", "maternal":"0", "life":"85.5", "wef":"0.724", "pay_gap":"7", "internet":"97", "uni":"N/A", "insight":"San Marino has zero maternal mortality and one of the world's longest life expectancies (85.5 yrs). 31.3% of the Grand General Council are women. It was the first country to elect a female head of state in 1981."},
    "Serbia":{"labour":"47.4", "parliament":"37.6", "literacy":"98.2", "gdp":"$10,367", "maternal":"10", "life":"77.9", "wef":"0.717", "pay_gap":"17", "internet":"80", "uni":"53", "insight":"Serbia has strong parliament (37.6%) driven by gender quotas. Low maternal mortality (10/100k) and good literacy. As an EU candidate, Serbia is aligning with EU gender equality standards."},
    "Slovakia":{"labour":"55.2", "parliament":"24.7", "literacy":"99.7", "gdp":"$22,537", "maternal":"5", "life":"80.8", "wef":"0.711", "pay_gap":"18", "internet":"85", "uni":"53", "insight":"Slovakia has very low maternal mortality (5/100k) and high literacy. A persistent 18% pay gap and parliament of 24.7% are the main gender gaps in this well-developed economy."},
    "Slovenia":{"labour":"61.7", "parliament":"36.7", "literacy":"99.7", "gdp":"$30,600", "maternal":"6", "life":"83.8", "wef":"0.773", "pay_gap":"8", "internet":"91", "uni":"64", "insight":"Slovenia is Central Europe's gender equality leader with WEF score of 0.773. Small pay gap (8%), strong female labour participation (61.7%) and parliament (36.7%). Low maternal mortality and high life expectancy."},
    "Switzerland":{"labour":"63.7", "parliament":"41.5", "literacy":"99.0", "gdp":"$92,101", "maternal":"2", "life":"85.6", "wef":"0.779", "pay_gap":"18", "internet":"96", "uni":"51", "insight":"Switzerland is among the world's top gender equality performers with WEF score of 0.779. Extremely low maternal mortality (2/100k), very high life expectancy (85.6 yrs) and 41.5% women in parliament."},
    "Ukraine":{"labour":"47.4", "parliament":"20.5", "literacy":"99.8", "gdp":"$4,534", "maternal":"17", "life":"76.7", "wef":"0.716", "pay_gap":"22", "internet":"79", "uni":"76", "insight":"Ukraine has the world's highest female university enrollment (76%) and near-perfect literacy. Russia's 2022 invasion has dramatically affected women — millions displaced and healthcare severely strained."},
    "Vatican City":{"labour":"N/A", "parliament":"0.0", "literacy":"100.0", "gdp":"N/A", "maternal":"0", "life":"N/A", "wef":"N/A", "pay_gap":"N/A", "internet":"N/A", "uni":"N/A", "insight":"Vatican City is the world's smallest state. All leadership positions are held by celibate male clergy. Women make up a growing share of lay employees and diplomats, but no women hold decision-making authority in Church governance."},
    "Antigua and Barbuda":{"labour":"55.2", "parliament":"25.0", "literacy":"99.0", "gdp":"$20,246", "maternal":"N/A", "life":"77.3", "wef":"0.716", "pay_gap":"N/A", "internet":"76", "uni":"30", "insight":"Antigua and Barbuda has growing parliament (25%) and strong literacy. Tourism is the main employer of women. As a small island state, it faces severe climate vulnerability that disproportionately affects women."},
    "Bahamas":{"labour":"71.5", "parliament":"25.8", "literacy":"98.0", "gdp":"$32,088", "maternal":"77", "life":"76.9", "wef":"0.718", "pay_gap":"18", "internet":"85", "uni":"38", "insight":"The Bahamas is one of the Caribbean's wealthiest nations with high female labour participation (71.5%). Women outnumber men in the civil service. Tourism is a key employer of women."},
    "Barbados":{"labour":"65.3", "parliament":"30.0", "literacy":"99.6", "gdp":"$18,092", "maternal":"27", "life":"78.7", "wef":"0.737", "pay_gap":"10", "internet":"84", "uni":"46", "insight":"Barbados is the Caribbean's gender equality leader. Near-perfect literacy (99.6%), small pay gap (10%) and 30% women in parliament. The country elected its first female Prime Minister (Mia Mottley) in 2018."},
    "Belize":{"labour":"52.3", "parliament":"0.0", "literacy":"82.0", "gdp":"$5,940", "maternal":"130", "life":"74.4", "wef":"0.642", "pay_gap":"28", "internet":"59", "uni":"20", "insight":"Belize has no women in parliament as of the latest data — a major gap. Maternal mortality (130/100k) is high for the region. Female literacy (82%) and internet access are moderate."},
    "Costa Rica":{"labour":"50.2", "parliament":"46.8", "literacy":"98.7", "gdp":"$13,926", "maternal":"27", "life":"82.0", "wef":"0.762", "pay_gap":"14", "internet":"83", "uni":"56", "insight":"Costa Rica is Central America's gender equality star with 46.8% women in parliament. No military — spending redirected to education and healthcare drives strong female outcomes. Life expectancy of 82 years is exceptional."},
    "Dominica":{"labour":"56.0", "parliament":"31.6", "literacy":"94.0", "gdp":"$8,736", "maternal":"N/A", "life":"75.4", "wef":"0.719", "pay_gap":"N/A", "internet":"73", "uni":"25", "insight":"Dominica has 31.6% women in parliament and strong female literacy. Hurricane Maria (2017) severely damaged infrastructure. Women are central to eco-tourism and agriculture sectors."},
    "El Salvador":{"labour":"44.8", "parliament":"26.2", "literacy":"86.4", "gdp":"$4,673", "maternal":"43", "life":"78.1", "wef":"0.697", "pay_gap":"24", "internet":"56", "uni":"28", "insight":"El Salvador has seen improvement in female parliament (26.2%) but labour participation (44.8%) lags. Gang violence and migration have created complex gender dynamics. Maternal mortality (43/100k) has fallen significantly."},
    "Grenada":{"labour":"56.8", "parliament":"33.3", "literacy":"98.6", "gdp":"$11,520", "maternal":"25", "life":"74.3", "wef":"0.728", "pay_gap":"N/A", "internet":"70", "uni":"28", "insight":"Grenada has 33.3% women in parliament — one of the Caribbean's highest — and low maternal mortality (25/100k). Women dominate tourism and services. The spice island has strong female education outcomes."},
    "Guatemala":{"labour":"37.9", "parliament":"19.4", "literacy":"79.4", "gdp":"$5,432", "maternal":"95", "life":"75.4", "wef":"0.640", "pay_gap":"29", "internet":"47", "uni":"18", "insight":"Guatemala has Latin America's lowest female labour participation (37.9%). Indigenous women face double discrimination. Maternal mortality (95/100k) and female literacy (79.4%) reflect deep rural-urban divides."},
    "Honduras":{"labour":"42.8", "parliament":"27.3", "literacy":"88.9", "gdp":"$2,831", "maternal":"72", "life":"77.3", "wef":"0.690", "pay_gap":"N/A", "internet":"53", "uni":"24", "insight":"Honduras elected its first female president (Xiomara Castro) in 2022. Parliament (27.3%) has improved. Economic hardship and cartel violence drive high female emigration. Maternal mortality (72/100k) is improving."},
    "Panama":{"labour":"46.2", "parliament":"19.3", "literacy":"95.8", "gdp":"$16,289", "maternal":"52", "life":"78.9", "wef":"0.711", "pay_gap":"22", "internet":"68", "uni":"49", "insight":"Panama has strong GDP from the canal, banking and logistics. Female literacy (95.8%) and life expectancy are good. Parliament (19.3%) is among Central America's lowest."},
    "Saint Kitts and Nevis":{"labour":"62.0", "parliament":"22.2", "literacy":"97.8", "gdp":"$21,972", "maternal":"N/A", "life":"76.5", "wef":"0.715", "pay_gap":"N/A", "internet":"81", "uni":"28", "insight":"Saint Kitts and Nevis has high literacy (97.8%) and female labour participation (62%). Tourism and financial services employ many women. Parliament (22.2%) is moderate for the Caribbean."},
    "Saint Lucia":{"labour":"54.3", "parliament":"20.7", "literacy":"90.1", "gdp":"$12,252", "maternal":"48", "life":"76.2", "wef":"0.711", "pay_gap":"N/A", "internet":"65", "uni":"35", "insight":"Saint Lucia has moderate gender indicators. Women are key to tourism which drives 65% of GDP. Maternal mortality (48/100k) is improving. Parliament (20.7%) is below Caribbean averages."},
    "Saint Vincent and the Grenadines":{"labour":"53.0", "parliament":"26.1", "literacy":"96.0", "gdp":"$9,150", "maternal":"72", "life":"73.6", "wef":"0.706", "pay_gap":"N/A", "internet":"67", "uni":"26", "insight":"Saint Vincent has high literacy (96%) and 26.1% women in parliament. The 2021 La Soufriere volcanic eruption displaced thousands — women-led household recovery has been documented by aid organizations."},
    "Trinidad and Tobago":{"labour":"48.1", "parliament":"31.4", "literacy":"99.0", "gdp":"$17,920", "maternal":"67", "life":"74.8", "wef":"0.725", "pay_gap":"N/A", "internet":"79", "uni":"44", "insight":"Trinidad and Tobago has near-perfect literacy and 31.4% women in parliament. Energy sector wealth has created economic opportunities. Maternal mortality (67/100k) is higher than expected for an upper-middle-income country."},
    "Kiribati":{"labour":"55.3", "parliament":"6.5", "literacy":"97.3", "gdp":"$1,764", "maternal":"92", "life":"68.0", "wef":"0.608", "pay_gap":"N/A", "internet":"48", "uni":"8", "insight":"Kiribati has only 6.5% women in parliament. As a low-lying atoll nation, climate change and rising sea levels pose an existential threat. Women and children are most vulnerable to climate displacement."},
    "Marshall Islands":{"labour":"52.0", "parliament":"9.1", "literacy":"98.0", "gdp":"$5,563", "maternal":"N/A", "life":"67.3", "wef":"0.619", "pay_gap":"N/A", "internet":"38", "uni":"12", "insight":"Marshall Islands has very low female political representation (9.1%). Nuclear testing by the US (1946-1958) has caused generational health impacts disproportionately affecting women."},
    "Micronesia":{"labour":"47.4", "parliament":"0.0", "literacy":"99.0", "gdp":"$3,736", "maternal":"88", "life":"70.5", "wef":"0.611", "pay_gap":"N/A", "internet":"40", "uni":"15", "insight":"Federated States of Micronesia has no women in parliament and the Pacific's most patriarchal governance structures. Custom and tradition severely limit women's political roles despite good literacy (99%)."},
    "Nauru":{"labour":"82.1", "parliament":"5.3", "literacy":"99.0", "gdp":"$12,000", "maternal":"N/A", "life":"63.3", "wef":"0.596", "pay_gap":"N/A", "internet":"62", "uni":"5", "insight":"Nauru has high female labour participation (82.1%) but only 5.3% women in parliament. Phosphate wealth has largely been depleted. Obesity-related health conditions heavily affect women's life expectancy (63.3 yrs)."},
    "Palau":{"labour":"65.0", "parliament":"0.0", "literacy":"99.5", "gdp":"$13,323", "maternal":"N/A", "life":"72.0", "wef":"0.638", "pay_gap":"N/A", "internet":"82", "uni":"25", "insight":"Palau has high income from eco-tourism and near-perfect literacy. No women currently serve in parliament. The Pacific's traditional governance structures remain a barrier to women's political participation."},
    "Solomon Islands":{"labour":"64.5", "parliament":"2.0", "literacy":"76.6", "gdp":"$2,248", "maternal":"104", "life":"73.5", "wef":"0.550", "pay_gap":"N/A", "internet":"17", "uni":"8", "insight":"Solomon Islands has only 2% women in parliament — one of the world's lowest. Ethnic tensions and lack of gender quotas keep women out of politics. Female literacy (76.6%) and internet (17%) are low."},
    "Tuvalu":{"labour":"51.4", "parliament":"13.3", "literacy":"99.0", "gdp":"$6,005", "maternal":"N/A", "life":"67.0", "wef":"0.606", "pay_gap":"N/A", "internet":"49", "uni":"5", "insight":"Tuvalu is one of the world's smallest nations and most threatened by sea-level rise. Only 13.3% women in parliament. Climate change is the defining women's rights issue."},
    "Vanuatu":{"labour":"79.6", "parliament":"3.8", "literacy":"87.0", "gdp":"$3,108", "maternal":"78", "life":"71.4", "wef":"0.561", "pay_gap":"N/A", "internet":"26", "uni":"7", "insight":"Vanuatu has only 3.8% women in parliament. Despite high female labour participation (79.6%) in agriculture, traditional kastom laws severely limit women's rights to land, inheritance and political voice."},

}

# ══════════════════════════════════════════════════════════════
# CONTINENT MAP — used for continent cards and drill-down pages
# ══════════════════════════════════════════════════════════════
CONTINENT_MAP = {
    "Africa": {
        "emoji": "🌍", "color": "#F59E0B",
        "tagline": "54 countries · Fastest growing population",
        "labour": "57.3%", "parliament": "25.7%", "maternal": "394/100k", "life": "67.8 yrs",
        "countries": [
            "Algeria","Angola","Benin","Botswana","Burkina Faso","Burundi","Cameroon",
            "Cape Verde","Central African Republic","Chad","Comoros","DR Congo",
            "Republic of the Congo","Djibouti","Egypt","Equatorial Guinea","Eritrea",
            "Eswatini","Ethiopia","Gabon","Gambia","Ghana","Guinea","Guinea-Bissau",
            "Ivory Coast","Kenya","Lesotho","Liberia","Libya","Madagascar","Malawi",
            "Mali","Mauritania","Mauritius","Morocco","Mozambique","Namibia","Niger",
            "Nigeria","Reunion","Rwanda","Sao Tome and Principe","Senegal","Seychelles",
            "Sierra Leone","Somalia","South Africa","South Sudan","Sudan","Tanzania",
            "Togo","Tunisia","Uganda","Zambia","Zimbabwe",
        ],
    },
    "Asia": {
        "emoji": "🌏", "color": "#7C3AED",
        "tagline": "48 countries · 60 % of world population",
        "labour": "43.1%", "parliament": "19.8%", "maternal": "118/100k", "life": "74.3 yrs",
        "countries": [
            "Afghanistan","Armenia","Azerbaijan","Bahrain","Bangladesh","Bhutan","Brunei",
            "Cambodia","China","Cyprus","Georgia","Hong Kong","India","Indonesia","Iran",
            "Iraq","Israel","Japan","Jordan","Kazakhstan","Kuwait","Kyrgyzstan","Laos",
            "Lebanon","Macau","Malaysia","Maldives","Mongolia","Myanmar","Nepal",
            "North Korea","Oman","Pakistan","Palestine","Philippines","Qatar","Russia",
            "Saudi Arabia","Singapore","South Korea","Sri Lanka","Syria","Taiwan",
            "Tajikistan","Thailand","Timor-Leste","Turkey","Turkmenistan",
            "United Arab Emirates","Uzbekistan","Vietnam","Yemen",
        ],
    },
    "Europe": {
        "emoji": "🌍", "color": "#3B82F6",
        "tagline": "44 countries · Highest gender equality region",
        "labour": "55.8%", "parliament": "31.2%", "maternal": "10/100k", "life": "82.1 yrs",
        "countries": [
            "Albania","Andorra","Austria","Belarus","Belgium","Bosnia and Herzegovina",
            "Bulgaria","Croatia","Czechia","Denmark","Estonia","Finland","France",
            "Germany","Greece","Hungary","Iceland","Ireland","Isle of Man","Italy",
            "Jersey","Kosovo","Latvia","Liechtenstein","Lithuania","Luxembourg","Malta",
            "Moldova","Monaco","Montenegro","Netherlands","Norway","Poland","Portugal",
            "Romania","Russia","San Marino","Serbia","Slovakia","Slovenia","Spain",
            "Sweden","Switzerland","Ukraine","United Kingdom","Vatican City",
        ],
    },
    "North America": {
        "emoji": "🌎", "color": "#10B981",
        "tagline": "23 countries · Caribbean + Central + North",
        "labour": "52.4%", "parliament": "28.1%", "maternal": "42/100k", "life": "77.9 yrs",
        "countries": [
            "Antigua and Barbuda","Bahamas","Barbados","Belize","Canada","Costa Rica",
            "Cuba","Dominica","Dominican Republic","El Salvador","Grenada","Guatemala",
            "Haiti","Honduras","Jamaica","Mexico","Nicaragua","Panama",
            "Saint Kitts and Nevis","Saint Lucia","Saint Vincent and the Grenadines",
            "Trinidad and Tobago","United States",
        ],
    },
    "South America": {
        "emoji": "🌎", "color": "#E8426A",
        "tagline": "12 countries · Growing gender parity",
        "labour": "52.8%", "parliament": "32.4%", "maternal": "63/100k", "life": "77.4 yrs",
        "countries": [
            "Argentina","Bolivia","Brazil","Chile","Colombia","Ecuador",
            "Guyana","Paraguay","Peru","Suriname","Uruguay","Venezuela",
        ],
    },
    "Oceania": {
        "emoji": "🌏", "color": "#0D9488",
        "tagline": "14 countries · Pacific island nations",
        "labour": "55.1%", "parliament": "18.4%", "maternal": "55/100k", "life": "72.6 yrs",
        "countries": [
            "Australia","Fiji","Kiribati","Marshall Islands","Micronesia","Nauru",
            "New Zealand","Palau","Papua New Guinea","Samoa","Solomon Islands",
            "Tonga","Tuvalu","Vanuatu",
        ],
    },
    "Antarctica": {
        "emoji": "🧊", "color": "#A5F3FC",
        "tagline": "No permanent population · Research stations",
        "labour": "~33%", "parliament": "N/A", "maternal": "N/A", "life": "N/A",
        "countries": ["No permanent population"],
    },
}

# CONTINENT_REAL is an alias used for the home-page continent cards
CONTINENT_REAL = CONTINENT_MAP

# ── Session state initialization ──
if "page" not in st.session_state:
    st.session_state.page = "home"
if "continent" not in st.session_state:
    st.session_state.continent = None
if "selected_country" not in st.session_state:
    st.session_state.selected_country = None
if "country" not in st.session_state:
    st.session_state.country = None
if "live_data" not in st.session_state:
    st.session_state.live_data = {}
if "compare_c1" not in st.session_state:
    st.session_state.compare_c1 = None
if "compare_c2" not in st.session_state:
    st.session_state.compare_c2 = None
if "support_tab" not in st.session_state:
    st.session_state.support_tab = "safety" 

if st.session_state.page == "home":
    st.markdown('<div id="top"></div>', unsafe_allow_html=True)
    # ── Fetch live World Bank data (cached 1hr) ──
    with st.spinner("🌐 Fetching World Bank data..."):
        live = fetch_all_live()

    api_ok = any(len(v) > 0 for v in live.values())
    if api_ok:
        n_countries = max(len(v) for v in live.values())
        st.markdown(
            f'<div style="background:rgba(16,185,129,.1);border:1px solid rgba(16,185,129,.3);'
            f'border-radius:10px;padding:.5rem 1rem;margin-bottom:1rem;font-size:.78rem;color:#A7F3D0;">'
            f'✅ World Bank data loaded — {n_countries} countries · Last updated {datetime.now().strftime("%H:%M")} UTC</div>',
            unsafe_allow_html=True)


    st.markdown("""
    <div class="hero">
      <div class="hero-title">Women's Empowerment<br>Across the World</div>
      <div class="hero-sub">131 years is the forecast. Change the forecast.<br>Every number here is a woman.</div>
    </div>
    """, unsafe_allow_html=True)

    # ── Search Bar + Compare Button ──
    all_countries_list = sorted(COUNTRY_DATA.keys())
    search_col, compare_col = st.columns([3, 1])
    with search_col:
        search_query = st.selectbox(
            "🔍 Search for a country",
            options=[""] + all_countries_list,
            format_func=lambda x: "Search for a country..." if x == "" else x,
            label_visibility="collapsed",
            key="home_search"
        )
        if search_query:
            search_cont = next((c for c, v in CONTINENT_MAP.items() if search_query in v["countries"]), None)
            st.session_state.selected_country = search_query
            st.session_state.country = search_query
            if search_cont:
                st.session_state.continent = search_cont
            st.session_state.page = "country"
            st.rerun()
    with compare_col:
        if st.button("⚖️ Compare Two Countries", key="go_compare_hero", use_container_width=True):
            st.session_state.page = "compare_select"
            st.rerun()

    # ── Global Snapshot ──
    st.markdown('<div class="sec">🌐 The World at a Glance — Global Snapshot</div>', unsafe_allow_html=True)

    # Compute global averages
    def global_avg(key):
        vals = [v for v in live.get(key, {}).values() if v is not None]
        return round(sum(vals)/len(vals), 1) if vals else None

    g_labour    = global_avg("labour")
    g_parliament= global_avg("parliament")
    g_life      = global_avg("life")
    g_maternal  = global_avg("maternal")
    g_internet  = global_avg("internet")

    snap = [
        (f"{g_labour:.1f}%"     if g_labour     else "47.3%", "Female labour force globally",  "#7C3AED", "World Bank avg across all countries"),
        (f"{g_parliament:.1f}%" if g_parliament  else "26.5%", "Women in parliament",           "#E8426A", "IPU / World Bank — growing from 11% in 1995"),
        (f"{g_life:.1f} yrs"    if g_life        else "74.2 yrs","Female life expectancy",     "#10B981", "Women live ~5 years longer than men globally"),
        (f"{g_maternal:.0f}/100k"if g_maternal   else "87/100k","Maternal mortality",           "#F59E0B", "95% of deaths occur in low-income countries"),
        (f"{g_internet:.1f}%"   if g_internet    else "63.0%", "Internet access (female)",     "#3B82F6", "Digital access = economic + social opportunity"),
        ("131 years",                                            "To close gender gap fully",   "#EC4899", "At current rate of progress — WEF 2024"),
    ]
    s_cols = st.columns(3)
    for si,(num,lbl,color,detail) in enumerate(snap):
        with s_cols[si%3]:
            st.markdown(
                '<div style="background:rgba(17,28,46,0.90);border:1.5px solid rgba(167,139,250,0.2);backdrop-filter:blur(8px);'
                'border-top:3px solid ' + color + ';border-radius:14px;padding:1rem 1.1rem;margin-bottom:.6rem;box-shadow:0 2px 8px rgba(0,0,0,.35);">'
                '<div style="font-family:Merriweather,serif;font-size:1.8rem;font-weight:900;color:' + color + ';">' + num + '</div>'
                '<div style="font-size:.65rem;color:#94A3B8;text-transform:uppercase;letter-spacing:.07em;margin:.25rem 0;">' + lbl + '</div>'
                '<div style="font-size:.75rem;color:#94A3B8;line-height:1.6;">' + detail + '</div>'
                '</div>', unsafe_allow_html=True)

    # ── Country Ranking — Female Parliament ──
    parl_live = live.get("parliament", {})
    if parl_live:
        top_parl = sorted(parl_live.items(), key=lambda x: x[1], reverse=True)[:15]
        pmax = top_parl[0][1]; pmin = top_parl[-1][1]; prange = max(pmax-pmin,1)
        medals = ["🥇","🥈","🥉"]
        rank_html = '<div style="background:rgba(17,28,46,0.85);border:1.5px solid #FECDD3;border-radius:16px;padding:1.2rem 1.5rem;margin-bottom:.8rem;box-shadow:0 2px 8px rgba(0,0,0,.35);">'
        rank_html += '<div style="font-size:.62rem;color:#94A3B8;text-transform:uppercase;letter-spacing:.1em;margin-bottom:.8rem;">Top 15 countries · World Bank data</div>'
        for ri,(name,val) in enumerate(top_parl):
            bw = int(((val-pmin)/prange)*80)+20
            medal = medals[ri] if ri<3 else f"#{ri+1}"
            rank_html += ('<div style="display:flex;align-items:center;gap:.7rem;margin-bottom:.45rem;">'
                '<span style="min-width:28px;font-size:.82rem;">' + medal + '</span>'
                '<span style="flex:1;font-size:.78rem;color:#CBD5E1;font-weight:600;">' + name + '</span>'
                '<div style="width:130px;background:rgba(30,41,59,0.80);border-radius:20px;height:7px;overflow:hidden;">'
                '<div style="width:' + str(bw) + '%;height:100%;border-radius:20px;background:linear-gradient(90deg,#BE185D,#E8426A,#F9A8D4);"></div></div>'
                '<span style="min-width:42px;text-align:right;font-family:Merriweather,serif;font-size:.85rem;font-weight:700;color:#BE185D;">' + f"{val:.1f}%" + '</span>'
                '</div>')
        rank_html += '</div>'
        st.markdown(rank_html, unsafe_allow_html=True)


    # ── Labour Force Ranking ──
    lab_live = live.get("labour", {})
    if lab_live:
        top_lab = sorted(lab_live.items(), key=lambda x: x[1], reverse=True)[:15]
        lmax = top_lab[0][1]; lmin = top_lab[-1][1]; lrange = max(lmax-lmin,1)
        lab_html = '<div style="background:rgba(17,28,46,0.85);border:1.5px solid #DDD6FE;border-radius:16px;padding:1.2rem 1.5rem;margin-bottom:.8rem;box-shadow:0 2px 8px rgba(0,0,0,.35);">'
        lab_html += '<div style="font-size:.62rem;color:#94A3B8;text-transform:uppercase;letter-spacing:.1em;margin-bottom:.8rem;">Top 15 countries · World Bank data</div>'
        for ri,(name,val) in enumerate(top_lab):
            bw = int(((val-lmin)/lrange)*80)+20
            medal = medals[ri] if ri<3 else f"#{ri+1}"
            lab_html += ('<div style="display:flex;align-items:center;gap:.7rem;margin-bottom:.45rem;">'
                '<span style="min-width:28px;font-size:.82rem;">' + medal + '</span>'
                '<span style="flex:1;font-size:.78rem;color:#CBD5E1;font-weight:600;">' + name + '</span>'
                '<div style="width:130px;background:rgba(30,41,59,0.80);border-radius:20px;height:7px;overflow:hidden;">'
                '<div style="width:' + str(bw) + '%;height:100%;border-radius:20px;background:linear-gradient(90deg,#4338CA,#7C3AED,#A78BFA);"></div></div>'
                '<span style="min-width:42px;text-align:right;font-family:Merriweather,serif;font-size:.85rem;font-weight:700;color:#6D28D9;">' + f"{val:.1f}%" + '</span>'
                '</div>')
        lab_html += '</div>'
        st.markdown(lab_html, unsafe_allow_html=True)

    # ── Empowered vs Unempowered — Global Count ──
    st.markdown('<div class="sec">🌐 How Many Women Are Empowered — Right Now?</div>', unsafe_allow_html=True)

    # Calculate from COUNTRY_DATA
    POP_F_MAP = {
        "China":706,"India":697,"United States":168,"Indonesia":138,"Pakistan":115,
        "Brazil":108,"Nigeria":107,"Bangladesh":83,"Russia":77,"Ethiopia":66,
        "Mexico":66,"Egypt":52,"DR Congo":51,"Philippines":55,"Vietnam":49,
        "Iran":43,"Turkey":42,"Germany":43,"Thailand":36,"United Kingdom":34,
        "France":34,"Tanzania":32,"South Africa":30,"Kenya":28,"Myanmar":27,
        "South Korea":26,"Colombia":26,"Spain":24,"Uganda":24,"Algeria":23,
        "Argentina":23,"Sudan":23,"Iraq":21,"Ukraine":22,"Afghanistan":20,
        "Poland":20,"Saudi Arabia":18,"Canada":19,"Yemen":16,"Peru":17,
        "Angola":17,"Ghana":16,"Mozambique":16,"Australia":13,"Ivory Coast":14,
        "Niger":13,"Venezuela":16,"Nepal":15,"Cameroon":13,"Mali":11,
        "Romania":10,"Syria":10,"Chile":10,"Kazakhstan":10,"Guatemala":9,
        "Zimbabwe":8,"Ecuador":9,"Cambodia":8,"Somalia":8,"Senegal":9,
        "Bolivia":6,"Belgium":6,"Sweden":5,"Portugal":5,"Czech Republic":5,
        "Rwanda":7,"Haiti":6,"Tunisia":6,"Jordan":5,"Azerbaijan":5,
        "Honduras":5,"Papua New Guinea":5,"Tajikistan":5,"Laos":4,"Sierra Leone":4,
        "Libya":4,"Nicaragua":4,"El Salvador":4,"Kyrgyzstan":4,"Turkmenistan":3,
        "Singapore":3,"Denmark":3,"Finland":3,"Norway":3,"New Zealand":3,
        "Ireland":3,"Lebanon":3,"Oman":2,"Kuwait":2,"Panama":2,
        "Mongolia":2,"Armenia":2,"Jamaica":2,"Qatar":2,"Bahrain":1,
    }
    def _fpop(name): return POP_F_MAP.get(name, 3)
    def _wef(cd): 
        try: return float(cd.get("wef","0"))
        except: return 0.0

    _emp_countries   = [(n,_wef(d)) for n,d in COUNTRY_DATA.items() if _wef(d) >= 0.72]
    _part_countries  = [(n,_wef(d)) for n,d in COUNTRY_DATA.items() if 0.60 <= _wef(d) < 0.72]
    _unemp_countries = [(n,_wef(d)) for n,d in COUNTRY_DATA.items() if 0.0 < _wef(d) < 0.60]

    _emp_pop   = sum(_fpop(n) for n,_ in _emp_countries)
    _part_pop  = sum(_fpop(n) for n,_ in _part_countries)
    _unemp_pop = sum(_fpop(n) for n,_ in _unemp_countries)
    _total_pop = _emp_pop + _part_pop + _unemp_pop

    _emp_pct   = _emp_pop / _total_pop * 100
    _part_pct  = _part_pop / _total_pop * 100
    _unemp_pct = _unemp_pop / _total_pop * 100

    _bottom5 = sorted(_unemp_countries, key=lambda x: x[1])[:5]
    _top5    = sorted(_emp_countries,   key=lambda x: x[1], reverse=True)[:5]

    # Big number cards
    emp_cols = st.columns(3)
    _cards = [
        (_emp_pop,  len(_emp_countries),  _emp_pct,  "Empowered Women",   "WEF score ≥ 0.72 · Strong rights, pay, and political voice",  "#10B981", "✅"),
        (_part_pop, len(_part_countries), _part_pct, "Partially Empowered","WEF score 0.60–0.72 · Progress made but gaps remain",          "#F59E0B", "⚠️"),
        (_unemp_pop,len(_unemp_countries),_unemp_pct,"Unempowered Women", "WEF score < 0.60 · Severe inequality in rights, work & safety", "#E8426A", "🔴"),
    ]
    for ci, (pop_m, n_countries, pct, label, detail, color, icon) in enumerate(_cards):
        with emp_cols[ci]:
            st.markdown(
                f'''<div style="background:rgba(17,28,46,0.85);border:1px solid {color}33;
                border-top:4px solid {color};border-radius:16px;padding:1.4rem 1.5rem;text-align:center;margin-bottom:.6rem;">
                <div style="font-size:1.6rem;margin-bottom:.4rem;">{icon}</div>
                <div style="font-family:Merriweather,serif;font-size:2.4rem;font-weight:900;color:{color};line-height:1;">~{pop_m:,.0f}M</div>
                <div style="font-size:.65rem;color:#94A3B8;text-transform:uppercase;letter-spacing:.1em;margin:.4rem 0 .2rem;">women</div>
                <div style="font-family:Merriweather,serif;font-size:1.1rem;font-weight:700;color:white;margin-bottom:.3rem;">{label}</div>
                <div style="font-size:.7rem;color:#94A3B8;line-height:1.6;margin-bottom:.8rem;">{detail}</div>
                <div style="background:{color}22;border-radius:20px;padding:.25rem .7rem;display:inline-block;">
                <span style="font-size:.75rem;font-weight:700;color:{color};">{pct:.1f}% of women · {n_countries} countries</span>
                </div></div>''', unsafe_allow_html=True)

    # Stacked bar
    bar_w_emp  = f"{_emp_pct:.1f}"
    bar_w_part = f"{_part_pct:.1f}"
    bar_w_unemp= f"{_unemp_pct:.1f}"
    st.markdown(
        f'''<div style="margin:.4rem 0 .8rem;">
        <div style="display:flex;height:28px;border-radius:20px;overflow:hidden;gap:2px;">
          <div style="width:{bar_w_emp}%;background:linear-gradient(90deg,#059669,#10B981);display:flex;align-items:center;justify-content:center;">
            <span style="font-size:.68rem;font-weight:700;color:white;">{bar_w_emp}%</span></div>
          <div style="width:{bar_w_part}%;background:linear-gradient(90deg,#B45309,#F59E0B);display:flex;align-items:center;justify-content:center;">
            <span style="font-size:.68rem;font-weight:700;color:white;">{bar_w_part}%</span></div>
          <div style="width:{bar_w_unemp}%;background:linear-gradient(90deg,#9F1239,#E8426A);display:flex;align-items:center;justify-content:center;">
            <span style="font-size:.68rem;font-weight:700;color:white;">{bar_w_unemp}%</span></div>
        </div>
        <div style="display:flex;gap:1.2rem;margin-top:.5rem;">
          <span style="font-size:.68rem;color:#10B981;">● Empowered</span>
          <span style="font-size:.68rem;color:#F59E0B;">● Partially Empowered</span>
          <span style="font-size:.68rem;color:#E8426A;">● Unempowered</span>
        </div></div>''', unsafe_allow_html=True)

    # Top empowered & bottom unempowered
    _col_a, _col_b = st.columns(2)
    with _col_a:
        _top_html = '<div style="background:rgba(16,185,129,.06);border:1px solid rgba(16,185,129,.2);border-radius:14px;padding:1rem 1.3rem;">'
        _top_html += '<div style="font-size:.62rem;color:#10B981;text-transform:uppercase;letter-spacing:.1em;margin-bottom:.7rem;font-weight:700;">🏆 Most Empowered Countries</div>'
        for i,(name,score) in enumerate(_top5):
            medals = ["🥇","🥈","🥉","#4","#5"]
            _top_html += (f'<div style="display:flex;align-items:center;gap:.6rem;margin-bottom:.4rem;">'
                f'<span style="font-size:.82rem;">{medals[i]}</span>'
                f'<span style="flex:1;font-size:.78rem;color:#E2E8F0;">{name}</span>'
                f'<span style="font-family:Merriweather,serif;font-size:.85rem;font-weight:700;color:#10B981;">{score:.3f}</span>'
                f'</div>')
        _top_html += '</div>'
        st.markdown(_top_html, unsafe_allow_html=True)

    with _col_b:
        _bot_html = '<div style="background:rgba(232,66,106,.06);border:1px solid rgba(232,66,106,.2);border-radius:14px;padding:1rem 1.3rem;">'
        _bot_html += '<div style="font-size:.62rem;color:#E8426A;text-transform:uppercase;letter-spacing:.1em;margin-bottom:.7rem;font-weight:700;">🔴 Most Unempowered Countries</div>'
        for i,(name,score) in enumerate(_bottom5):
            _bot_html += (f'<div style="display:flex;align-items:center;gap:.6rem;margin-bottom:.4rem;">'
                f'<span style="font-size:.82rem;color:#E8426A;">#{i+1}</span>'
                f'<span style="flex:1;font-size:.78rem;color:#E2E8F0;">{name}</span>'
                f'<span style="font-family:Merriweather,serif;font-size:.85rem;font-weight:700;color:#E8426A;">{score:.3f}</span>'
                f'</div>')
        _bot_html += '</div>'
        st.markdown(_bot_html, unsafe_allow_html=True)

    st.markdown(
        '<div style="background:rgba(17,28,46,0.85);border-left:3px solid #C4B5FD;border-radius:12px;'
        'padding:.8rem 1.1rem;margin:.5rem 0 .5rem;font-size:.78rem;color:#94A3B8;line-height:1.75;">'
        '<b style="color:white;">What does this mean?</b> Nearly <b style="color:#E8426A;">400 million women</b> live in countries where they face severe inequality in jobs, safety, and political rights. '
        'Another <b style="color:#F59E0B;">2.6 billion</b> are making progress but still face real barriers. Only <b style="color:#10B981;">1 in 5 women</b> lives in a country where gender equality is close to achieved.'
        '</div>', unsafe_allow_html=True)

    # ── Where Do Women Earn the Most? — Continent Income Section ──
    st.markdown('<div class="sec">💰 Where Do Women Earn the Most?</div>', unsafe_allow_html=True)

    CONTINENT_INCOME = [
        ("North America", "$54,210", 100,  "#10B981", "🌎", "Canada, USA, Mexico lead"),
        ("Oceania",       "$53,100",  93,  "#0D9488", "🌏", "Australia & NZ drive high avg"),
        ("Europe",        "$51,800",  87,  "#3B82F6", "🌍", "Nordic nations at the top"),
        ("Asia",          "$50,940",  79,  "#7C3AED", "🌏", "Wide gap between sub-regions"),
        ("South America", "$49,800",  72,  "#E8426A", "🌎", "Growing parity momentum"),
        ("Africa",        "$38,450",  51,  "#EC4899", "🌍", "Informal economy dominant"),
    ]

    HOW_WOMEN_WORK = [
        ("Full-time",     26.0, "linear-gradient(90deg,#7C3AED,#C4B5FD)", "#C4B5FD"),
        ("Part-time",     25.1, "linear-gradient(90deg,#BE185D,#F472B6)", "#F472B6"),
        ("Self-employed", 24.5, "linear-gradient(90deg,#B45309,#FBBF24)", "#FBBF24"),
        ("Unemployed",    24.5, "linear-gradient(90deg,#0F766E,#2DD4BF)", "#2DD4BF"),
    ]

    medals = ["🥇","🥈","🥉","#4","#5","#6"]

    inc_col1, inc_col2 = st.columns([3, 2])

    with inc_col1:
        bar_html = (
            '<div style="background:rgba(17,28,46,0.90);border:1.5px solid rgba(167,139,250,0.2);backdrop-filter:blur(8px);'
            'border-radius:16px;padding:1.4rem 1.6rem;">'
            '<div style="font-size:.62rem;color:#94A3B8;text-transform:uppercase;'
            'letter-spacing:.1em;margin-bottom:1rem;">Avg Annual Income by Continent</div>'
        )
        for i, (cont_name, income, pct, color, emoji, note) in enumerate(CONTINENT_INCOME):
            rank = medals[i]
            bar_html += (
                '<div style="display:flex;align-items:center;gap:.6rem;margin-bottom:.9rem;">'
                '<div style="width:28px;text-align:center;font-size:.78rem;color:#94A3B8;flex-shrink:0;">' + rank + '</div>'
                '<div style="width:120px;font-size:.8rem;font-weight:600;flex-shrink:0;color:white;">' + cont_name + '</div>'
                '<div style="flex:1;height:7px;background:rgba(17,28,46,0.85);border-radius:4px;overflow:hidden;">'
                '<div style="width:' + str(pct) + '%;height:100%;border-radius:4px;background:linear-gradient(90deg,' + color + '99,' + color + ');"></div></div>'
                '<div style="width:60px;text-align:right;font-size:.82rem;font-weight:700;color:' + color + ';flex-shrink:0;">' + income + '</div>'
                '</div>'
            )
        bar_html += '</div>'
        st.markdown(bar_html, unsafe_allow_html=True)

        # Insight box
        st.markdown(
            '<div style="background:linear-gradient(135deg,rgba(16,185,129,.1),rgba(59,130,246,.08));'
            'border-left:3px solid #10B981;border-radius:12px;padding:.9rem 1.1rem;margin-top:.6rem;">'
            '<div style="font-size:.82rem;color:#CBD5E1;line-height:1.65;">'
            '<b style="color:white;">North America</b> leads at <b style="color:#10B981;">$54,210</b> — '
            "that's <b style='color:white;'>1.4x more</b> than <b style='color:#EC4899;'>Africa</b> ($38,450). "
            'Your continent of birth remains one of the strongest predictors of economic outcomes for women worldwide.'
            '</div></div>', unsafe_allow_html=True)

    with inc_col2:
        work_html = (
            '<div style="background:rgba(17,28,46,0.90);border:1.5px solid rgba(167,139,250,0.2);backdrop-filter:blur(8px);'
            'border-radius:16px;padding:1.4rem 1.6rem;margin-bottom:.8rem;">'
            '<div style="font-size:.62rem;color:#94A3B8;text-transform:uppercase;'
            'letter-spacing:.1em;margin-bottom:1rem;">How Women Work — Global</div>'
        )
        for label, pct, grad, val_color in HOW_WOMEN_WORK:
            work_html += (
                '<div style="display:flex;align-items:center;gap:.6rem;margin-bottom:1rem;">'
                '<div style="width:100px;font-size:.8rem;font-weight:600;color:white;flex-shrink:0;">' + label + '</div>'
                '<div style="flex:1;height:6px;background:rgba(17,28,46,0.85);border-radius:4px;overflow:hidden;">'
                '<div style="width:' + str(pct) + '%;height:100%;border-radius:4px;background:' + grad + ';"></div></div>'
                '<div style="width:40px;text-align:right;font-size:.82rem;font-weight:700;color:' + val_color + ';flex-shrink:0;">' + f"{pct}%" + '</div>'
                '</div>'
            )
        work_html += '</div>'
        st.markdown(work_html, unsafe_allow_html=True)

        # Work type insight
        st.markdown(
            '<div style="background:rgba(124,58,237,.1);border-left:3px solid #7C3AED;'
            'border-radius:12px;padding:.9rem 1.1rem;">'
            '<div style="font-size:.8rem;color:#DDD6FE;line-height:1.65;">'
            '<b style="color:white;">Full-time</b> is the most common work type globally. '
            'North America leads in full-time employment rates, while Africa has the highest '
            'self-employment share among women.'
            '</div></div>', unsafe_allow_html=True)

    # Stat pills row
    pill_cols = st.columns(4)
    pills = [
        ("$54,210", "Highest — North America", "#10B981", "Women in North America earn the most — driven by the US & Canada's high-wage economies."),
        ("$38,450", "Lowest — Africa",         "#EC4899", "African women earn the least globally, largely due to informal work & limited job access."),
        ("7",       "Continents Tracked",       "#7C3AED", "This dashboard covers all 7 continents — every region where women live and work."),
        ("1.4×",    "Income Gap Top vs Bottom", "#F59E0B", "A woman born in North America earns 1.4× more than one born in Africa — just by geography."),
    ]
    for pi, (val, lbl, color, explain) in enumerate(pills):
        pill_cols[pi].markdown(
            '<div style="background:rgba(17,28,46,0.85);border:1px solid ' + color + '33;'
            'border-top:2px solid ' + color + ';border-radius:12px;padding:.9rem 1rem;'
            'text-align:center;margin-bottom:.9rem;">'
            '<div style="font-family:Merriweather,serif;font-size:1.4rem;font-weight:900;color:' + color + ';">' + val + '</div>'
            '<div style="font-size:.65rem;color:#94A3B8;text-transform:uppercase;letter-spacing:.08em;margin-top:.25rem;">' + lbl + '</div>'
            '<div style="font-size:.7rem;color:#64748B;line-height:1.55;margin-top:.5rem;text-align:left;">' + explain + '</div>'
            '</div>', unsafe_allow_html=True)

    # ── Support Page Button ──
    st.markdown("<br>", unsafe_allow_html=True)
    col_help_l, col_help_c, col_help_r = st.columns([1,2,1])
    with col_help_c:
        if st.button("💜 Support & Help for Women in Need", key="go_support", use_container_width=True):
            st.session_state.page = "support"
            st.rerun()
    st.markdown("<br>", unsafe_allow_html=True)

    # ── Explore by Continent ──
    st.markdown("""
    <div class="sec">🗺️ Choose Your Region — Every Corner of the World</div>
    <div style="font-size:.83rem;color:#64748B;margin-bottom:.9rem;">
      Click any continent to explore all countries with data + 2034 predictions.
    </div>
    """, unsafe_allow_html=True)

    cont_cols = st.columns(3)
    for ci, (cont, cfg) in enumerate(CONTINENT_REAL.items()):
        col = cont_cols[ci % 3]
        color = cfg["color"]
        # Use updated data if available, else fallback
        live_lab  = f"{global_avg('labour'):.1f}%" if api_ok else cfg["labour"]
        live_parl = f"{global_avg('parliament'):.1f}%" if api_ok else cfg["parliament"]
        card_html = (
            '<div class="region-card" style="border-color:' + color + '33;border-top:3px solid ' + color + ';">' +
            '<div class="region-emoji">' + cfg["emoji"] + '</div>' +
            '<div class="region-name">' + cont + '</div>' +
            '<div class="region-tagline">' + cfg["tagline"] + '</div>' +
            '<div class="region-stat"><span class="stat-key">Female Labour Force</span><span class="stat-val" style="color:' + color + ';">' + cfg["labour"] + '</span></div>' +
            '<div class="region-stat"><span class="stat-key">Women in Parliament</span><span class="stat-val" style="color:#F9A8D4;">' + cfg["parliament"] + '</span></div>' +
            '<div class="region-stat"><span class="stat-key">Maternal Mortality</span><span class="stat-val" style="color:#FCA5A5;">' + cfg["maternal"] + '</span></div>' +
            '<div class="region-stat"><span class="stat-key">Life Expectancy (F)</span><span class="stat-val" style="color:#A7F3D0;">' + cfg["life"] + '</span></div>' +
            '<div class="click-hint" style="color:' + color + ';">Click to explore countries →</div>' +
            '</div>'
        )
        col.markdown(card_html, unsafe_allow_html=True)
        with col:
            if st.button("Explore " + cont, key="cont_" + cont, use_container_width=True):
                st.session_state.continent = cont
                st.session_state.page = "continent"
                st.session_state.live_data = live
                st.rerun()

    # ── Global facts ──
    st.markdown('<div class="sec">📌 Realities That Should Shock You</div>', unsafe_allow_html=True)
    facts = [
        ("💰 Pay gap","Women globally earn 23% less than men. At current pace, the economic gender gap will take 169 years to close.","#7C3AED"),
        ("🏥 Maternal health","287,000 women die each year from preventable causes during childbirth. 95% occur in low-income countries.","#E8426A"),
        ("📚 Education","Girls' secondary completion rose from 40% to 65% globally since 2000 — but 130M girls are still out of school.","#F59E0B"),
        ("💼 Economic power","Equal female participation could increase global GDP by $28 trillion — a 26% boost — by 2025 (McKinsey).","#10B981"),
        ("🏛️ Politics","Only 26 countries have had a female head of state. At current trends, parliament parity won't come until 2063.","#3B82F6"),
        ("🔒 Violence","1 in 3 women has experienced physical or sexual violence. In conflict zones, it is used systematically as a weapon.","#EC4899"),
    ]
    f_cols = st.columns(2)
    for fi,(title,text,color) in enumerate(facts):
        with f_cols[fi%2]:
            st.markdown(
                '<div style="background:rgba(17,28,46,0.85);border-left:3px solid ' + color + ';'
                'border-radius:12px;padding:.9rem 1.1rem;margin-bottom:.7rem;">'
                '<div style="font-size:.8rem;font-weight:700;color:white;margin-bottom:.3rem;">' + title + '</div>'
                '<div style="font-size:.76rem;color:#94A3B8;line-height:1.7;">' + text + '</div>'
                '</div>', unsafe_allow_html=True)

    # ── YOUR REFERENCE GUIDE ──
    st.markdown('<div class="sec">📖 Your Reference Guide</div>', unsafe_allow_html=True)


    REF_GUIDE = [
        # ── Core Metrics ──────────────────────────────────────────────────────────
        ("WEF Score", "#C4B5FD",
         "WEF Global Gender Gap Index — equality across economic participation, education, health & political empowerment. 1.0 = full parity. Iceland leads; Afghanistan lowest.",
         {"0.0 – 0.60": ("Large gap — systemic inequality across most areas.", "#E8426A"),
          "0.60 – 0.70": ("Moderate gap — progress made, significant barriers remain.", "#F59E0B"),
          "0.70 – 0.80": ("Good — strong in most areas, a few gaps persist.", "#10B981"),
          "0.80 – 1.0":  ("Near parity — Nordic-level equality.", "#A7F3D0")}),

        ("Maternal Mortality (per 100k)", "#FCA5A5",
         "Women dying in pregnancy or childbirth per 100,000 births. Almost all deaths are preventable — a direct measure of healthcare quality for women.",
         {"0 – 30":    ("Excellent — world-class healthcare.", "#A7F3D0"),
          "30 – 100":  ("Good — near UN SDG target of 70.", "#10B981"),
          "100 – 300": ("Concerning — gaps in access or quality.", "#F59E0B"),
          "300+":      ("Critical — urgent healthcare investment needed.", "#E8426A")}),

        ("Female Labour Force Participation (%)", "#A7F3D0",
         "Working-age women (15+) employed or job-seeking. High numbers don't always mean good jobs — informal work in agriculture or domestic care isn't captured properly. World average: 47%.",
         {"Below 30%": ("Very low — legal, cultural or structural barriers block entry.", "#E8426A"),
          "30 – 50%":  ("Below average — improving but gaps remain.", "#F59E0B"),
          "50 – 65%":  ("Good — women economically active and contributing.", "#10B981"),
          "65%+":      ("High — women deeply integrated in the labour market.", "#A7F3D0")}),

        ("Gender Pay Gap (%)", "#FDE68A",
         "How much less women earn vs men for equivalent work. 23% gap = women earn $0.77 per $1. Lower is better; 0 = equal pay.",
         {"0 – 10%":  ("Near equal pay — strong equity.", "#A7F3D0"),
          "10 – 25%": ("Moderate gap — structural inequality present.", "#F59E0B"),
          "25%+":     ("Large gap — significant wage discrimination.", "#E8426A")}),

        ("Women in Parliament (%)", "#F9A8D4",
         "Share of national parliament seats held by women. More women in legislature = stronger healthcare, education & anti-violence laws. Global avg ~26%; UN target: 30%+.",
         {"0 – 10%":  ("Severely underrepresented — near absent from lawmaking.", "#E8426A"),
          "10 – 25%": ("Below average — present but far from parity.", "#F59E0B"),
          "25 – 40%": ("Approaching UN target — gender-responsive policy more likely.", "#10B981"),
          "40%+":     ("Near parity — women have strong political voice.", "#A7F3D0")}),

        ("GDP per Capita (USD)", "#FDE68A",
         "Average economic output per person. Proxy for national capacity to invest in healthcare, education & social services. Wealth alone doesn't guarantee equality.",
         {"Below $2,000":      ("Low income — basic services scarce; women bear disproportionate burden.", "#E8426A"),
          "$2,000 – $12,000":  ("Middle income — improving but gender gaps persist.", "#F59E0B"),
          "$12,000 – $40,000": ("Upper-middle / high income — better gender outcomes generally.", "#10B981"),
          "$40,000+":          ("Very high income — strong access to healthcare and education.", "#A7F3D0")}),

        ("Female Life Expectancy (yrs)", "#BAE6FD",
         "Years a woman born today is expected to live. Women globally outlive men by ~5 yrs. Low expectancy = poor nutrition, unsafe childbirth, or weak healthcare.",
         {"Below 65": ("Very low — disease burden, poor healthcare or conflict.", "#E8426A"),
          "65 – 75":  ("Below global average of 74 — improving.", "#F59E0B"),
          "75 – 82":  ("Good — strong healthcare and nutrition.", "#10B981"),
          "82+":      ("Excellent — among world's highest longevity.", "#A7F3D0")}),

        ("Female University Enrolment (%)", "#A7F3D0",
         "University-age women enrolled in higher education. In many regions women now outnumber men at university — but this doesn't automatically translate to equal careers or pay.",
         {"Below 15%": ("Very low — major barriers to higher education.", "#E8426A"),
          "15 – 40%":  ("Growing access but below parity.", "#F59E0B"),
          "40 – 55%":  ("Near parity — women well-represented.", "#10B981"),
          "55%+":      ("Women outnumber men in enrolment — employment barriers may still apply.", "#A7F3D0")}),

        # ── Structural & Systemic ─────────────────────────────────────────────────
        ("Motherhood Penalty", "#EC4899",
         "Earnings and career loss women suffer after having children — lower wages, fewer promotions, broken career tracks. Accounts for up to 80% of the gender pay gap in OECD countries. Men typically receive a fatherhood bonus instead.",
         {"Mild < 5% loss":    ("Good parental leave & childcare support in place.", "#A7F3D0"),
          "Moderate 5–20%":   ("Structural penalty — childcare costs and career breaks compound.", "#F59E0B"),
          "Severe 20%+":      ("Women effectively penalised for having children.", "#E8426A")}),

        ("Informal Economy", "#F59E0B",
         "Work with no contracts, protections or pension — farming, domestic labour, street trade. 70%+ of women in low-income countries work informally, making them invisible to statistics and unprotected by law.",
         {"High informality":  ("Labour participation figures are inflated — job quality is poor.", "#E8426A"),
          "Low informality":   ("Most women in formal, measurable, protected employment.", "#10B981")}),

        ("Kafala System", "#F97316",
         "Gulf-state sponsorship system tying a migrant worker's legal status to their employer. Female domestic workers cannot leave without employer permission — millions have no legal recourse if abused.",
         {"Active in":  ("Qatar, UAE, Saudi Arabia, Kuwait, Bahrain, Oman, Jordan, Lebanon.", "#F97316"),
          "Key impact": ("Workers cannot quit, move jobs or leave the country without sponsor approval.", "#E8426A")}),

        ("Education–Employment Paradox", "#C4B5FD",
         "When female university enrolment is high but labour force participation remains low. Seen in Iran, Algeria, Jordan — proof that education alone isn't enough when cultural norms, legal barriers and lack of childcare still block careers.",
         {"Gap > 15 pts":   ("High paradox — structural barriers actively blocking educated women.", "#E8426A"),
          "Gap 5 – 15 pts": ("Moderate — policy intervention needed.", "#F59E0B"),
          "Gap < 5 pts":    ("Broadly balanced — education and employment aligned.", "#10B981"),
          "Labour > Uni":   ("Reversed — women work informally without higher education.", "#A7F3D0")}),

        ("Child Marriage & Early Fertility Risk", "#E8426A",
         "Risk flag where low female literacy and high early fertility intersect. Girls without secondary education are 6× more likely to marry before 18 (UNICEF) — creating cycles of poverty, health risk and lost potential.",
         {"High Risk":     ("Low literacy + high early fertility — cycle is active.", "#E8426A"),
          "Moderate Risk": ("Some barriers remain; progress underway but fragile.", "#F59E0B"),
          "Low Risk":      ("Girls completing secondary school — cycle broken.", "#10B981")}),

        ("Femicide", "#E8426A",
         "Killing of a woman because of her gender — the most extreme form of gender-based violence. Rooted in systemic misogyny, not general crime rates. Latin America has world's highest rates.",
         {"Highest prevalence": ("Latin America & Caribbean — Honduras, El Salvador, Brazil.", "#E8426A"),
          "Also tracked in":    ("Sub-Saharan Africa, South Asia, parts of Eastern Europe.", "#F59E0B")}),

        # ── Policy & Frameworks ──────────────────────────────────────────────────
        ("Regional Rank (WEF)", "#A7F3D0",
         "Country's position within its continent by WEF score. A country may rank 40th globally but 2nd in its region — context matters as much as the raw number.",
         {"Top third":    ("Regional leader — a model for neighbouring countries.", "#10B981"),
          "Middle third": ("Average for the region — progress is achievable.", "#F59E0B"),
          "Bottom third": ("Lags behind regional peers — structural challenges significant.", "#E8426A")}),

        ("Gender / Electoral Quota", "#10B981",
         "Law requiring a minimum % of women on candidate lists or in parliament. Used in 130+ countries. Rwanda (61%) and Bolivia show it works at breaking cycles of structural exclusion.",
         {"Reserved seats":   ("Fixed parliament seats set aside for women by law.", "#10B981"),
          "Candidate quotas": ("Parties must field minimum % of female candidates (30–50%).", "#10B981"),
          "Voluntary quotas": ("Parties self-impose gender targets — no legal requirement.", "#A7F3D0")}),

        ("SDG 5 — Gender Equality", "#3B82F6",
         "UN Sustainable Development Goal 5 — agreed by 193 countries in 2015, deadline 2030. The global standard governments are held to on gender equality.",
         {"5.1 End Discrimination":  ("Equal laws on property, inheritance and marriage.", "#3B82F6"),
          "5.2 End Violence":        ("Eliminate domestic violence, trafficking and exploitation.", "#E8426A"),
          "5.3 End Child Marriage":  ("No child marriages or FGM by 2030.", "#F59E0B"),
          "5.4 Value Unpaid Work":   ("Women do 3× more unpaid care work — governments must act.", "#A7F3D0"),
          "5.5 Equal Leadership":    ("30%+ women in parliament and boardrooms.", "#F9A8D4"),
          "5.6 Reproductive Rights": ("Women control their own health and family decisions.", "#FCA5A5"),
          "5.c Equal Pay Laws":      ("Mandatory equal pay legislation and enforcement.", "#FDE68A")}),
    ]

    # Display in a 2-column card grid — crisp card design
    ref_cols = st.columns(2)
    for ri, (term, color, desc, ranges) in enumerate(REF_GUIDE):
        with ref_cols[ri % 2]:
            range_html = ""
            for rng_label, (rng_meaning, rng_color) in ranges.items():
                range_html += (
                    '<div style="display:flex;align-items:center;gap:.5rem;margin-bottom:.45rem;">'
                    '<span style="background:' + rng_color + '18;color:' + rng_color + ';border:1.5px solid ' + rng_color + '55;'
                    'border-radius:8px;padding:.18rem 0;font-size:.63rem;font-weight:700;'
                    'width:90px;min-width:90px;display:inline-block;text-align:center;letter-spacing:.02em;">'
                    + rng_label + '</span>'
                    '<span style="font-size:.72rem;color:#94A3B8;line-height:1.5;">' + rng_meaning + '</span>'
                    '</div>'
                )
            st.markdown(
                '<div style="background:rgba(17,28,46,0.85);border:1px solid ' + color + '28;'
                'border-radius:16px;padding:1rem 1.2rem;margin-bottom:.8rem;'
                'box-shadow:0 4px 24px rgba(0,0,0,.25);">'
                '<div style="display:flex;align-items:center;gap:.5rem;margin-bottom:.5rem;">'
                '<div style="width:4px;height:1rem;border-radius:2px;background:' + color + ';flex-shrink:0;"></div>'
                '<div style="font-size:.85rem;font-weight:700;color:white;letter-spacing:.01em;">' + term + '</div>'
                '</div>'
                '<div style="font-size:.73rem;color:#94A3B8;line-height:1.6;margin-bottom:.7rem;'
                'padding-left:.6rem;">' + desc + '</div>'
                '<div style="border-top:1px solid rgba(224,231,255,0.15);padding-top:.6rem;">' + range_html + '</div>'
                '</div>',
                unsafe_allow_html=True)

    st.markdown('<div style="font-size:.68rem;color:#CBD5E1;text-align:center;margin-top:1.5rem;padding-top:1rem;border-top:1px solid rgba(56,189,248,0.15);">Data sources: World Bank Open Data · UN Women · WEF Global Gender Gap Report 2024 · WHO · IPU Parline Database</div>', unsafe_allow_html=True)

    # Back to top button
    st.markdown('<a href="#top" class="back-to-top" title="Back to top">↑</a>', unsafe_allow_html=True)


elif st.session_state.page == "continent":
    cont     = st.session_state.continent
    cfg_c    = CONTINENT_MAP[cont]
    all_ctry = cfg_c["countries"]
    color_c  = cfg_c["color"]
    emoji_c  = cfg_c["emoji"]

    b_col1, b_col2, b_col3 = st.columns([2, 2, 2])
    with b_col1:
        if st.button("← Back to Home", key="back_cont"):
            st.session_state.page = "home"
            st.rerun()
    with b_col3:
        if st.button("⚖️ Compare Two Countries", key="compare_from_cont", use_container_width=True):
            st.session_state.page = "compare_select"
            st.rerun()

    # Hero
    st.markdown(
        '<div style="background:linear-gradient(135deg,' + color_c + '22,rgba(13,10,30,.95));'
        'border:1px solid ' + color_c + '55;border-radius:20px;padding:1.8rem 2rem;margin-bottom:1.2rem;">'
        '<div style="font-size:2.8rem;margin-bottom:.4rem;">' + emoji_c + '</div>'
        '<div style="font-family:Merriweather,serif;font-size:2rem;font-weight:900;color:white;margin-bottom:.3rem;">' + cont + '</div>'
        '<div style="font-size:.82rem;color:#64748B;">' + str(len(all_ctry)) + ' countries — click any to explore real-world empowerment data</div>'
        '</div>', unsafe_allow_html=True)

    has_data = [c for c in all_ctry if c in COUNTRY_DATA]
    no_data  = [c for c in all_ctry if c not in COUNTRY_DATA and c != "No permanent population"]

    # ── Compute real regional stats from COUNTRY_DATA ──
    def safe_float(v):
        try: return float(str(v).replace("$","").replace(",","").replace("%","").strip())
        except: return None

    if has_data:
        wef_vals    = [safe_float(COUNTRY_DATA[c]["wef"])        for c in has_data if safe_float(COUNTRY_DATA[c]["wef"]) is not None]
        labour_vals = [safe_float(COUNTRY_DATA[c]["labour"])     for c in has_data if safe_float(COUNTRY_DATA[c]["labour"]) is not None]
        parl_vals   = [safe_float(COUNTRY_DATA[c]["parliament"]) for c in has_data if safe_float(COUNTRY_DATA[c]["parliament"]) is not None]
        mat_vals    = [safe_float(COUNTRY_DATA[c]["maternal"])   for c in has_data if safe_float(COUNTRY_DATA[c]["maternal"]) is not None]
        lit_vals    = [safe_float(COUNTRY_DATA[c]["literacy"])   for c in has_data if safe_float(COUNTRY_DATA[c]["literacy"]) is not None]
        gap_vals    = [safe_float(COUNTRY_DATA[c]["pay_gap"])    for c in has_data if safe_float(COUNTRY_DATA[c]["pay_gap"]) is not None]

        avg_wef    = round(sum(wef_vals)/len(wef_vals),3)     if wef_vals    else 0
        avg_labour = round(sum(labour_vals)/len(labour_vals),1) if labour_vals else 0
        avg_parl   = round(sum(parl_vals)/len(parl_vals),1)   if parl_vals   else 0
        avg_mat    = round(sum(mat_vals)/len(mat_vals),0)     if mat_vals    else 0
        avg_lit    = round(sum(lit_vals)/len(lit_vals),1)     if lit_vals    else 0
        avg_gap    = round(sum(gap_vals)/len(gap_vals),1)     if gap_vals    else 0

        # Best & worst by WEF
        wef_ranked   = sorted([(c, safe_float(COUNTRY_DATA[c]["wef"])) for c in has_data if safe_float(COUNTRY_DATA[c]["wef"]) is not None], key=lambda x: x[1], reverse=True)
        parl_ranked  = sorted([(c, safe_float(COUNTRY_DATA[c]["parliament"])) for c in has_data if safe_float(COUNTRY_DATA[c]["parliament"]) is not None], key=lambda x: x[1], reverse=True)
        mat_ranked   = sorted([(c, safe_float(COUNTRY_DATA[c]["maternal"])) for c in has_data if safe_float(COUNTRY_DATA[c]["maternal"]) is not None], key=lambda x: x[1])
        best_wef     = wef_ranked[0]  if wef_ranked  else None
        worst_wef    = wef_ranked[-1] if wef_ranked  else None
        top_parl     = parl_ranked[0] if parl_ranked else None
        safest_mat   = mat_ranked[0]  if mat_ranked  else None

        # ── Regional snapshot tiles ──
        st.markdown('<div class="sec">📊 By the Numbers — ' + str(len(has_data)) + ' Countries Analysed</div>', unsafe_allow_html=True)
        snap_tiles = [
            (f"{avg_wef:.3f}", "Avg WEF Score", color_c, "Global avg: 0.686"),
            (f"{avg_labour:.1f}%", "Female Labour Force", "#A7F3D0", "Global avg: 47.3%"),
            (f"{avg_parl:.1f}%", "Women in Parliament", "#F9A8D4", "Global avg: 26.5%"),
            (f"{avg_mat:.0f}/100k", "Maternal Mortality", "#FCA5A5", "Global avg: 87/100k"),
            (f"{avg_lit:.1f}%", "Female Literacy", "#BAE6FD", "Global avg: 83%"),
            (f"{avg_gap:.1f}%", "Avg Pay Gap", "#FDE68A", "Global avg: 23%"),
        ]
        snap_cols = st.columns(3)
        for si, (num, lbl, tc, note) in enumerate(snap_tiles):
            snap_cols[si % 3].markdown(
                '<div style="background:rgba(17,28,46,0.85);border:1px solid ' + tc + '22;'
                'border-top:3px solid ' + tc + ';border-radius:14px;padding:.9rem 1.1rem;margin-bottom:.7rem;">'
                '<div style="font-family:Merriweather,serif;font-size:1.6rem;font-weight:900;color:' + tc + ';">' + num + '</div>'
                '<div style="font-size:.62rem;color:#94A3B8;text-transform:uppercase;letter-spacing:.08em;margin:.2rem 0;">' + lbl + '</div>'
                '<div style="font-size:.68rem;color:#94A3B8;">' + note + '</div>'
                '</div>', unsafe_allow_html=True)

        # ── Best & worst highlights ──
        st.markdown('<div class="sec">🏆 Best & Worst — Who Leads, Who Falls Behind in ' + cont + '</div>', unsafe_allow_html=True)
        hl_cols = st.columns(2)
        highlights = []
        if best_wef:
            highlights.append(("🥇 Highest Gender Equality", best_wef[0], f"WEF score {best_wef[1]:.3f} — leads {cont} in overall gender equality.", "#10B981"))
        if worst_wef:
            highlights.append(("🔴 Most Progress Needed", worst_wef[0], f"WEF score {worst_wef[1]:.3f} — faces the steepest gender equality challenges in the region.", "#E8426A"))
        if top_parl:
            highlights.append(("🏛️ Political Leader", top_parl[0], f"{top_parl[1]:.1f}% women in parliament — strongest political representation in {cont}.", "#F9A8D4"))
        if safest_mat:
            highlights.append(("🏥 Safest Maternal Care", safest_mat[0], f"Only {safest_mat[1]:.0f} maternal deaths per 100k — best healthcare outcomes for mothers in the region.", "#A7F3D0"))
        for hi, (title, country, text, tc) in enumerate(highlights):
            hl_cols[hi % 2].markdown(
                '<div style="background:rgba(17,28,46,0.85);border-left:3px solid ' + tc + ';'
                'border-radius:12px;padding:.9rem 1.1rem;margin-bottom:.7rem;">'
                '<div style="font-size:.75rem;font-weight:700;color:' + tc + ';margin-bottom:.2rem;">' + title + '</div>'
                '<div style="font-size:.92rem;font-weight:700;color:white;margin-bottom:.25rem;">' + country + '</div>'
                '<div style="font-size:.76rem;color:#64748B;line-height:1.6;">' + text + '</div>'
                '</div>', unsafe_allow_html=True)

        # ── Cross-region WEF comparison chart (FIXED — uses real per-continent averages) ──
        st.markdown('<div class="sec">🌍 The Bigger Picture — Where Does ' + cont + ' Stand Globally?</div>', unsafe_allow_html=True)

        cont_avgs = {}
        for cn, cfg in CONTINENT_MAP.items():
            if cn == "Antarctica":
                continue
            cn_countries = [c for c in cfg["countries"] if c in COUNTRY_DATA]
            if not cn_countries:
                continue
            w_list = [safe_float(COUNTRY_DATA[c]["wef"]) for c in cn_countries if safe_float(COUNTRY_DATA[c]["wef"]) is not None]
            if w_list:
                cont_avgs[cn] = round(sum(w_list)/len(w_list), 3)

        if cont_avgs:
            sorted_conts = sorted(cont_avgs.items(), key=lambda x: x[1], reverse=True)
            bar_colors   = [color_c if cn == cont else "rgba(30,41,59,0.60)" for cn, _ in sorted_conts]
            fig = go.Figure(go.Bar(
                x=[cn for cn, _ in sorted_conts],
                y=[v  for _,  v in sorted_conts],
                marker_color=bar_colors,
                text=[f"{v:.3f}" for _, v in sorted_conts],
                textposition="outside",
                textfont=dict(color="#334155", size=11),
            ))
            global_avg_wef = round(sum(cont_avgs.values()) / len(cont_avgs), 3)
            fig.add_hline(y=global_avg_wef, line_dash="dot", line_color="#CBD5E1",
                          annotation_text=f"Global avg {global_avg_wef:.3f}",
                          annotation_font_color="#94A3B8", annotation_font_size=10)
            fig.update_layout(
                title=dict(text="Avg WEF Gender Equality Score by Region", font=dict(color="#475569", size=13)),
                paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                font=dict(color="#475569"),
                xaxis=dict(showgrid=False, tickfont=dict(size=11)),
                yaxis=dict(showgrid=True, gridcolor="rgba(30,41,59,0.60)", range=[0, 0.9],
                           title="Avg WEF Score", tickfont=dict(size=10)),
                margin=dict(l=10, r=10, t=50, b=10),
                height=340,
            )
            st.plotly_chart(fig, use_container_width=True)
            cont_rank = sorted(cont_avgs.keys(), key=lambda c: cont_avgs[c], reverse=True).index(cont) + 1
            st.markdown(
                '<div style="font-size:.82rem;color:#94A3B8;margin-bottom:.8rem;">'
                f'<b style="color:{color_c};">{cont}</b> ranks <b>#{cont_rank}</b> out of {len(cont_avgs)} regions '
                f'with an avg WEF score of <b>{cont_avgs.get(cont,0):.3f}</b> (global avg: {global_avg_wef:.3f}).'
                '</div>', unsafe_allow_html=True)

        # ── Key regional insights ──
        CONT_INSIGHTS = {
            "Africa": [
                ("🌱 Fastest improving region", "warn", "Sub-Saharan Africa has seen the fastest reduction in maternal mortality globally — down 40% since 2000. But at 394/100k it remains the world's highest. Progress is real but the gap is enormous."),
                ("🏛️ Political paradox", "good", "Rwanda leads the world with 61% women in parliament, yet the regional average is just 26%. Many African constitutions mandate gender quotas — implementation varies wildly."),
                ("💸 Informal economy dominates", "warn", "Over 90% of working women in Sub-Saharan Africa are in informal employment — no contracts, no maternity protection, no pension. High labour participation masks deep job quality gaps."),
                ("📚 Education turning point", "good", "Girls' primary enrollment has reached near-parity with boys in most of Africa. The next frontier is secondary completion and technical training — still sharply unequal."),
            ],
            "Asia": [
                ("📈 Education vs employment gap", "warn", "Asia's most striking paradox: female university enrollment is rising fast (58% in China, 73% in Philippines) yet labour force participation lags. Cultural and structural barriers prevent educated women from working."),
                ("🏆 Philippines leads the region", "good", "The Philippines ranks #16 globally — Asia's top performer. A pay gap of just 3%, two female presidents, and the Magna Carta of Women (2009) make it a regional model."),
                ("🔴 Afghanistan: catastrophic reversal", "danger", "Under Taliban rule since 2021, Afghanistan has eliminated women's education and employment rights. WEF score of 0.405 is the world's lowest — a humanitarian emergency."),
                ("🌐 Digital dividend emerging", "good", "Internet access for women in Asia jumped from 23% (2013) to 62%+ (2023). Digital access is opening education, financial services and remote work — especially in India, Vietnam and Indonesia."),
            ],
            "Europe": [
                ("🥇 World's most equal region", "good", "Europe dominates the global WEF top 10. Iceland (#1), Finland (#2), Norway (#3), Sweden (#4) have been top performers for over a decade. Nordic model: generous parental leave + subsidised childcare."),
                ("⚠️ Pay gap persists even here", "warn", "Despite leading the world, Europe's gender pay gap averages 13%. Luxembourg (4%) leads; Russia (37%) and Azerbaijan (39%) trail. Equal pay legislation exists everywhere — enforcement is the gap."),
                ("📉 Political backsliding", "warn", "Hungary (13.4% women in parliament) and Malta (13.4%) are the EU's lowest. Poland's near-total abortion ban (2020) caused its WEF ranking to drop 30 places in one year."),
                ("🧬 Ageing population pressure", "warn", "As Europe's workforce ages, women's full economic participation is economically critical. Countries with better childcare and parental leave policies (Nordics) see the highest female participation rates."),
            ],
            "North America": [
                ("🇨🇺 Cuba's parliament paradox", "good", "Cuba leads the Americas with 55.7% women in parliament — #7 globally — driven by the socialist party structure. Yet economic freedom and civil liberties remain constrained."),
                ("🇺🇸 US maternal mortality crisis", "warn", "The United States has the highest maternal mortality among wealthy nations (23/100k) and is one of only 6 countries with NO guaranteed paid maternity leave — a stark outlier among high-income peers."),
                ("🌺 Costa Rica: Central America's star", "good", "Costa Rica (46.8% parliament, WEF 0.762) is Central America's gender equality leader. Redirecting military spending to education since 1948 has paid dividends for women."),
                ("💰 Caribbean education advantage", "good", "Across the Caribbean, women consistently outperform men at university — Barbados (99.6% literacy, 10% pay gap), Jamaica, Trinidad all show female educational leadership with strong social outcomes."),
            ],
            "South America": [
                ("🩸 Femicide crisis", "danger", "Latin America has the world's highest femicide rates. Brazil, Bolivia, and Colombia report the worst figures. Despite strong constitutions, enforcement of gender violence laws remains deeply inadequate."),
                ("🏛️ Quota laws changing politics", "good", "Argentina (43.9% parliament), Bolivia (53.1%), and Cuba-influenced legislation across the region have used electoral gender quotas effectively. Latin America now outperforms Europe on female parliament representation."),
                ("📊 Bolivia's remarkable rise", "good", "Bolivia jumped from under 10% to 53.1% women in parliament in under 20 years through mandatory alternating candidate lists. One of the world's most dramatic political transformations."),
                ("💼 Informal economy trap", "warn", "Over 50% of working women in South America are in the informal sector — no labour protections, social security or maternity benefits. The formal economy remains male-dominated."),
            ],
            "Oceania": [
                ("🥝 New Zealand: global model", "good", "New Zealand ranks 4th globally. First country to give women the vote (1893). 50% female parliament. Jacinda Ardern gave birth in office and led through a pandemic — a global leadership benchmark."),
                ("🏝️ Pacific gender gap crisis", "danger", "Papua New Guinea (4% parliament, 0.564 WEF), Vanuatu (3.8%), Solomon Islands (2%) are among the world's worst for female representation. Traditional kastom law overrides constitutional rights."),
                ("🌊 Climate change as women's issue", "warn", "Pacific island women bear the brunt of climate displacement, sea-level rise and extreme weather — as primary water and food providers and caregivers. Kiribati and Tuvalu face existential threat."),
                ("🇦🇺 Australia's glass ceiling", "warn", "Australia ranks 26th globally but has persistent corporate gender gaps: women hold only 32% of ASX200 board seats. The 'motherhood penalty' — income loss after childbirth — is among the OECD's sharpest."),
            ],
        }
        insights = CONT_INSIGHTS.get(cont, [])
        if insights:
            st.markdown('<div class="sec">🔍 What the Data Is Really Saying About ' + cont + '</div>', unsafe_allow_html=True)
            ins_cols = st.columns(2)
            for ii, (title, kind, text) in enumerate(insights):
                bc = "#10B981" if kind == "good" else ("#E8426A" if kind == "danger" else "#F59E0B")
                bg = "rgba(16,185,129,0.08)" if kind == "good" else ("rgba(232,66,106,0.08)" if kind == "danger" else "rgba(245,158,11,0.08)")
                ins_cols[ii % 2].markdown(
                    '<div style="background:' + bg + ';border-left:3px solid ' + bc + ';'
                    'border-radius:12px;padding:.95rem 1.1rem;margin-bottom:.7rem;">'
                    '<div style="font-size:.78rem;font-weight:700;color:' + bc + ';margin-bottom:.3rem;">' + title + '</div>'
                    '<div style="font-size:.77rem;color:#94A3B8;line-height:1.7;">' + text + '</div>'
                    '</div>', unsafe_allow_html=True)

    # Cards for countries with data
    if has_data:
        st.markdown('<div class="sec">🔍 Dive Deeper — ' + str(len(has_data)) + ' Countries with Full Data</div>', unsafe_allow_html=True)
        card_cols = st.columns(3)
        for ci, ctry in enumerate(sorted(has_data)):
            cd  = COUNTRY_DATA[ctry]
            col = card_cols[ci % 3]
            wef_v = float(cd["wef"])
            wef_c = "#10B981" if wef_v >= 0.75 else ("#F59E0B" if wef_v >= 0.65 else "#E8426A")
            col.markdown(
                '<div style="background:rgba(17,28,46,0.85);border:1px solid ' + color_c + '33;'
                'border-radius:14px;padding:.9rem 1rem;margin-bottom:.5rem;">'
                '<div style="font-weight:700;font-size:.95rem;color:white;margin-bottom:.55rem;">' + ctry + '</div>'
                '<div style="display:flex;justify-content:space-between;margin-bottom:.22rem;">'
                '<span style="font-size:.66rem;color:#94A3B8;">Female Labour Force</span>'
                '<span style="font-size:.72rem;font-weight:600;color:' + color_c + ';">' + cd["labour"] + '%</span></div>'
                '<div style="display:flex;justify-content:space-between;margin-bottom:.22rem;">'
                '<span style="font-size:.66rem;color:#94A3B8;">Women in Parliament</span>'
                '<span style="font-size:.72rem;font-weight:600;color:#F9A8D4;">' + cd["parliament"] + '%</span></div>'
                '<div style="display:flex;justify-content:space-between;margin-bottom:.22rem;">'
                '<span style="font-size:.66rem;color:#94A3B8;">Maternal Mortality</span>'
                '<span style="font-size:.72rem;font-weight:600;color:#FCA5A5;">' + cd["maternal"] + '/100k</span></div>'
                '<div style="display:flex;justify-content:space-between;">'
                '<span style="font-size:.66rem;color:#94A3B8;">WEF Score</span>'
                '<span style="font-size:.72rem;font-weight:700;color:' + wef_c + ';">' + cd["wef"] + '/1.0</span></div>'
                '</div>', unsafe_allow_html=True)
            with col:
                if st.button("Explore " + ctry + " →", key="exp_" + ctry, use_container_width=True):
                    st.session_state.selected_country = ctry
                    st.session_state.page = "country"
                    if not st.session_state.live_data:
                        st.session_state.live_data = fetch_all_live()
                    st.rerun()

    # All countries as pills
    st.markdown('<div class="sec">🌐 Every Nation Counted — All ' + str(len(all_ctry)) + ' Countries in ' + cont + '</div>', unsafe_allow_html=True)
    if cont == "Antarctica":
        st.markdown('<div class="ins">Antarctica has no permanent population. ~33% of rotating researchers at the 7 national bases are women — rising from under 10% in the 1990s. The first all-female Antarctic expedition completed a full crossing in 2020.</div>', unsafe_allow_html=True)
    else:
        pills = '<div style="display:flex;flex-wrap:wrap;gap:.5rem;margin-bottom:.5rem;">'
        for c in all_ctry:
            in_db  = c in COUNTRY_DATA
            bg     = color_c + "22" if in_db else "rgba(30,41,59,0.50)"
            border = color_c + "55" if in_db else "rgba(100,116,139,0.35)"
            tc     = "white" if in_db else "#64748B"
            fw     = "600" if in_db else "400"
            pills += ('<span style="background:' + bg + ';border:1.5px solid ' + border + ';'
                      'border-radius:20px;padding:.3rem 0;font-size:.72rem;color:' + tc + ';'
                      'font-weight:' + fw + ';width:140px;display:inline-block;text-align:center;'
                      'white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">' + c + '</span>')
        pills += '</div>'
        pills += '<div style="font-size:.68rem;color:#94A3B8;margin-bottom:1rem;">✦ Highlighted = detailed analysis available above</div>'
        st.markdown(pills, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    if st.button("← Back to Home", key="back_cont2"):
        st.session_state.page = "home"
        st.rerun()


elif st.session_state.page == "country":
    ctry = st.session_state.get("selected_country") or st.session_state.get("country", "")
    cd   = COUNTRY_DATA.get(ctry, {})
    cont = next((c for c, v in CONTINENT_MAP.items() if ctry in v["countries"]), None)
    cont_color = CONTINENT_MAP[cont]["color"] if cont else "#7C3AED"

    b1, b2 = st.columns([1, 5])
    with b1:
        if st.button("← " + (cont or "Back"), key="back_to_cont"):
            st.session_state.page = "continent"
            st.rerun()
    with b2:
        if st.button("⌂ Home", key="back_to_home_c"):
            st.session_state.page = "home"
            st.rerun()

    # Breadcrumb navigation
    breadcrumb_cont = cont or "Home"
    st.markdown(
        f'<div class="breadcrumb">'
        f'<span>🏠 Home</span>'
        f'<span class="breadcrumb-sep">›</span>'
        f'<span>{CONTINENT_MAP.get(cont, {}).get("emoji", "🌍")} {breadcrumb_cont}</span>'
        f'<span class="breadcrumb-sep">›</span>'
        f'<span style="color:#94A3B8;font-weight:600;">{ctry}</span>'
        f'</div>', unsafe_allow_html=True)

    # Back to top button (fixed, always visible)
    st.markdown('<a href="#" class="back-to-top" title="Back to top">↑</a>', unsafe_allow_html=True)

    if not cd:
        st.warning("Detailed data not yet available for " + ctry + ". More countries are being added.")
    else:
        # ── helpers ──────────────────────────────────────────────────────────
        def _fv(v, fallback=0.0):
            try: return float(str(v).replace("%","").replace("$","").replace(",","").strip())
            except: return fallback

        def _color3(v, g, o, hi=True):
            if hi: return "#10B981" if v>=g else ("#F59E0B" if v>=o else "#E8426A")
            else:  return "#10B981" if v<=g else ("#F59E0B" if v<=o else "#E8426A")

        wef_v   = _fv(cd["wef"])
        lab_v   = _fv(cd["labour"])
        par_v   = _fv(cd["parliament"])
        lit_v   = _fv(cd["literacy"])
        uni_v   = _fv(cd["uni"])
        pay_v   = _fv(cd["pay_gap"])
        int_v   = _fv(cd["internet"])
        life_v  = _fv(cd["life"])
        _mat_raw= cd["maternal"].replace(",","").strip()
        mat_v   = int(_mat_raw) if _mat_raw not in ("N/A","","-") else None

        wef_c   = _color3(wef_v,  0.75, 0.65)
        lab_c   = _color3(lab_v,  55,   40)
        par_c   = _color3(par_v,  33,   20)
        lit_c   = _color3(lit_v,  92,   75)
        uni_c   = _color3(uni_v,  60,   35)
        pay_c   = _color3(pay_v,  10,   23, hi=False)
        int_c   = _color3(int_v,  80,   50)
        life_c  = _color3(life_v, 80,   70)
        mat_c   = (_color3(mat_v, 30,100,hi=False)) if mat_v is not None else "#888"
        wef_lb  = "High Equality" if wef_v>=0.75 else ("Moderate" if wef_v>=0.65 else "Needs Progress")

        # ════════════════════════════════════════════════════════════════
        # HERO BANNER
        # ════════════════════════════════════════════════════════════════
        # Global rank
        def _safe_wef(c):
            try: return float(COUNTRY_DATA[c]["wef"])
            except: return 0.0
        all_ranked = sorted(COUNTRY_DATA.keys(), key=_safe_wef, reverse=True)
        g_rank = all_ranked.index(ctry)+1 if ctry in all_ranked else None
        g_total= len(all_ranked)

        # Continent rank
        cont_countries = [c for c in CONTINENT_MAP.get(cont,{}).get("countries",[]) if c in COUNTRY_DATA] if cont else []
        cont_ranked    = sorted(cont_countries, key=_safe_wef, reverse=True)
        c_rank  = cont_ranked.index(ctry)+1 if ctry in cont_ranked else None
        c_total = len(cont_ranked)

        rank_badge = ""
        if g_rank:
            rbc = "#10B981" if g_rank<=30 else ("#F59E0B" if g_rank<=80 else "#E8426A")
            rank_badge = (
                f'<div style="display:flex;gap:.6rem;flex-wrap:wrap;margin-top:.7rem;">' +
                f'<span style="background:{rbc}22;border:1px solid {rbc}55;border-radius:20px;padding:.2rem .8rem;font-size:.7rem;color:{rbc};font-weight:700;">🌍 #{g_rank} of {g_total} Globally</span>' +
                (f'<span style="background:{cont_color}22;border:1px solid {cont_color}55;border-radius:20px;padding:.2rem .8rem;font-size:.7rem;color:{cont_color};font-weight:700;">📍 #{c_rank} of {c_total} in {cont}</span>' if c_rank else "") +
                f'<span style="background:{wef_c}22;border:1px solid {wef_c}55;border-radius:20px;padding:.2rem .8rem;font-size:.7rem;color:{wef_c};font-weight:700;">{wef_lb}</span>' +
                '</div>'
            )

        st.markdown(
            f'''<div style="background:linear-gradient(135deg,{cont_color}20,rgba(13,10,30,.97));
            border:1px solid {cont_color}50;border-radius:22px;padding:2rem 2.2rem;margin-bottom:1.4rem;">
            <div style="display:flex;justify-content:space-between;align-items:flex-start;flex-wrap:wrap;gap:1rem;">
              <div>
                <div style="font-family:Merriweather,serif;font-size:2.4rem;font-weight:900;color:white;line-height:1.1;">{ctry}</div>
                <div style="font-size:.78rem;color:#94A3B8;margin-top:.35rem;">{cont or ""} · World Bank 2023 · WEF GGI 2024 · WHO</div>
                {rank_badge}
              </div>
              <div style="text-align:right;">
                <div style="font-family:Merriweather,serif;font-size:2.6rem;font-weight:900;color:{wef_c};line-height:1;">{cd["wef"]}</div>
                <div style="font-size:.6rem;color:#94A3B8;text-transform:uppercase;letter-spacing:.1em;margin-top:.2rem;">WEF Gender Gap Score</div>
                <div style="font-size:.68rem;color:{wef_c};margin-top:.25rem;">{wef_lb}</div>
              </div>
            </div></div>''', unsafe_allow_html=True)

        # ════════════════════════════════════════════════════════════════
        # SECTION 1 — 8 KEY STAT TILES
        # ════════════════════════════════════════════════════════════════
        st.markdown('<div class="sec">📊 Key Numbers at a Glance</div>', unsafe_allow_html=True)
        st.markdown('<div style="font-size:.72rem;color:#64748B;margin:-0.3rem 0 .8rem 0;line-height:1.6;">These 8 numbers are the most internationally comparable measures of how women actually live in this country — not just what the law says, but what daily reality looks like across work, health, education, and political power.</div>', unsafe_allow_html=True)

        def _tile(val, label, color, footnote=""):
            return (
                f'<div style="background:rgba(17,28,46,0.85);border:1px solid {color}30;'
                f'border-top:3px solid {color};border-radius:14px;padding:1rem 1rem .8rem;margin-bottom:.5rem;">'
                f'<div style="font-family:Merriweather,serif;font-size:1.4rem;font-weight:900;color:{color};">{val}</div>'
                f'<div style="font-size:.6rem;color:#64748B;text-transform:uppercase;letter-spacing:.07em;margin-top:.3rem;line-height:1.4;">{label}</div>'
                + (f'<div style="font-size:.58rem;color:#94A3B8;margin-top:.3rem;">{footnote}</div>' if footnote else "") +
                '</div>'
            )

        tiles_data = [
            (cd["labour"]+"%",       "Women Working",          lab_c,  "% in labour force"),
            (cd["parliament"]+"%",   "Women in Parliament",    par_c,  "World avg 26.5%"),
            (cd["literacy"]+"%",     "Female Literacy",        lit_c,  "Can read & write"),
            (cd["gdp"],              "GDP per Capita",         "#FDE68A","USD · economic base"),
            (cd["maternal"]+"/100k","Deaths in Childbirth",   mat_c,  "Maternal mortality"),
            (cd["life"]+" yrs",      "Female Life Expectancy", life_c, "World avg 74 yrs"),
            (cd["pay_gap"]+"%",      "Gender Pay Gap",         pay_c,  "Lower = more equal"),
            (cd["uni"]+"%",          "Uni Enrollment (F)",     uni_c,  "World avg ~42%"),
        ]
        t_cols = st.columns(4)
        for ti,(val,lbl,tc,fn) in enumerate(tiles_data):
            t_cols[ti%4].markdown(_tile(val,lbl,tc,fn), unsafe_allow_html=True)

        # ════════════════════════════════════════════════════════════════
        # SECTION 2 — PROGRESS BARS vs WORLD
        # ════════════════════════════════════════════════════════════════
        st.markdown('<div class="sec">📈 How Does This Country Compare to the World?</div>', unsafe_allow_html=True)
        st.markdown('<div style="font-size:.72rem;color:#64748B;margin:-0.3rem 0 .8rem 0;line-height:1.6;">Numbers only mean something in context. Knowing that 32% of women work tells you little — but knowing the world average is 47% tells you this country has a serious gap. The white marker on each bar shows the global benchmark.</div>', unsafe_allow_html=True)

        WORLD_AVGS = {
            "Women Working (%)":        (47.3, lab_v,  lab_c,  True),
            "Women in Parliament (%)":  (26.5, par_v,  par_c,  True),
            "Female Literacy (%)":      (83.0, lit_v,  lit_c,  True),
            "University Enrollment (%)": (42.0, uni_v,  uni_c,  True),
            "Internet Access (%)":      (63.0, int_v,  int_c,  True),
            "Gender Pay Gap (%)":       (23.0, pay_v,  pay_c,  False),
            "WEF Score (×100)":         (68.6, wef_v*100, wef_c, True),
        }

        # Crisp one-line interpretation for each metric
        BAR_REASONS = {
            "Women Working (%)": {
                "far_ahead":  lambda v,w: f"{v:.0f}% of women are employed — well above the {w}% world average. Women here are a core part of the economy.",
                "ahead":      lambda v,w: f"{v:.0f}% female employment — slightly above the world average of {w}%. Participation is healthy but room to grow.",
                "behind":     lambda v,w: f"Only {v:.0f}% of women work vs the world average of {w}%. Cultural, legal, or structural barriers are keeping women out of the workforce.",
                "far_behind": lambda v,w: f"Just {v:.0f}% employment — severely below the {w}% world average. This is one of the largest drags on women's economic independence.",
            },
            "Women in Parliament (%)": {
                "far_ahead":  lambda v,w: f"{v:.0f}% women in parliament — well above the {w}% world average and the UN 30% target. Women have a strong political voice.",
                "ahead":      lambda v,w: f"{v:.0f}% women in parliament — above the {w}% world average, near the UN 30% target. Representation is improving.",
                "behind":     lambda v,w: f"Only {v:.0f}% women in parliament vs world average of {w}%. Laws are made mostly by men — women's priorities get less attention.",
                "far_behind": lambda v,w: f"Just {v:.0f}% women in parliament — severely underrepresented. Electoral quota laws are the fastest proven fix.",
            },
            "Female Literacy (%)": {
                "far_ahead":  lambda v,w: f"{v:.0f}% female literacy — near-universal, far above the {w}% world average. A strong foundation for economic independence.",
                "ahead":      lambda v,w: f"{v:.0f}% female literacy — above the world average of {w}%. Most women can read, write, and access information independently.",
                "behind":     lambda v,w: f"{v:.0f}% female literacy — below the {w}% world average. Without literacy, women cannot access jobs, healthcare, or their legal rights.",
                "far_behind": lambda v,w: f"Only {v:.0f}% literacy — far below the world average of {w}%. This is the single biggest barrier: everything else depends on being able to read.",
            },
            "University Enrollment (%)": {
                "far_ahead":  lambda v,w: f"{v:.0f}% of women attend university — far above the {w}% world average. Watch whether this education translates to equal job opportunities.",
                "ahead":      lambda v,w: f"{v:.0f}% university enrollment — above the {w}% world average. Higher education is becoming accessible to most women.",
                "behind":     lambda v,w: f"Only {v:.0f}% university enrollment vs the world average of {w}%. Limited higher education keeps women in low-wage, informal work.",
                "far_behind": lambda v,w: f"Just {v:.0f}% — far below the {w}% world average. Higher education is out of reach for most women, limiting their lifetime earning potential.",
            },
            "Internet Access (%)": {
                "far_ahead":  lambda v,w: f"{v:.0f}% internet access — well above the {w}% world average. Women can access digital jobs, education, and financial services.",
                "ahead":      lambda v,w: f"{v:.0f}% internet access — above the {w}% world average. Digital inclusion is solid, though gaps in rural or older populations may remain.",
                "behind":     lambda v,w: f"{v:.0f}% internet access vs world average of {w}%. The digital divide limits women's access to remote work, e-learning, and banking.",
                "far_behind": lambda v,w: f"Only {v:.0f}% — severely below the {w}% world average. Most women are cut off from the digital economy entirely.",
            },
            "Gender Pay Gap (%)": {
                "far_ahead":  lambda v,w: f"Only a {v:.0f}% pay gap — far better than the {w}% world average. Women earn close to what men earn for equivalent work.",
                "ahead":      lambda v,w: f"A {v:.0f}% pay gap — better than the world average of {w}%, but women still earn less. The motherhood penalty and occupational segregation are typical causes.",
                "behind":     lambda v,w: f"A {v:.0f}% pay gap — worse than the world average of {w}%. For every $1 a man earns, a woman earns ${(1 - v/100):.2f}. Structural discrimination is a key driver.",
                "far_behind": lambda v,w: f"A {v:.0f}% pay gap — far above the {w}% world average. Women are significantly underpaid. This compounds over a lifetime into vastly lower pensions and savings.",
            },
            "WEF Score (×100)": {
                "far_ahead":  lambda v,w: f"WEF score of {v:.1f} — well above the world average of {w}. This country is among the global leaders in closing the gender gap.",
                "ahead":      lambda v,w: f"WEF score of {v:.1f} — above the {w} world average. Broad progress across work, education, health, and politics.",
                "behind":     lambda v,w: f"WEF score of {v:.1f} — below the {w} world average. Significant gaps remain in at least one of: economic participation, education, health, or political power.",
                "far_behind": lambda v,w: f"WEF score of {v:.1f} — far below the world average of {w}. Women face systemic inequality across multiple dimensions simultaneously.",
            },
        }

        def _bar_reason(lbl, cval, wav, hi):
            diff = abs(cval - wav)
            if hi:
                cat = "far_ahead" if cval >= wav+10 else ("ahead" if cval >= wav else ("behind" if cval >= wav-10 else "far_behind"))
            else:
                cat = "far_ahead" if cval <= wav-10 else ("ahead" if cval <= wav else ("behind" if cval <= wav+10 else "far_behind"))
            fn = BAR_REASONS.get(lbl, {}).get(cat)
            return fn(cval, wav) if fn else ""

        cmp_html = ('<div style="background:rgba(17,28,46,0.85);border:1px solid rgba(124,58,237,.2);'
                    'border-radius:16px;padding:1.4rem 1.6rem;margin-bottom:.8rem;">')
        for lbl,(wav,cval,bc,hi) in WORLD_AVGS.items():
            bpct = min(int((cval/100)*100),100)
            wpct = min(int((wav/100)*100),100)
            diff = (wav-cval) if not hi else (cval-wav)
            ahead = diff > 0
            ds   = ("▲ +" if ahead else "▼ ") + f"{abs(cval-wav):.1f} vs world"
            dc   = "#10B981" if ahead else "#E8426A"
            reason = _bar_reason(lbl, cval, wav, hi)
            cmp_html += (
                f'<div style="margin-bottom:1.1rem;">' +
                f'<div style="display:flex;justify-content:space-between;align-items:baseline;margin-bottom:.3rem;">' +
                f'<span style="font-size:.76rem;color:#CBD5E1;">{lbl}</span>' +
                f'<div style="display:flex;gap:.6rem;align-items:baseline;">' +
                f'<span style="font-family:Merriweather,serif;font-size:.95rem;font-weight:900;color:{bc};">{cval:.1f}</span>' +
                f'<span style="font-size:.62rem;color:{dc};">{ds}</span>' +
                '</div></div>' +
                f'<div style="position:relative;background:rgba(17,28,46,0.85);border-radius:20px;height:9px;overflow:visible;margin-bottom:.4rem;">' +
                f'<div style="width:{bpct}%;height:100%;border-radius:20px;background:{bc};opacity:.85;"></div>' +
                f'<div style="position:absolute;left:{wpct}%;top:-3px;width:2px;height:15px;background:#94A3B8;border-radius:2px;"></div>' +
                '</div>' +
                (f'<div style="font-size:.72rem;color:#64748B;line-height:1.55;border-left:2px solid {bc}44;padding-left:.6rem;">{reason}</div>' if reason else '') +
                f'<div style="font-size:.55rem;color:#CBD5E1;margin-top:.25rem;">World avg: {wav} · {"Higher is better" if hi else "Lower is better"}</div>' +
                '</div>'
            )
        cmp_html += '</div>'
        st.markdown(cmp_html, unsafe_allow_html=True)

        # ════════════════════════════════════════════════════════════════
        # SECTION 3 — STRENGTHS vs STRUGGLES (2-col cards)
        # ════════════════════════════════════════════════════════════════
        st.markdown('<div class="sec">⚖️ Strengths & Struggles</div>', unsafe_allow_html=True)
        st.markdown('<div style="font-size:.72rem;color:#64748B;margin:-0.3rem 0 .8rem 0;line-height:1.6;">Every country does some things well and struggles in others. These cards highlight where this country is genuinely ahead, where it is falling behind, and — crucially — why that gap exists and what tends to close it.</div>', unsafe_allow_html=True)

        def _card(color, icon, title, body):
            return (
                f'<div style="background:rgba(17,28,46,0.85);border:1px solid {color}25;'
                f'border-left:4px solid {color};border-radius:12px;padding:.9rem 1.1rem;margin-bottom:.6rem;">' +
                f'<div style="display:flex;align-items:center;gap:.5rem;margin-bottom:.4rem;">' +
                f'<span style="font-size:1rem;">{icon}</span>' +
                f'<span style="font-size:.8rem;font-weight:700;color:white;">{title}</span>' +
                f'<span style="margin-left:auto;background:{color}22;color:{color};border:1px solid {color}44;'
                f'border-radius:20px;padding:.05rem .45rem;font-size:.58rem;font-weight:700;">' +
                ("STRENGTH" if color=="#10B981" else ("WATCH" if color=="#F59E0B" else "CONCERN")) +
                '</span></div>' +
                f'<div style="font-size:.76rem;color:#94A3B8;line-height:1.7;">{body}</div>' +
                '</div>'
            )

        def _assess(v, g, o, g_txt, o_txt, b_txt, hi=True):
            c = _color3(v,g,o,hi)
            icon = "✅" if c=="#10B981" else ("⚠️" if c=="#F59E0B" else "🔴")
            txt  = g_txt if c=="#10B981" else (o_txt if c=="#F59E0B" else b_txt)
            return c, icon, txt

        strength_cards = [
            _assess(lab_v,55,40,
                f"{cd['labour']}% of women are economically active — above the world average of 47.3%. Women are meaningfully participating in the economy.",
                f"{cd['labour']}% female labour participation is below the 47.3% world average. Childcare access, flexible work, and cultural shifts are the key levers.",
                f"Only {cd['labour']}% of women are employed — major barriers exist, whether cultural restrictions, legal constraints, or a lack of job opportunities.",
            ) + ("💼 Labour Force Participation",),
            _assess(par_v,33,20,
                f"{cd['parliament']}% women in parliament — above the UN 30% target. Women have a meaningful political voice in {ctry}.",
                f"Only {cd['parliament']}% women in parliament, below both the world average (26.5%) and UN target (30%). Electoral quota laws could accelerate change.",
                f"Critical: just {cd['parliament']}% women in parliament. Women are nearly absent from lawmaking. Reserved seats or quota legislation are urgently needed.",
            ) + ("🏛️ Political Representation",),
            _assess(pay_v,10,23,
                f"A {cd['pay_gap']}% gender pay gap — near pay parity. Women earn close to what men earn for equivalent work. Among the world's best outcomes.",
                f"A {cd['pay_gap']}% gender pay gap — above ideal but improving. Key drivers: occupational segregation, career breaks after childbirth, and fewer women in senior roles.",
                f"A {cd['pay_gap']}% wage gap — women earn significantly less than men. Structural discrimination, occupational segregation, and the motherhood penalty are key causes.",
                False) + ("💰 Gender Pay Gap",),
            _assess(mat_v if mat_v else 999,30,100,
                f"Maternal mortality at {cd['maternal']}/100k is excellent — comparable to the world's best health systems. Childbirth is safe for the vast majority of women.",
                f"{cd['maternal']}/100k maternal deaths — above the SDG target of 70/100k. Investment in rural healthcare and skilled birth attendants is the priority.",
                f"Critical: {cd['maternal']}/100k maternal deaths. This is a healthcare emergency. Most deaths are preventable with skilled care during delivery.",
                False) + ("🏥 Maternal Health Safety",),
            _assess(lit_v,92,75,
                f"{cd['literacy']}% female literacy — near-universal. A strong educational foundation enables economic and civic participation.",
                f"{cd['literacy']}% female literacy still lags behind men. Completing secondary school — not just primary — is the key lever for closing this gap.",
                f"Only {cd['literacy']}% of women can read and write — a foundational barrier. Without literacy, economic independence and healthcare navigation are nearly impossible.",
            ) + ("📚 Female Literacy",),
            _assess(uni_v,55,35,
                f"{cd['uni']}% female university enrollment — women are highly educated. Watch whether this translates to equal career outcomes.",
                f"{cd['uni']}% female university enrollment — growing but below the global average of ~42%. Access to higher education is the clearest driver of income equality.",
                f"Only {cd['uni']}% of women attend university. Limited higher education locks women into low-wage, informal work and limits leadership pathways.",
            ) + ("🎓 University Education",),
        ]

        sc_cols = st.columns(2)
        for si,(color,icon,txt,title) in enumerate(strength_cards):
            sc_cols[si%2].markdown(_card(color,icon,title,txt), unsafe_allow_html=True)

        # ════════════════════════════════════════════════════════════════
        # SECTION 4 — EDUCATION–EMPLOYMENT PARADOX
        # ════════════════════════════════════════════════════════════════
        ee_gap = uni_v - lab_v
        if abs(ee_gap) > 3:
            st.markdown('<div class="sec">🎓 The Education–Employment Paradox</div>', unsafe_allow_html=True)
            st.markdown('<div style="font-size:.72rem;color:#64748B;margin:-0.3rem 0 .8rem 0;line-height:1.6;">One of the most telling patterns in gender data: countries where women go to university but are still locked out of the workforce. This gap reveals that education alone is not enough — workplace discrimination, social pressure, and lack of childcare are the real barriers.</div>', unsafe_allow_html=True)
            if ee_gap > 15:
                pc="#F59E0B"; pl="HIGH PARADOX ⚠️"
                pm=(f"<b>{uni_v:.0f}%</b> of women in {ctry} go to university — yet only <b>{lab_v:.0f}%</b> are working. "
                    f"That's a <b>{ee_gap:.0f}-point gap.</b> Women are getting educated but hitting walls when they enter the job market. "
                    f"Common causes: workplace discrimination, lack of part-time/flexible roles, social pressure to stay home after marriage, or industries that simply don't hire women at scale.")
            elif ee_gap > 5:
                pc="#C4B5FD"; pl="MODERATE PARADOX 📊"
                pm=(f"{uni_v:.0f}% of women attend university but only {lab_v:.0f}% participate in the workforce — a {ee_gap:.0f}-point gap. "
                    f"Some degree-holders are not finding jobs that match their qualifications, or are choosing not to work due to care responsibilities.")
            elif ee_gap < -15:
                pc="#10B981"; pl="LABOUR LEADS EDUCATION 💼"
                pm=(f"More women are working ({lab_v:.0f}%) than attending university ({uni_v:.0f}%). "
                    f"Women here are economically active — often in agriculture, manufacturing, or informal sectors — without needing a degree. "
                    f"The opportunity: investing in education could dramatically upgrade job quality and income levels.")
            else:
                pc="#A7F3D0"; pl="BALANCED ✅"
                pm=(f"University enrollment ({uni_v:.0f}%) and workforce participation ({lab_v:.0f}%) are broadly aligned — only a {abs(ee_gap):.0f}-point gap. "
                    f"Educated women are finding employment pathways, though continued monitoring is important.")

            st.markdown(
                f'''<div style="background:rgba(17,28,46,0.85);border:1px solid {pc}44;border-left:4px solid {pc};border-radius:14px;padding:1.2rem 1.5rem;margin-bottom:.8rem;">
                <div style="display:flex;gap:1.5rem;align-items:center;margin-bottom:.9rem;flex-wrap:wrap;">
                  <div style="text-align:center;min-width:80px;">
                    <div style="font-family:Merriweather,serif;font-size:2rem;font-weight:900;color:#C4B5FD;">{uni_v:.0f}%</div>
                    <div style="font-size:.6rem;color:#94A3B8;text-transform:uppercase;margin-top:.1rem;">Go to University</div>
                  </div>
                  <div style="font-size:1.5rem;color:#CBD5E1;">→</div>
                  <div style="text-align:center;min-width:80px;">
                    <div style="font-family:Merriweather,serif;font-size:2rem;font-weight:900;color:{lab_c};">{lab_v:.0f}%</div>
                    <div style="font-size:.6rem;color:#94A3B8;text-transform:uppercase;margin-top:.1rem;">Enter Workforce</div>
                  </div>
                  <div style="flex:1;min-width:140px;">
                    <div style="font-size:.6rem;color:{pc};text-transform:uppercase;letter-spacing:.1em;font-weight:700;margin-bottom:.2rem;">{pl}</div>
                    <div style="font-size:.7rem;color:#94A3B8;">{abs(ee_gap):.0f}-point gap between education and employment</div>
                  </div>
                </div>
                <div style="font-size:.77rem;color:#94A3B8;line-height:1.8;">{pm}</div>
                </div>''', unsafe_allow_html=True)

        # ════════════════════════════════════════════════════════════════
        # SECTION 5 — SDG 5 SCORECARD
        # ════════════════════════════════════════════════════════════════
        st.markdown('<div class="sec">✅ SDG 5 Gender Equality — How Is This Country Doing?</div>', unsafe_allow_html=True)
        st.markdown('<div style="font-size:.72rem;color:#64748B;margin:-0.3rem 0 .8rem 0;line-height:1.6;">The UN Sustainable Development Goal 5 is the globally agreed blueprint for gender equality by 2030. Checking a country against these targets shows not just where it stands today, but whether it is meeting international obligations it signed up to.</div>', unsafe_allow_html=True)

        # ── SDG 5 EXPLAINER BOX ──────────────────────────────────────────
        st.markdown(
            '''<div style="background:linear-gradient(135deg,rgba(59,130,246,0.12),rgba(124,58,237,0.1));
            border:1px solid rgba(59,130,246,0.35);border-radius:16px;padding:1.3rem 1.6rem;margin-bottom:1rem;">
            <div style="display:flex;align-items:center;gap:.8rem;margin-bottom:.9rem;">
              <span style="font-size:1.6rem;">🌐</span>
              <div>
                <div style="font-size:.6rem;color:#60A5FA;text-transform:uppercase;letter-spacing:.12em;font-weight:700;margin-bottom:.1rem;">What is SDG 5?</div>
                <div style="font-family:Merriweather,serif;font-size:1.05rem;font-weight:900;color:white;">UN Sustainable Development Goal 5 — Gender Equality</div>
              </div>
            </div>
            <div style="font-size:.8rem;color:#CBD5E1;line-height:1.85;margin-bottom:1rem;">
              In 2015, every country in the world — 193 nations — signed up to 17 Global Goals called the
              <b style="color:#93C5FD;">Sustainable Development Goals (SDGs)</b>. These are concrete, measurable targets
              the world agreed to reach by <b style="color:#93C5FD;">2030</b>. Goal 5 is specifically about
              <b style="color:#93C5FD;">achieving gender equality and empowering all women and girls.</b>
            </div>
            <div style="font-size:.76rem;color:#64748B;line-height:1.75;margin-bottom:1rem;">
              <b style="color:#E2E8F0;">Why does it matter?</b> Because without a shared, measurable global standard,
              every country can claim it is "making progress" without being held accountable.
              SDG 5 sets <b>specific, numbered sub-targets</b> so that the world can track — year by year —
              which countries are delivering on their promise to women, and which are not.
            </div>
            <div style="border-top:1px solid rgba(56,189,248,0.15);padding-top:.9rem;">
              <div style="font-size:.62rem;color:#94A3B8;text-transform:uppercase;letter-spacing:.1em;margin-bottom:.6rem;">The 6 core SDG 5 sub-targets measured below</div>
              <div style="display:flex;flex-wrap:wrap;gap:.4rem;">
                <span style="background:rgba(59,130,246,.15);border:1px solid rgba(59,130,246,.3);border-radius:8px;padding:.2rem .6rem;font-size:.64rem;color:#93C5FD;">5.1 — End Discrimination</span>
                <span style="background:rgba(59,130,246,.15);border:1px solid rgba(59,130,246,.3);border-radius:8px;padding:.2rem .6rem;font-size:.64rem;color:#93C5FD;">5.4 — Value Unpaid Care Work</span>
                <span style="background:rgba(59,130,246,.15);border:1px solid rgba(59,130,246,.3);border-radius:8px;padding:.2rem .6rem;font-size:.64rem;color:#93C5FD;">5.5 — Political Participation</span>
                <span style="background:rgba(59,130,246,.15);border:1px solid rgba(59,130,246,.3);border-radius:8px;padding:.2rem .6rem;font-size:.64rem;color:#93C5FD;">5.6 — Reproductive Health Rights</span>
                <span style="background:rgba(59,130,246,.15);border:1px solid rgba(59,130,246,.3);border-radius:8px;padding:.2rem .6rem;font-size:.64rem;color:#93C5FD;">5.b — Technology Access</span>
                <span style="background:rgba(59,130,246,.15);border:1px solid rgba(59,130,246,.3);border-radius:8px;padding:.2rem .6rem;font-size:.64rem;color:#93C5FD;">5.c — Equal Pay Policies</span>
              </div>
            </div>
            <div style="margin-top:.8rem;font-size:.68rem;color:#94A3B8;">
              Source: United Nations · un.org/sustainabledevelopment/gender-equality · Deadline: 2030
            </div>
            </div>''', unsafe_allow_html=True)

        SDG5_TARGETS = [
            ("5.4 — Unpaid Care & Domestic Work",
             "Women still do 3× more unpaid care work globally. Access to maternity leave and childcare infrastructure is a proxy.",
             _color3(par_v,33,20), par_v, "Women in Parliament", "%"),
            ("5.5 — Full Political Participation",
             "Ensure women's full participation in leadership. Target: 30%+ in parliament.",
             _color3(par_v,30,20), par_v, "Women in Parliament", "%"),
            ("5.b — Technology Access for Women",
             "Enable women's use of technology, particularly ICT, to promote empowerment.",
             _color3(int_v,80,50), int_v, "Internet Access", "%"),
            ("5.1 — End Discrimination",
             "Elimination of discriminatory laws and promotion of legislation for gender equality. Proxied by WEF score.",
             _color3(wef_v,0.75,0.65), wef_v*100, "WEF Score ×100", ""),
            ("5.6 — Reproductive Health & Rights",
             "Ensure universal access to reproductive health. Maternal mortality is the clearest measurable proxy.",
             _color3(mat_v if mat_v else 999,30,100,hi=False), mat_v if mat_v else 0, "Maternal Mortality", "/100k"),
            ("5.c — Equal Pay Policies",
             "Adopt and strengthen policies for equal pay. Target: gender pay gap < 10%.",
             _color3(pay_v,10,23,hi=False), pay_v, "Pay Gap", "%"),
        ]

        sdg_html = '<div style="background:rgba(17,28,46,0.85);border:1px solid rgba(124,58,237,.2);border-radius:16px;padding:1.2rem 1.5rem;margin-bottom:.8rem;">'
        for target,desc,tc,tv,metric,unit in SDG5_TARGETS:
            status = "ON TRACK ✅" if tc=="#10B981" else ("PROGRESS ⚠️" if tc=="#F59E0B" else "OFF TRACK 🔴")
            sdg_html += (
                f'<div style="display:flex;align-items:flex-start;gap:.9rem;padding:.7rem 0;border-bottom:1px solid #F1F5F9;">' +
                f'<div style="min-width:90px;text-align:center;padding-top:.1rem;">' +
                f'<span style="background:{tc}22;color:{tc};border:1px solid {tc}44;border-radius:8px;padding:.2rem .4rem;font-size:.58rem;font-weight:700;display:inline-block;">{status}</span>' +
                '</div>' +
                '<div style="flex:1;">' +
                f'<div style="font-size:.76rem;font-weight:700;color:white;margin-bottom:.2rem;">{target}</div>' +
                f'<div style="font-size:.7rem;color:#64748B;line-height:1.55;margin-bottom:.25rem;">{desc}</div>' +
                f'<div style="font-size:.68rem;color:{tc};">{metric}: <b>{tv:.1f}{unit}</b></div>' +
                '</div></div>'
            )
        sdg_html += '</div>'
        st.markdown(sdg_html, unsafe_allow_html=True)

        # ════════════════════════════════════════════════════════════════
        # SECTION 6 — WHAT WOULD MOVE THE NEEDLE MOST
        # ════════════════════════════════════════════════════════════════
        st.markdown('<div class="sec">🔧 What Would Move the Needle Most?</div>', unsafe_allow_html=True)
        st.markdown('<div style="font-size:.72rem;color:#64748B;margin:-0.3rem 0 .8rem 0;line-height:1.6;">Data without action is just numbers. These are the three highest-impact interventions for this specific country, ranked by how far each metric falls from the ideal — because not every problem can be solved at once, and the biggest gaps deserve attention first.</div>', unsafe_allow_html=True)

        all_levers = [
            (pay_v,  "high", "Reduce the Gender Pay Gap",
             f"At {pay_v:.0f}%, closing the wage gap to <10% would unlock billions in additional female earnings and dramatically reduce the motherhood penalty.",
             "#FDE68A"),
            (par_v,  "high", "Expand Political Representation",
             f"With only {par_v:.0f}% women in parliament (target: 30%), introducing electoral quota legislation is the fastest proven lever.",
             "#F9A8D4"),
            (lab_v,  "high", "Grow Female Labour Participation",
             f"At {lab_v:.0f}%, subsidised childcare, flexible work laws, and anti-discrimination enforcement could bring more women into the economy.",
             cont_color),
            (mat_v if mat_v else 0, "low", "Invest in Maternal Healthcare",
             f"With {cd['maternal']}/100k maternal deaths, training more skilled birth attendants and expanding rural clinics would save lives and reduce intergenerational poverty.",
             "#FCA5A5"),
            (lit_v,  "high", "Close the Literacy Gap",
             f"At {lit_v:.0f}% female literacy, secondary school completion programs — especially in rural areas — are the highest-return education investment.",
             "#A7F3D0"),
            (int_v,  "high", "Bridge the Digital Divide",
             f"With only {int_v:.0f}% internet access, closing the digital gender gap would unlock remote work, e-learning, and digital financial services for millions of women.",
             "#BAE6FD"),
        ]

        # Score each lever by how far from ideal
        def _lever_urgency(v, direction):
            if direction == "high": return 100-v
            else: return v
        all_levers_scored = sorted(all_levers, key=lambda x: _lever_urgency(x[0], x[1]), reverse=True)
        top_levers = all_levers_scored[:3]

        lev_html = ''
        for rank_i,(lv,direction,title,body,lc) in enumerate(top_levers):
            lev_html += (
                f'<div style="background:rgba(17,28,46,0.85);border:1px solid {lc}30;border-radius:14px;padding:1rem 1.2rem;margin-bottom:.6rem;">' +
                f'<div style="display:flex;align-items:center;gap:.8rem;margin-bottom:.5rem;">' +
                f'<div style="font-family:Merriweather,serif;font-size:1.6rem;font-weight:900;color:{lc};opacity:.5;">#{rank_i+1}</div>' +
                f'<div style="font-size:.82rem;font-weight:700;color:white;">{title}</div>' +
                '</div>' +
                f'<div style="font-size:.75rem;color:#94A3B8;line-height:1.7;">{body}</div>' +
                '</div>'
            )
        st.markdown(lev_html, unsafe_allow_html=True)

        # ════════════════════════════════════════════════════════════════
        # SECTION 7 — REGIONAL RANKING (full leaderboard)
        # ════════════════════════════════════════════════════════════════
        if cont and cont != "Antarctica" and cont_ranked:
            st.markdown(f'<div class="sec">🏆 How Does {ctry} Rank Within {cont}?</div>', unsafe_allow_html=True)
            st.markdown('<div style="font-size:.72rem;color:#64748B;margin:-0.3rem 0 .8rem 0;line-height:1.6;">Global rankings can be misleading — a country might rank #60 globally but be the best in its region, or vice versa. Regional context shows the immediate peer group: who is leading the way and who is being left behind in the same geographic and cultural neighbourhood.</div>', unsafe_allow_html=True)

            pct_rank = c_rank/c_total if c_rank else 0.5
            rank_color = "#10B981" if pct_rank<=0.33 else ("#F59E0B" if pct_rank<=0.66 else "#E8426A")
            rank_label = "Among the best in the region" if pct_rank<=0.33 else ("In the middle of the pack" if pct_rank<=0.66 else "Below regional average")

            bar_fill = int((1-(c_rank-1)/max(c_total-1,1))*100) if c_rank else 50
            first = cont_ranked[0] if cont_ranked else ""
            last  = cont_ranked[-1] if cont_ranked else ""

            rk_html = (
                f'<div style="background:rgba(17,28,46,0.85);border:1px solid {cont_color}33;border-radius:16px;padding:1.4rem 1.6rem;margin-bottom:.8rem;">' +
                f'<div style="display:flex;align-items:center;gap:1.5rem;margin-bottom:1.1rem;flex-wrap:wrap;">' +
                f'<div style="text-align:center;">' +
                f'<div style="font-family:Merriweather,serif;font-size:3rem;font-weight:900;color:{rank_color};line-height:1;">#{c_rank}</div>' +
                f'<div style="font-size:.6rem;color:#94A3B8;text-transform:uppercase;margin-top:.15rem;">in {cont}</div>' +
                '</div>' +
                '<div style="width:1px;height:50px;background:rgba(30,41,59,0.60);"></div>' +
                f'<div style="text-align:center;">' +
                f'<div style="font-family:Merriweather,serif;font-size:3rem;font-weight:900;color:#94A3B8;line-height:1;">#{g_rank}</div>' +
                '<div style="font-size:.6rem;color:#CBD5E1;text-transform:uppercase;margin-top:.15rem;">globally</div>' +
                '</div>' +
                '<div style="flex:1;min-width:180px;">' +
                f'<div style="font-size:.82rem;font-weight:700;color:white;margin-bottom:.3rem;">{ctry} is <b style="color:{rank_color};">#{c_rank} of {c_total}</b> countries in {cont}</div>' +
                f'<span style="background:{rank_color}22;color:{rank_color};border:1px solid {rank_color}44;border-radius:20px;padding:.15rem .6rem;font-size:.64rem;font-weight:700;">{rank_label.upper()}</span>' +
                '</div></div>' +
                f'<div style="background:rgba(17,28,46,0.85);border-radius:20px;height:8px;margin-bottom:.5rem;overflow:hidden;">' +
                f'<div style="width:{bar_fill}%;height:100%;background:linear-gradient(90deg,{rank_color}88,{rank_color});border-radius:20px;"></div></div>' +
                f'<div style="display:flex;justify-content:space-between;font-size:.6rem;color:rgba(255,255,255,.22);margin-bottom:1rem;">' +
                f'<span>#1 Best — {first}</span><span>#{c_total} — {last}</span></div>' +
                '<div style="font-size:.62rem;color:#94A3B8;text-transform:uppercase;letter-spacing:.08em;margin-bottom:.5rem;">All countries in this region (ranked by WEF score)</div>' +
                '<div style="display:flex;flex-wrap:wrap;gap:.35rem;">'
            )
            for ri,rc in enumerate(cont_ranked):
                is_cur = rc==ctry
                rc_wef = _safe_wef(rc)
                pb  = cont_color+"33" if is_cur else "rgba(30,41,59,0.70)"
                pbd = cont_color if is_cur else "rgba(100,116,139,0.40)"
                pfc = "white" if is_cur else "#CBD5E1"
                fw  = "700" if is_cur else "400"
                wef_c_rank = "#10B981" if rc_wef>=0.75 else ("#F59E0B" if rc_wef>=0.65 else "#E8426A")
                rk_html += (
                    f'<div style="background:{pb};border:1.5px solid {pbd};border-radius:20px;'
                    f'padding:.28rem 0;width:155px;display:inline-block;text-align:center;'
                    f'white-space:nowrap;overflow:hidden;text-overflow:ellipsis;'
                    f'font-size:.67rem;color:{pfc};font-weight:{fw};">' +
                    f'<span style="opacity:.65;">#{ri+1}</span> {rc} <span style="color:{wef_c_rank};opacity:.85;">({rc_wef:.3f})</span></div>'
                )
            rk_html += '</div></div>'
            st.markdown(rk_html, unsafe_allow_html=True)

        # ════════════════════════════════════════════════════════════════
        # SECTION 8 — CHILD MARRIAGE / EARLY FERTILITY RISK (conditional)
        # ════════════════════════════════════════════════════════════════
        HIGH_RISK = {
            "Niger","Mali","Chad","Central African Republic","Burkina Faso","Guinea","Mozambique",
            "South Sudan","Malawi","Somalia","Ethiopia","Madagascar","Tanzania","Uganda","Nigeria",
            "Cameroon","Sierra Leone","Liberia","Benin","Senegal","Zambia","Ivory Coast","DR Congo",
            "Republic of the Congo","Togo","Guinea-Bissau","Angola","Gambia","Rwanda","Eritrea",
            "Burundi","Zimbabwe","Ghana","Kenya","Sudan","Mauritania","Djibouti","Comoros",
            "Bangladesh","Nepal","Pakistan","India","Afghanistan",
            "Yemen","Iraq","Syria","Egypt","Jordan","Algeria","Morocco",
            "Bolivia","Honduras","Guatemala","Nicaragua","Haiti","Dominican Republic",
            "Papua New Guinea","Vanuatu","Solomon Islands","Timor-Leste",
        }
        MOD_RISK = {
            "Indonesia","Cambodia","Laos","Myanmar","Philippines",
            "Brazil","Colombia","Venezuela","Peru","Ecuador","Paraguay",
            "Ghana","Namibia","Lesotho","Eswatini","Tunisia","Libya",
        }
        if ctry in HIGH_RISK or ctry in MOD_RISK:
            rl   = "HIGH" if ctry in HIGH_RISK else "MODERATE"
            rc2  = "#E8426A" if rl=="HIGH" else "#F59E0B"
            ri2  = "🚨" if rl=="HIGH" else "⚠️"
            rbg  = "rgba(232,66,106,0.08)" if rl=="HIGH" else "rgba(245,158,11,0.06)"
            rbd  = "rgba(232,66,106,0.35)" if rl=="HIGH" else "rgba(245,158,11,0.25)"
            rtxt = (
                f"<b style='color:#FCA5A5;'>Girls in {ctry} face a high risk of early marriage and childbirth.</b> "
                f"When girls can't complete school — only {lit_v:.0f}% female literacy — they are often married young and have children before they're ready. "
                f"This traps them in a cycle: less education → fewer jobs → worse health outcomes for them and their children. "
                f"The single most impactful intervention: keeping girls in school through secondary level."
                if rl=="HIGH" else
                f"{ctry} shows moderate warning signs. With {lit_v:.0f}% female literacy and {lab_v:.0f}% workforce participation, "
                f"girls and young women still face real barriers. Targeted investment in girls' secondary education and vocational training is needed."
            )
            st.markdown(f'<div class="sec">{ri2} Early Fertility & Child Marriage Risk</div>', unsafe_allow_html=True)
            st.markdown(
                f'<div style="background:{rbg};border:1px solid {rbd};border-left:4px solid {rc2};border-radius:14px;padding:1.2rem 1.4rem;margin-bottom:.8rem;">' +
                f'<div style="display:flex;align-items:center;gap:.8rem;margin-bottom:.8rem;">' +
                f'<span style="font-size:1.6rem;">{ri2}</span>' +
                f'<div><div style="font-size:.6rem;color:{rc2};text-transform:uppercase;letter-spacing:.1em;font-weight:700;">{rl} RISK LEVEL</div>' +
                f'<div style="font-family:Merriweather,serif;font-size:1rem;font-weight:900;color:white;">Early Fertility Risk — {ctry}</div></div>' +
                '</div>' +
                f'<div style="display:flex;gap:.8rem;margin-bottom:.9rem;flex-wrap:wrap;">' +
                f'<div style="flex:1;min-width:80px;background:rgba(17,28,46,0.85);border-radius:10px;padding:.6rem .9rem;text-align:center;">' +
                f'<div style="font-family:Merriweather,serif;font-size:1.3rem;font-weight:900;color:#A7F3D0;">{lit_v:.0f}%</div>' +
                '<div style="font-size:.6rem;color:#94A3B8;text-transform:uppercase;margin-top:.1rem;">Female Literacy</div></div>' +
                f'<div style="flex:1;min-width:80px;background:rgba(17,28,46,0.85);border-radius:10px;padding:.6rem .9rem;text-align:center;">' +
                f'<div style="font-family:Merriweather,serif;font-size:1.3rem;font-weight:900;color:{lab_c};">{lab_v:.0f}%</div>' +
                '<div style="font-size:.6rem;color:#94A3B8;text-transform:uppercase;margin-top:.1rem;">Labour Participation</div></div>' +
                f'<div style="flex:1;min-width:80px;background:rgba(17,28,46,0.85);border-radius:10px;padding:.6rem .9rem;text-align:center;">' +
                f'<div style="font-family:Merriweather,serif;font-size:1.3rem;font-weight:900;color:{mat_c};">{cd["maternal"]}/100k</div>' +
                '<div style="font-size:.6rem;color:#94A3B8;text-transform:uppercase;margin-top:.1rem;">Maternal Mortality</div></div>' +
                '</div>' +
                f'<div style="font-size:.77rem;color:#CBD5E1;line-height:1.8;">{rtxt}</div>' +
                '</div>', unsafe_allow_html=True)

        # ════════════════════════════════════════════════════════════════
        # SECTION 9 — THE STORY BEHIND THE NUMBERS
        # ════════════════════════════════════════════════════════════════
        st.markdown('<div class="sec">🔎 The Story Behind the Numbers</div>', unsafe_allow_html=True)
        st.markdown('<div style="font-size:.72rem;color:#64748B;margin:-0.3rem 0 .8rem 0;line-height:1.6;">Statistics show what is happening. This section explains why — the historical, cultural, legal, and political forces that produced these numbers. Understanding the cause is the first step toward changing the outcome.</div>', unsafe_allow_html=True)
        st.markdown(
            f'<div style="background:rgba(17,28,46,0.85);border-left:4px solid {cont_color};'
            f'border-radius:14px;padding:1.2rem 1.5rem;margin-bottom:1rem;">' +
            f'<div style="font-size:.86rem;color:rgba(255,255,255,.78);line-height:1.9;">{cd["insight"]}</div>' +
            '</div>', unsafe_allow_html=True)

        # ════════════════════════════════════════════════════════════════
        # SECTION 10 — 2034 FORECAST
        # ════════════════════════════════════════════════════════════════
        st.markdown('<div class="sec">📊 What Could Change by 2034?</div>', unsafe_allow_html=True)
        st.markdown('<div style="font-size:.72rem;color:#64748B;margin:-0.3rem 0 .8rem 0;line-height:1.6;">The trajectory matters as much as the current position. A country at 20% today improving fast is very different from one at 35% stagnating. These projections show where each metric is heading if current trends continue — and where urgent intervention is needed to change course.</div>', unsafe_allow_html=True)
        st.markdown(
            '<div style="font-size:.74rem;color:#94A3B8;margin-bottom:.9rem;">' +
            'Projected based on current trajectory and global trend rates. Assumes no major policy changes.' +
            '</div>', unsafe_allow_html=True)

        def _scd(v, fallback=0.0):
            try: return float(str(v).replace("%","").replace("$","").replace(",","").strip())
            except: return fallback

        pred_items = [
            ("labour",     "Women Working (%)",          _scd(cd.get("labour","0")),     "%",   lab_c),
            ("parliament", "Women in Parliament (%)",    _scd(cd.get("parliament","0")), "%",   par_c),
            ("literacy",   "Female Literacy (%)",        _scd(cd.get("literacy","0")),   "%",   lit_c),
            ("internet",   "Internet Access (%)",        _scd(cd.get("internet","0")),   "%",   int_c),
            ("maternal",   "Maternal Mortality /100k",   _scd(cd.get("maternal","0")),   "",    mat_c),
            ("life",       "Life Expectancy (F)",         _scd(cd.get("life","0")),       " yrs",life_c),
        ]

        pred_html = (
            '<div style="background:rgba(17,28,46,0.85);border:1px solid rgba(124,58,237,.2);border-radius:16px;padding:1.3rem 1.6rem;margin-bottom:.8rem;">' +
            '<div style="display:flex;margin-bottom:.8rem;">' +
            '<div style="flex:1;font-size:.6rem;color:#94A3B8;text-transform:uppercase;">Indicator</div>' +
            '<div style="min-width:85px;text-align:center;font-size:.6rem;color:#94A3B8;text-transform:uppercase;">Now</div>' +
            '<div style="min-width:85px;text-align:center;font-size:.6rem;color:#C4B5FD;text-transform:uppercase;">2029</div>' +
            '<div style="min-width:85px;text-align:center;font-size:.6rem;color:#F9A8D4;text-transform:uppercase;">2034</div>' +
            '<div style="min-width:55px;text-align:center;font-size:.6rem;color:#94A3B8;text-transform:uppercase;">Change</div></div>'
        )
        for ind,lbl,curr,suffix,color in pred_items:
            p5  = predict_future(curr, ind, 5)
            p10 = predict_future(curr, ind, 10)
            v5  = p5.get(2029, curr)
            v10 = p10.get(2034, curr)
            diff= v10-curr
            imp = diff>0 if ind!="maternal" else diff<0
            dc  = "#10B981" if imp else "#E8426A"
            ds  = ("↑+" if diff>0 else "↓")+f"{abs(diff):.1f}"
            pred_html += (
                f'<div style="display:flex;align-items:center;padding:.45rem 0;border-bottom:1px solid white;">' +
                f'<div style="flex:1;font-size:.74rem;color:#94A3B8;">{lbl}</div>' +
                f'<div style="min-width:85px;text-align:center;font-family:Merriweather,serif;font-size:.9rem;font-weight:900;color:{color};">{curr:.1f}{suffix}</div>' +
                f'<div style="min-width:85px;text-align:center;font-size:.82rem;color:#C4B5FD;">{v5:.1f}{suffix}</div>' +
                f'<div style="min-width:85px;text-align:center;font-size:.82rem;color:#F9A8D4;">{v10:.1f}{suffix}</div>' +
                f'<div style="min-width:55px;text-align:center;font-size:.8rem;font-weight:700;color:{dc};">{ds}</div></div>'
            )
        pred_html += '</div>'
        st.markdown(pred_html, unsafe_allow_html=True)

        # trend callouts
        labour_2034 = predict_future(_scd(cd.get("labour","0")),"labour",10).get(2034,0)
        parl_2034   = predict_future(_scd(cd.get("parliament","0")),"parliament",10).get(2034,0)
        mat_2034    = predict_future(_scd(cd.get("maternal","0")),"maternal",10).get(2034,0)
        for ins in [trend_insight(cd.get("labour","0"),labour_2034,"labour",ctry),
                    trend_insight(cd.get("parliament","0"),parl_2034,"parliament",ctry),
                    trend_insight(cd.get("maternal","0"),mat_2034,"maternal",ctry)]:
            if ins:
                st.markdown(f'<div class="ins" style="margin-bottom:.4rem;">{ins}</div>', unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    if st.button("← Back to " + (cont or "Continent"), key="ctry_back_final"):
        st.session_state.page = "continent"
        st.rerun()


elif st.session_state.page == "compare_select":
    if st.button("← Back to Home", key="back_cmp_select"):
        st.session_state.page = "home"
        st.rerun()
    st.markdown("""
    <div style="text-align:center;padding:2rem 1rem 1rem;">
        <div style="font-family:Merriweather,serif;font-size:2rem;font-weight:900;
            background:linear-gradient(135deg,#fff 0%,#C4B5FD 50%,#F9A8D4 100%);
            -webkit-background-clip:text;-webkit-text-fill-color:transparent;margin-bottom:.5rem;">
            Compare Two Countries
        </div>
        <div style="font-size:.88rem;color:#64748B;max-width:500px;margin:0 auto;">
            Select any two countries to see a side-by-side breakdown of women's empowerment indicators.
        </div>
    </div>""", unsafe_allow_html=True)
    all_countries_list = sorted(COUNTRY_DATA.keys())
    cmp_c1, cmp_c2 = st.columns(2)
    with cmp_c1:
        c1_pick = st.selectbox("Country 1", options=[""] + all_countries_list,
                               format_func=lambda x: "Select first country..." if x == "" else x,
                               key="pick_c1")
    with cmp_c2:
        c2_pick = st.selectbox("Country 2", options=[""] + all_countries_list,
                               format_func=lambda x: "Select second country..." if x == "" else x,
                               key="pick_c2")
    if c1_pick and c2_pick and c1_pick != c2_pick:
        col_l, col_c, col_r = st.columns([1, 2, 1])
        with col_c:
            if st.button(f"⚖️ Compare {c1_pick} vs {c2_pick}", key="do_compare", use_container_width=True):
                st.session_state.compare_c1 = c1_pick
                st.session_state.compare_c2 = c2_pick
                st.session_state.page = "compare"
                st.rerun()
    elif c1_pick and c2_pick and c1_pick == c2_pick:
        st.warning("Please select two different countries.")

elif st.session_state.page == "compare":
    c1_name = st.session_state.get("compare_c1","")
    c2_name = st.session_state.get("compare_c2","")
    cd1 = COUNTRY_DATA.get(c1_name,{})
    cd2 = COUNTRY_DATA.get(c2_name,{})

    if st.button("Back to Home", key="back_cmp"):
        st.session_state.page = "home"
        st.rerun()

    st.markdown(
        f'<div style="background:linear-gradient(135deg,rgba(124,58,237,.2),rgba(232,66,106,.15));'
        f'border:1px solid rgba(124,58,237,.35);border-radius:20px;padding:1.5rem 2rem;margin-bottom:1.2rem;">'
        f'<div style="font-family:Merriweather,serif;font-size:1.8rem;font-weight:900;color:white;">'
        f'{c1_name} &nbsp;vs&nbsp; {c2_name}</div>'
        f'<div style="font-size:.82rem;color:#64748B;">Real-world side-by-side comparison · World Bank 2023 · WEF 2024</div>'
        '</div>', unsafe_allow_html=True)

    def safe(cd, key):
        v = cd.get(key,"0")
        try: return float(str(v).replace("$","").replace(",","").replace("%","").replace(" yrs",""))
        except: return 0.0

    METRICS = [
        ("labour",     "Women Working (%)",    "%",   "high", "#7C3AED"),
        ("parliament", "Women in Govt (%)",    "%",   "high", "#F9A8D4"),
        ("literacy",   "Women Who Can Read (%)",        "%",   "high", "#A7F3D0"),
        ("internet",   "Internet Access (%)",        "%",   "high", "#BAE6FD"),
        ("uni",        "Uni Enrollment (F) %",     "%",   "high", "#C4B5FD"),
        ("life",       "Life Expectancy (F) yrs",  " yrs","high", "#FDE68A"),
        ("pay_gap",    "Gender Pay Gap %",         "%",   "low",  "#E8426A"),
        ("maternal",   "Deaths in Childbirth /100k", "",    "low",  "#FCA5A5"),
        ("wef",        "WEF Score (×100)",         "",    "high", "#10B981"),
    ]

    wins1 = 0; wins2 = 0
    for key, label, suffix, better, color in METRICS:
        v1 = safe(cd1, key) * (100 if key=="wef" else 1)
        v2 = safe(cd2, key) * (100 if key=="wef" else 1)
        c1_better = (v1>v2 and better=="high") or (v1<v2 and better=="low")
        c2_better = (v2>v1 and better=="high") or (v2<v1 and better=="low")
        if c1_better: wins1 += 1
        if c2_better: wins2 += 1
        win_name  = c1_name if c1_better else (c2_name if c2_better else "Tie")
        win_color = "#10B981"
        bar1 = v1/(v1+v2)*100 if (v1+v2)>0 else 50
        bar2 = 100-bar1
        diff = abs(v1-v2)
        if key=="wef": v1_s=f"{v1:.1f}"; v2_s=f"{v2:.1f}"
        elif key in ["life"]: v1_s=f"{v1:.1f}{suffix}"; v2_s=f"{v2:.1f}{suffix}"
        else: v1_s=f"{v1:.1f}{suffix}"; v2_s=f"{v2:.1f}{suffix}"
        diff_note = "Equal" if diff<0.1 else f"{c1_name if c1_better else c2_name} better by {diff:.1f}"

        st.markdown(
            f'<div style="background:rgba(17,28,46,0.85);border-radius:12px;padding:.9rem 1.2rem;margin-bottom:.6rem;border-left:3px solid {color};">'
            f'<div style="display:flex;justify-content:space-between;margin-bottom:.5rem;">'
            f'<div style="font-size:.75rem;color:#94A3B8;text-transform:uppercase;letter-spacing:.08em;">{label}</div>'
            f'<div style="font-size:.7rem;color:{win_color};">{"🏆 " + win_name if win_name != "Tie" else "🤝 Tie"}</div></div>'
            '<div style="display:flex;justify-content:space-between;align-items:center;gap:1rem;">'
            f'<div style="text-align:center;flex:1;"><div style="font-family:Merriweather,serif;font-size:1.3rem;font-weight:900;color:#C4B5FD;">{v1_s}</div>'
            f'<div style="font-size:.7rem;color:#94A3B8;">{c1_name}</div></div>'
            '<div style="flex:2;"><div style="background:rgba(17,28,46,0.85);border-radius:4px;height:8px;overflow:hidden;display:flex;">'
            f'<div style="width:{bar1:.1f}%;background:#7C3AED;border-radius:4px 0 0 4px;"></div>'
            f'<div style="width:{bar2:.1f}%;background:#E8426A;border-radius:0 4px 4px 0;"></div></div>'
            f'<div style="font-size:.65rem;color:#94A3B8;text-align:center;margin-top:.25rem;">{diff_note}</div></div>'
            f'<div style="text-align:center;flex:1;"><div style="font-family:Merriweather,serif;font-size:1.3rem;font-weight:900;color:#F9A8D4;">{v2_s}</div>'
            f'<div style="font-size:.7rem;color:#94A3B8;">{c2_name}</div></div>'
            '</div></div>', unsafe_allow_html=True)

    overall = c1_name if wins1>wins2 else (c2_name if wins2>wins1 else "Tie")
    st.markdown(
        f'<div style="background:rgba(124,58,237,.12);border:1px solid rgba(124,58,237,.3);border-radius:14px;padding:1.1rem 1.4rem;margin-top:1rem;">'
        f'<div style="font-family:Merriweather,serif;font-size:1.1rem;color:white;margin-bottom:.4rem;">Overall Result</div>'
        f'<div style="font-size:.84rem;color:#CBD5E1;line-height:1.8;">'
        f'<b>{c1_name}</b> wins <b>{wins1}</b> of {len(METRICS)} metrics. <b>{c2_name}</b> wins <b>{wins2}</b>.<br>'
        f'Overall: <b style="color:#10B981;">{overall}</b> {"has better outcomes for women across most indicators." if overall!="Tie" else "— both countries are remarkably similar."}'
        '</div></div>', unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    if st.button("Back to Home", key="back_cmp2"):
        st.session_state.page = "home"
        st.rerun()





# ══════════════════════════════════════════════════════════════
# SUPPORT PAGE — Help for Women in Need
# ══════════════════════════════════════════════════════════════
elif st.session_state.page == "support":

    if st.button("← Back to Home", key="support_back"):
        st.session_state.page = "home"
        st.rerun()

    st.markdown("""
    <div style="text-align:center;padding:2.5rem 1rem 1.5rem;">
        <div style="font-family:Merriweather,serif;font-size:2.4rem;font-weight:900;
            background:linear-gradient(135deg,#fff 0%,#C4B5FD 50%,#F9A8D4 100%);
            -webkit-background-clip:text;-webkit-text-fill-color:transparent;
            line-height:1.2;margin-bottom:.8rem;">
            You Are Not Alone
        </div>
        <div style="font-size:1rem;color:#64748B;max-width:560px;margin:0 auto;line-height:1.7;">
            If you or someone you know is facing violence, discrimination, or any form of hardship —
            help exists. Here are real steps you can take and programs made for women like you.
        </div>
    </div>
    """, unsafe_allow_html=True)

    # ── Tab selector ──
    tab_options = {
        "safety":   ("🛡️", "Safety & Violence"),
        "money":    ("💰", "Money & Work"),
        "health":   ("🏥", "Health & Body"),
        "rights":   ("⚖️", "Know Your Rights"),
        "schemes":  ("🏛️", "Govt Schemes"),
    }
    tab_cols = st.columns(len(tab_options))
    for i, (tab_key, (tab_icon, tab_label)) in enumerate(tab_options.items()):
        with tab_cols[i]:
            is_active = st.session_state.support_tab == tab_key
            bg = "linear-gradient(135deg,#7C3AED,#6366F1)" if is_active else "rgba(17,28,46,0.85)"
            border = "#818CF8" if is_active else "rgba(56,189,248,0.2)"
            text_color = "#fff" if is_active else "#94A3B8"
            border_top = "3px solid #818CF8" if is_active else "1px solid rgba(56,189,248,0.2)"
            dot_html = '<div style="width:6px;height:6px;background:#C4B5FD;border-radius:50%;margin:.3rem auto 0;"></div>' if is_active else ""
            fw = "700" if is_active else "400"
            st.markdown(
                f'<div style="background:{bg};border-top:{border_top};border-left:1px solid {border};'
                f'border-right:1px solid {border};border-bottom:1px solid {border};border-radius:12px;'
                f'text-align:center;padding:.55rem .4rem;margin-bottom:.5rem;">'
                f'<div style="font-size:1.2rem;">{tab_icon}</div>'
                f'<div style="font-size:.65rem;color:{text_color};font-weight:{fw};margin-top:.2rem;">{tab_label}</div>'
                f'{dot_html}'
                f'</div>', unsafe_allow_html=True)
            if st.button(tab_label, key=f"tab_{tab_key}", use_container_width=True):
                st.session_state.support_tab = tab_key
                st.rerun()

    active = st.session_state.support_tab

    def support_card(icon, title, body, color="#7C3AED", tag=None):
        tag_html = f'<span style="background:{color}22;color:{color};border:1px solid {color}44;border-radius:20px;padding:.1rem .55rem;font-size:.6rem;font-weight:700;margin-left:.5rem;">{tag}</span>' if tag else ""
        st.markdown(
            f'<div style="background:rgba(17,28,46,0.90);border:1.5px solid rgba(167,139,250,0.2);backdrop-filter:blur(8px);'
            f'border-left:4px solid {color};border-radius:14px;padding:1.1rem 1.4rem;margin-bottom:.8rem;">'
            f'<div style="display:flex;align-items:center;gap:.5rem;margin-bottom:.6rem;">'
            f'<span style="font-size:1.3rem;">{icon}</span>'
            f'<span style="font-size:.88rem;font-weight:700;color:white;">{title}</span>{tag_html}'
            f'</div>'
            f'<div style="font-size:.78rem;color:#94A3B8;line-height:1.8;">{body}</div>'
            f'</div>', unsafe_allow_html=True)

    def step_card(steps, color="#7C3AED"):
        items = "".join(
            f'<div style="display:flex;gap:.7rem;align-items:flex-start;margin-bottom:.55rem;">'
            f'<div style="min-width:22px;height:22px;border-radius:50%;background:{color}33;'
            f'color:{color};font-size:.68rem;font-weight:700;display:flex;align-items:center;'
            f'justify-content:center;flex-shrink:0;margin-top:.1rem;">{i+1}</div>'
            f'<div style="font-size:.78rem;color:#CBD5E1;line-height:1.75;">{s}</div>'
            f'</div>'
            for i, s in enumerate(steps)
        )
        st.markdown(
            f'<div style="background:rgba(17,28,46,0.85);border-radius:12px;padding:1rem 1.2rem;'
            f'margin-bottom:.8rem;">{items}</div>', unsafe_allow_html=True)

    # ─────────────────────────────────────────────
    if active == "safety":
        st.markdown('<div class="sec">🛡️ If You Are Not Safe Right Now</div>', unsafe_allow_html=True)

        st.markdown(
            '<div style="background:rgba(232,66,106,.15);border:1px solid rgba(232,66,106,.4);'
            'border-radius:14px;padding:1.1rem 1.4rem;margin-bottom:1rem;">'
            '<div style="font-size:.88rem;font-weight:700;color:#FCA5A5;margin-bottom:.4rem;">🚨 If you are in immediate danger, call your local emergency number (112 / 911 / 100) right now.</div>'
            '<div style="font-size:.75rem;color:#94A3B8;line-height:1.7;">You do not need proof. You do not need to explain everything. Just say "I need help."</div>'
            '</div>', unsafe_allow_html=True)

        support_card("📞", "Call a Helpline", "Most countries have a free, 24/7 helpline for women facing violence. You can call anonymously. Some also have WhatsApp or chat options if calling is not safe.<br><br>🌍 <b>International:</b> UN Women — <b>unwomen.org</b><br>🇮🇳 <b>India:</b> Women Helpline — <b>181</b><br>🇺🇸 <b>USA:</b> National DV Hotline — <b>1-800-799-7233</b><br>🇬🇧 <b>UK:</b> Refuge — <b>0808 2000 247</b><br>🇿🇦 <b>South Africa:</b> GBV Command Centre — <b>0800 428 428</b>", "#E8426A", "FREE")

        support_card("🏠", "Find a Safe Place to Stay", "If you need to leave your home, domestic violence shelters exist in most cities. They are free, confidential, and will not turn you away. You can bring your children.<br><br>Search: <b>domestic violence shelter near me</b> on Google or ask any hospital, police station, or NGO to connect you.", "#F59E0B")

        st.markdown('<div class="sec">📋 Practical Steps to Stay Safe</div>', unsafe_allow_html=True)
        step_card([
            "Tell someone you trust — a friend, family member, neighbor, or coworker. You should not have to go through this alone.",
            "Save emergency numbers in your phone under a neutral name (like a contact name that looks ordinary).",
            "Keep important documents somewhere you can access them quickly — ID, passport, bank cards, children's papers.",
            "If you leave, take your phone charger, some cash, and medications. You can get everything else later.",
            "Contact a local NGO or legal aid center — they can help you get a restraining order or protection order for free.",
            "After you are safe, you can report the violence to police. You do not have to do this immediately. Go at your own pace.",
        ], "#E8426A")

        support_card("💬", "It Is Not Your Fault", "Violence against women is never caused by what you wore, said, or did. It is a choice made by the person who hurts you. You deserve safety, respect, and a life free from fear.", "#C4B5FD")

    # ─────────────────────────────────────────────
    elif active == "money":
        st.markdown('<div class="sec">💰 Taking Control of Your Money</div>', unsafe_allow_html=True)

        support_card("🏦", "Open Your Own Bank Account", "Having your own bank account gives you financial independence. Many banks have zero-fee accounts for women. You do not need your husband or family member's permission to open one in most countries.<br><br>Bring: your ID card or passport. Some banks accept a ration card or voter ID.", "#10B981", "STEP 1")

        support_card("📱", "Mobile Money & Digital Payments", "If you cannot easily go to a bank, mobile money (like M-Pesa, Paytm, bKash, or MoMo) lets you send, receive, and save money from your phone. Many are free to set up and require only a SIM card.", "#3B82F6")

        support_card("💼", "Finding Work — Where to Start",
            "You do not need a college degree to start earning. Here are real options:<br><br>"
            "• <b>Freelancing:</b> Cooking, tailoring, cleaning, tutoring, beauty services — start from home<br>"
            "• <b>Online work:</b> Data entry, transcription, customer support — no commute needed<br>"
            "• <b>Self-help groups (SHGs):</b> Join a women's group in your area — they share resources, loans, and skills<br>"
            "• <b>Vocational training:</b> Free or low-cost skill courses are available through government programs (see Govt Schemes tab)", "#F59E0B")

        st.markdown('<div class="sec">📋 Steps to Build Financial Safety</div>', unsafe_allow_html=True)
        step_card([
            "Open a bank account in your own name as soon as possible — even with a small amount.",
            "Start a small emergency fund. Even saving ₹50 or $2 a week adds up over time.",
            "Join a local women's self-help group or savings circle if available in your area.",
            "Learn about free government schemes for women entrepreneurs and get free training (see Govt Schemes tab).",
            "If you are being financially controlled by a partner, contact a legal aid center — this is a form of abuse and you have rights.",
            "Use free apps (like Google Pay, PhonePe, or similar) to track your spending and savings.",
        ], "#10B981")

        support_card("🤝", "Microfinance & Small Loans", "Organizations like <b>Grameen Bank, SEWA, Kashf Foundation, and BRAC</b> give small loans to women with no collateral needed. These loans help women start small businesses, buy equipment, or cover emergencies.", "#7C3AED")

    # ─────────────────────────────────────────────
    elif active == "health":
        st.markdown('<div class="sec">🏥 Your Health Matters</div>', unsafe_allow_html=True)

        st.markdown(
            '<div style="background:rgba(16,185,129,.1);border:1px solid rgba(16,185,129,.3);'
            'border-radius:14px;padding:1rem 1.4rem;margin-bottom:1rem;">'
            '<div style="font-size:.82rem;color:#A7F3D0;line-height:1.75;">'
            'Your body, your health, your choices. You have the right to healthcare, to say no, '
            'to know what is happening to your body, and to be treated with dignity by any doctor or nurse.'
            '</div></div>', unsafe_allow_html=True)

        support_card("🤰", "Pregnancy & Maternal Health", "You have the right to safe, free or low-cost antenatal (before birth) and postnatal (after birth) care in most countries.<br><br>"
            "• Register your pregnancy early at a government health center<br>"
            "• Antenatal checkups are usually free — go at least 4 times<br>"
            "• Ask for a female doctor or nurse if that makes you more comfortable<br>"
            "• If you have complications, go to the nearest hospital immediately — do not wait", "#F9A8D4")

        support_card("🧠", "Mental Health", "Depression, anxiety, and trauma are real health conditions — not weakness. Many women experience them after violence, loss, or stress. You deserve support.<br><br>"
            "• Talk to someone you trust<br>"
            "• Many NGOs offer free counseling for women<br>"
            "• Helplines also provide emotional support, not just crisis help<br>"
            "• If you feel like harming yourself, call a helpline immediately", "#C4B5FD")

        support_card("💊", "Accessing Medicines & Treatment", "If you cannot afford medicines or treatment:<br><br>"
            "• Government hospitals are free or very low-cost in most countries<br>"
            "• Generic medicines cost much less than branded ones — ask the doctor for a generic version<br>"
            "• Community health workers (ASHA workers in India, CHWs elsewhere) can help you access free care<br>"
            "• For HIV, tuberculosis, and maternal care — most governments provide treatment for free", "#10B981")

        st.markdown('<div class="sec">📋 Simple Health Steps Every Woman Should Know</div>', unsafe_allow_html=True)
        step_card([
            "Know your rights: you can refuse any medical procedure and ask questions about your own treatment.",
            "Get basic health screenings done regularly — blood pressure, blood sugar, cervical cancer screening if available.",
            "During pregnancy, take iron and folic acid tablets as prescribed — they protect both you and your baby.",
            "If you have experienced sexual violence, seek medical help within 72 hours — post-exposure medicines can help.",
            "Vaccines like HPV protect against cervical cancer — available free or low-cost in many countries.",
            "Talk to a doctor if you feel sad, empty, or overwhelmed for more than 2 weeks — this may be depression and it is treatable.",
        ], "#F9A8D4")

    # ─────────────────────────────────────────────
    elif active == "rights":
        st.markdown('<div class="sec">⚖️ Rights Every Woman Has</div>', unsafe_allow_html=True)

        support_card("🪪", "Right to Identity", "Every woman has the right to her own identity documents — ID card, passport, bank account — in her own name. No one can legally take these from you or prevent you from getting them.", "#C4B5FD", "UNIVERSAL")

        support_card("🏠", "Right to Property", "In most countries, women have the right to own land and property, including inheriting from their parents. If this right is being denied, a legal aid organization can help you claim it — usually for free.", "#F59E0B")

        support_card("💔", "Right to Leave a Marriage", "You have the right to divorce in most countries. A legal aid center can guide you through the process for free or very low cost. You can also apply for child support and alimony.", "#E8426A")

        support_card("⚖️", "Right to Report Violence", "Domestic violence, sexual assault, and harassment are crimes in most countries. You have the right to report them to police. You can also get a protection order to legally stop someone from coming near you.", "#7C3AED")

        support_card("💼", "Right to Work Equally", "Employers are not allowed to pay you less than a man for the same work, fire you because you are pregnant, or harass you at work. If this happens, you can complain to a labor authority or contact a women's rights NGO.", "#10B981")

        support_card("🎓", "Right to Education", "Every girl has the right to go to school. If a girl in your family or community is being stopped from attending school, you can report this to local authorities or organizations like UNICEF and Save the Children.", "#3B82F6")

        st.markdown('<div class="sec">📋 How to Get Free Legal Help</div>', unsafe_allow_html=True)
        step_card([
            "Search for 'legal aid for women' or 'women's rights NGO' in your city or country.",
            "Many bar associations and law schools offer free legal help clinics — check if one is near you.",
            "In India: call the National Legal Services Authority (NALSA) — 15100. They provide free lawyers.",
            "In many countries, courts have a 'legal aid desk' — go to the courthouse and ask.",
            "UN Women and local partner organizations often run free legal clinics in many countries.",
            "Keep copies of all documents — agreements, receipts, messages — they may be needed as evidence.",
        ], "#C4B5FD")

    # ─────────────────────────────────────────────
    elif active == "schemes":
        st.markdown('<div class="sec">🏛️ Government Programs Made for Women</div>', unsafe_allow_html=True)

        st.markdown(
            '<div style="background:rgba(59,130,246,.1);border:1px solid rgba(59,130,246,.3);'
            'border-radius:14px;padding:1rem 1.4rem;margin-bottom:1rem;">'
            '<div style="font-size:.8rem;color:#BAE6FD;line-height:1.75;">'
            'Governments around the world have created programs specifically to help women with money, health, education, and safety. '
            'Many women do not know these exist. Check if you qualify — most are free.'
            '</div></div>', unsafe_allow_html=True)

        def scheme_card(country_flag, country, scheme_name, what_it_does, who_qualifies, how_to_apply, color):
            st.markdown(
                f'<div style="background:rgba(17,28,46,0.90);border:1.5px solid rgba(167,139,250,0.2);backdrop-filter:blur(8px);'
                f'border-radius:16px;padding:1.1rem 1.4rem;margin-bottom:.9rem;">'
                f'<div style="display:flex;align-items:center;gap:.6rem;margin-bottom:.7rem;">'
                f'<span style="font-size:1.4rem;">{country_flag}</span>'
                f'<div>'
                f'<div style="font-size:.62rem;color:#94A3B8;text-transform:uppercase;letter-spacing:.08em;">{country}</div>'
                f'<div style="font-size:.88rem;font-weight:700;color:{color};">{scheme_name}</div>'
                f'</div></div>'
                f'<div style="font-size:.77rem;color:#CBD5E1;line-height:1.75;margin-bottom:.6rem;">{what_it_does}</div>'
                f'<div style="display:flex;gap:.5rem;flex-wrap:wrap;">'
                f'<div style="background:rgba(30,41,59,0.80);border-radius:8px;padding:.4rem .7rem;font-size:.7rem;color:#94A3B8;">👤 <b style="color:#CBD5E1">Who:</b> {who_qualifies}</div>'
                f'<div style="background:rgba(30,41,59,0.80);border-radius:8px;padding:.4rem .7rem;font-size:.7rem;color:#94A3B8;">📍 <b style="color:#CBD5E1">Apply:</b> {how_to_apply}</div>'
                f'</div></div>', unsafe_allow_html=True)

        scheme_card("🇮🇳", "India", "PM Ujjwala Yojana", "Free cooking gas (LPG) cylinder and stove for women from poor families. Reduces smoke-related health problems from firewood cooking.", "Women from BPL (Below Poverty Line) households", "Visit nearest ration shop or gas agency with Aadhaar card", "#F59E0B")
        scheme_card("🇮🇳", "India", "Beti Bachao Beti Padhao", "Financial support and awareness programs to ensure girls are born, survive, and get educated. Includes free education up to class 12 for girls in many states.", "All girl children — especially from low-income families", "Enroll at local Anganwadi center or school", "#F9A8D4")
        scheme_card("🇮🇳", "India", "PM Matru Vandana Yojana", "₹5,000 cash benefit to pregnant and breastfeeding mothers for their first child. Paid in 3 installments to encourage proper nutrition and hospital delivery.", "Pregnant women expecting first child aged 19+", "Apply at nearest health center (ASHA worker can help)", "#10B981")
        scheme_card("🇧🇩", "Bangladesh", "Female Secondary School Stipend", "Monthly cash stipend for girls to stay in secondary school. Reduces dropout caused by early marriage and poverty.", "Girls in grades 6–12 from low-income families", "Apply through school headmaster", "#3B82F6")
        scheme_card("🇿🇦", "South Africa", "Child Support Grant", "Monthly cash grant (R480) for caregivers — mostly women — looking after children. Helps cover food, clothing, and school fees.", "Primary caregiver of a child under 18, low income", "Apply at nearest SASSA office with ID and child's birth certificate", "#7C3AED")
        scheme_card("🇰🇪", "Kenya", "Inua Jamii Cash Transfer", "Monthly cash transfer of KES 2,000 for elderly women and people with disabilities. Helps cover basic needs.", "Women aged 70+, or 65+ in Arid & Semi-Arid areas", "Enroll through local chief's office or Ministry of Labour", "#E8426A")
        scheme_card("🇲🇽", "Mexico", "Sembrando Vida", "Monthly income + training for women in agriculture to help them grow food and earn independently.", "Women in rural areas who own or work farmland", "Register at nearest SADER or Sembrando Vida office", "#10B981")
        scheme_card("🇧🇷", "Brazil", "Bolsa Família", "Monthly cash payment to low-income families — received by mothers. Linked to children attending school and health checkups, keeping families healthier.", "Low-income families — mother receives the payment", "Register at CRAS center (Centro de Referência de Assistência Social)", "#F59E0B")
        scheme_card("🌍", "Global", "UNHCR Cash Assistance (Refugees)", "Cash grants for refugee women and families to cover basic needs. Available in 80+ countries.", "Refugee women and families registered with UNHCR", "Register with UNHCR in your country of residence", "#C4B5FD")

        st.markdown('<div class="sec">📋 How to Find Government Programs in Your Country</div>', unsafe_allow_html=True)
        step_card([
            "Search online: '[your country] government schemes for women' — most governments list them publicly.",
            "Visit your nearest government social services office, health center, or district office and ask what you qualify for.",
            "Ask a local NGO, community health worker, or ASHA/CHW worker — they often know about all available schemes.",
            "Check the UN Women website (unwomen.org) for country-specific programs and resources.",
            "In many countries, mobile apps (like UMANG in India) list all government schemes you can apply for.",
            "Do not pay anyone to apply for a government scheme — legitimate programs are always free.",
        ], "#3B82F6")

    # Footer
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown(
        '<div style="background:rgba(124,58,237,.08);border:1px solid rgba(124,58,237,.2);'
        'border-radius:14px;padding:1rem 1.4rem;text-align:center;margin-top:.5rem;">'
        '<div style="font-size:.8rem;color:#64748B;line-height:1.8;">'
        'This page was made to help women who are facing difficult situations. '
        'If you know someone who needs this, share it with them.<br>'
        '<b style="color:#C4B5FD;">You deserve safety. You deserve dignity. You deserve support.</b>'
        '</div></div>', unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)