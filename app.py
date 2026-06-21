"""
app.py — Netflix Content Intelligence Platform
Complete UI Redesign: Futuristic Analytics Portal
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import joblib, warnings

warnings.filterwarnings("ignore")

st.set_page_config(
    page_title="Netflix Intelligence",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ═══════════════════════════════════════════════════════════════
#  DESIGN SYSTEM — CSS
# ═══════════════════════════════════════════════════════════════
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&family=Space+Grotesk:wght@400;500;600;700&display=swap');

/* ─── RESET & BASE ─── */
*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

html, body,
[data-testid="stAppViewContainer"],
[data-testid="stMain"],
.main .block-container {
    background: #050816 !important;
    color: #e2e8f0;
    font-family: 'Inter', sans-serif;
}

.main .block-container {
    padding: 0 2rem 4rem 2rem !important;
    max-width: 1400px !important;
}

/* Hide Streamlit chrome */
#MainMenu, footer, header,
[data-testid="stToolbar"],
[data-testid="stDecoration"],
[data-testid="collapsedControl"] { display: none !important; }

/* ─── SIDEBAR ─── */
[data-testid="stSidebar"] {
    background: rgba(5,8,22,0.97) !important;
    border-right: 1px solid rgba(124,58,237,0.2);
    backdrop-filter: blur(20px);
}
[data-testid="stSidebar"] > div { padding-top: 1rem; }
[data-testid="stSidebar"] * { color: #cbd5e1 !important; }
[data-testid="stSidebar"] .stSelectbox > div > div {
    background: rgba(124,58,237,0.08) !important;
    border: 1px solid rgba(124,58,237,0.25) !important;
    border-radius: 10px !important;
    color: #e2e8f0 !important;
}

/* Scrollbar */
::-webkit-scrollbar { width: 4px; height: 4px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb { background: linear-gradient(180deg,#7c3aed,#06b6d4); border-radius: 4px; }

/* ─── TOP NAV BAR SHELL ─── */
.nav-shell {
    position: sticky;
    top: 0;
    z-index: 999;
    background: rgba(5,8,22,0.88);
    backdrop-filter: blur(24px);
    -webkit-backdrop-filter: blur(24px);
    border-bottom: 1px solid rgba(255,255,255,0.06);
    margin: 0 -2rem 0 -2rem;
    padding: 0 2rem;
    display: flex;
    align-items: center;
    justify-content: space-between;
    height: 64px;
    gap: 24px;
}
.nav-logo {
    display: flex;
    align-items: center;
    gap: 10px;
    flex-shrink: 0;
}
.nav-logo-icon {
    width: 32px; height: 32px;
    background: linear-gradient(135deg,#7c3aed,#06b6d4);
    border-radius: 8px;
    display: flex; align-items: center; justify-content: center;
    font-size: 16px;
}
.nav-logo-text {
    font-family: 'Space Grotesk', sans-serif;
    font-weight: 700;
    font-size: 1.1rem;
    background: linear-gradient(90deg,#a78bfa,#38bdf8);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}
.nav-badge {
    font-size: 0.7rem;
    background: rgba(124,58,237,0.2);
    color: #a78bfa;
    padding: 2px 10px;
    border-radius: 20px;
    border: 1px solid rgba(124,58,237,0.3);
    flex-shrink: 0;
    white-space: nowrap;
}

/* ─── SEGMENTED CONTROL — FUTURISTIC NAV PILLS ─── */
/* Push it to fill the center zone */
[data-testid="stSegmentedControl"] {
    margin-bottom: 0 !important;
}
/* The pill container bar */
[data-testid="stSegmentedControl"] > div {
    background: rgba(255,255,255,0.04) !important;
    border: 1px solid rgba(255,255,255,0.08) !important;
    border-radius: 12px !important;
    padding: 4px !important;
    gap: 2px !important;
    display: flex !important;
}
/* Hide the auto-generated label above it */
[data-testid="stSegmentedControl"] + div,
[data-testid="stWidgetLabel"]:has(+ [data-testid="stSegmentedControl"]) {
    display: none !important;
}
/* Every pill label */
[data-testid="stSegmentedControl"] label {
    background: transparent !important;
    border: 1px solid transparent !important;
    border-radius: 8px !important;
    color: #64748b !important;
    font-size: 0.83rem !important;
    font-weight: 500 !important;
    font-family: 'Inter', sans-serif !important;
    padding: 6px 20px !important;
    cursor: pointer !important;
    transition: color 0.2s, background 0.2s, border-color 0.2s, box-shadow 0.2s !important;
    white-space: nowrap !important;
    user-select: none !important;
}
[data-testid="stSegmentedControl"] label:hover {
    color: #c4b5fd !important;
    background: rgba(124,58,237,0.08) !important;
}
/* Selected pill — Streamlit sets aria-checked or data-checked */
[data-testid="stSegmentedControl"] label[data-checked="true"],
[data-testid="stSegmentedControl"] label[aria-checked="true"],
[data-testid="stSegmentedControl"] input:checked + div {
    background: linear-gradient(135deg,rgba(124,58,237,0.38),rgba(6,182,212,0.18)) !important;
    color: #f1f5f9 !important;
    border-color: rgba(124,58,237,0.5) !important;
    box-shadow: 0 0 18px rgba(124,58,237,0.22), inset 0 1px 0 rgba(255,255,255,0.06) !important;
}
/* Hide the actual radio inputs */
[data-testid="stSegmentedControl"] input[type="radio"] {
    position: absolute !important;
    opacity: 0 !important;
    width: 0 !important; height: 0 !important;
    pointer-events: none !important;
}

/* ─── GRADIENT MESH BACKGROUND ─── */
.mesh-bg {
    position: fixed;
    top: 0; left: 0; right: 0; bottom: 0;
    z-index: -1;
    pointer-events: none;
    overflow: hidden;
}
.mesh-orb {
    position: absolute;
    border-radius: 50%;
    filter: blur(100px);
    opacity: 0.12;
}
.orb1 { width:600px; height:600px; background:#7c3aed; top:-200px; right:-100px; animation: float1 8s ease-in-out infinite; }
.orb2 { width:400px; height:400px; background:#06b6d4; bottom:-100px; left:-100px; animation: float2 10s ease-in-out infinite; }
.orb3 { width:300px; height:300px; background:#2563eb; top:50%; left:40%; animation: float3 12s ease-in-out infinite; }

@keyframes float1 { 0%,100%{transform:translate(0,0)} 50%{transform:translate(-30px,20px)} }
@keyframes float2 { 0%,100%{transform:translate(0,0)} 50%{transform:translate(20px,-30px)} }
@keyframes float3 { 0%,100%{transform:translate(0,0)} 50%{transform:translate(-20px,20px)} }

/* ─── HERO SECTION ─── */
.hero-wrap {
    position: relative;
    padding: 72px 0 56px;
    text-align: center;
    overflow: hidden;
}
.hero-eyebrow {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    background: rgba(124,58,237,0.12);
    border: 1px solid rgba(124,58,237,0.3);
    border-radius: 100px;
    padding: 6px 16px;
    font-size: 0.78rem;
    font-weight: 500;
    color: #a78bfa;
    letter-spacing: 0.05em;
    text-transform: uppercase;
    margin-bottom: 24px;
}
.hero-dot { width:6px; height:6px; background:#a78bfa; border-radius:50%; animation:pulse 2s ease-in-out infinite; }
@keyframes pulse { 0%,100%{opacity:1} 50%{opacity:0.3} }

.hero-title {
    font-family: 'Space Grotesk', sans-serif;
    font-size: clamp(2.4rem, 5vw, 4rem);
    font-weight: 800;
    line-height: 1.1;
    letter-spacing: -0.02em;
    color: #f8fafc;
    margin-bottom: 20px;
}
.hero-title span {
    background: linear-gradient(135deg, #7c3aed 0%, #2563eb 50%, #06b6d4 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}
.hero-sub {
    font-size: 1.1rem;
    color: #64748b;
    max-width: 560px;
    margin: 0 auto 48px;
    line-height: 1.7;
}

/* ─── KPI CARDS ─── */
.kpi-grid {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 16px;
    margin-bottom: 40px;
}
.kpi-card {
    position: relative;
    background: rgba(255,255,255,0.03);
    border: 1px solid rgba(255,255,255,0.07);
    border-radius: 20px;
    padding: 24px;
    overflow: hidden;
    transition: transform 0.3s cubic-bezier(.34,1.56,.64,1), box-shadow 0.3s;
    cursor: default;
}
.kpi-card::before {
    content: '';
    position: absolute;
    inset: 0;
    border-radius: 20px;
    padding: 1px;
    background: linear-gradient(135deg,rgba(124,58,237,0.4),rgba(6,182,212,0.2),transparent);
    -webkit-mask: linear-gradient(#fff 0 0) content-box, linear-gradient(#fff 0 0);
    -webkit-mask-composite: xor;
    mask-composite: exclude;
    opacity: 0;
    transition: opacity 0.3s;
}
.kpi-card:hover { transform: translateY(-6px); box-shadow: 0 24px 64px rgba(124,58,237,0.18); }
.kpi-card:hover::before { opacity: 1; }
.kpi-card-glow {
    position: absolute;
    width: 120px; height: 120px;
    border-radius: 50%;
    filter: blur(50px);
    opacity: 0;
    transition: opacity 0.3s;
    top: -20px; right: -20px;
}
.kpi-card:hover .kpi-card-glow { opacity: 0.3; }
.kpi-icon {
    width: 40px; height: 40px;
    border-radius: 12px;
    display: flex; align-items: center; justify-content: center;
    font-size: 1.2rem;
    margin-bottom: 16px;
}
.kpi-value {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 2.2rem;
    font-weight: 700;
    color: #f1f5f9;
    line-height: 1;
    margin-bottom: 6px;
    letter-spacing: -0.02em;
}
.kpi-label { font-size: 0.8rem; color: #475569; font-weight: 500; text-transform: uppercase; letter-spacing: 0.08em; }
.kpi-delta {
    display: inline-flex;
    align-items: center;
    gap: 4px;
    font-size: 0.75rem;
    font-weight: 600;
    margin-top: 10px;
    padding: 3px 8px;
    border-radius: 100px;
}
.kpi-delta.up { color: #34d399; background: rgba(52,211,153,0.1); }
.kpi-delta.neutral { color: #a78bfa; background: rgba(167,139,250,0.1); }

/* ─── CHART CARDS ─── */
.chart-card {
    background: rgba(255,255,255,0.025);
    border: 1px solid rgba(255,255,255,0.07);
    border-radius: 20px;
    padding: 24px;
    margin-bottom: 20px;
    position: relative;
    overflow: hidden;
    transition: border-color 0.3s, box-shadow 0.3s;
}
.chart-card:hover {
    border-color: rgba(124,58,237,0.3);
    box-shadow: 0 0 40px rgba(124,58,237,0.08);
}
.chart-card::after {
    content: '';
    position: absolute;
    top: 0; left: 0;
    width: 100%; height: 2px;
    background: linear-gradient(90deg,#7c3aed,#2563eb,#06b6d4);
    opacity: 0;
    transition: opacity 0.3s;
}
.chart-card:hover::after { opacity: 1; }
.chart-header {
    display: flex;
    align-items: flex-start;
    justify-content: space-between;
    margin-bottom: 20px;
}
.chart-title {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 1rem;
    font-weight: 600;
    color: #e2e8f0;
    margin-bottom: 4px;
}
.chart-sub { font-size: 0.78rem; color: #475569; }
.chart-badge {
    font-size: 0.72rem;
    padding: 4px 10px;
    border-radius: 100px;
    background: rgba(124,58,237,0.12);
    color: #a78bfa;
    border: 1px solid rgba(124,58,237,0.2);
    white-space: nowrap;
}

/* ─── SECTION HEADER ─── */
.section-header {
    margin-bottom: 24px;
    padding-bottom: 16px;
    border-bottom: 1px solid rgba(255,255,255,0.06);
}
.section-tag {
    font-size: 0.72rem;
    font-weight: 600;
    color: #7c3aed;
    text-transform: uppercase;
    letter-spacing: 0.1em;
    margin-bottom: 8px;
}
.section-h2 {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 1.6rem;
    font-weight: 700;
    color: #f1f5f9;
    letter-spacing: -0.02em;
}
.section-desc { font-size: 0.88rem; color: #475569; margin-top: 6px; }

/* ─── FILTER STRIP ─── */
.filter-strip {
    background: rgba(255,255,255,0.02);
    border: 1px solid rgba(255,255,255,0.06);
    border-radius: 16px;
    padding: 16px 20px;
    margin-bottom: 24px;
    display: flex;
    align-items: center;
    gap: 12px;
    flex-wrap: wrap;
}
.filter-label {
    font-size: 0.75rem;
    font-weight: 600;
    color: #475569;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    white-space: nowrap;
}

/* ─── CONTENT EXPLORER CARDS ─── */
.catalog-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
    gap: 16px;
    margin-bottom: 28px;
}
.catalog-card {
    background: rgba(255,255,255,0.03);
    border: 1px solid rgba(255,255,255,0.07);
    border-radius: 16px;
    padding: 20px;
    position: relative;
    overflow: hidden;
    transition: all 0.3s cubic-bezier(.34,1.56,.64,1);
    cursor: pointer;
}
.catalog-card:hover {
    transform: translateY(-4px) scale(1.02);
    border-color: rgba(124,58,237,0.4);
    box-shadow: 0 16px 48px rgba(124,58,237,0.15);
}
.catalog-card-type {
    font-size: 0.68rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    padding: 3px 8px;
    border-radius: 6px;
    display: inline-block;
    margin-bottom: 12px;
}
.catalog-card-type.movie { background: rgba(124,58,237,0.15); color: #a78bfa; }
.catalog-card-type.show  { background: rgba(6,182,212,0.15);  color: #67e8f9; }
.catalog-card-title {
    font-size: 0.9rem;
    font-weight: 600;
    color: #f1f5f9;
    margin-bottom: 8px;
    line-height: 1.3;
    display: -webkit-box;
    -webkit-line-clamp: 2;
    -webkit-box-orient: vertical;
    overflow: hidden;
}
.catalog-card-meta { font-size: 0.75rem; color: #475569; margin-bottom: 12px; }
.catalog-card-scores {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding-top: 12px;
    border-top: 1px solid rgba(255,255,255,0.06);
}
.score-pill {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 2px;
}
.score-pill .val { font-size: 1rem; font-weight: 700; color: #e2e8f0; }
.score-pill .lbl { font-size: 0.62rem; color: #475569; text-transform: uppercase; letter-spacing: 0.06em; }
.score-success { color: #7c3aed !important; }
.catalog-card-bar {
    position: absolute;
    bottom: 0; left: 0;
    height: 2px;
    background: linear-gradient(90deg,#7c3aed,#06b6d4);
    transition: width 0.3s;
}

/* ─── SEARCH BAR ─── */
.search-wrap {
    position: relative;
    margin-bottom: 20px;
}

/* ─── CHIP FILTERS ─── */
.chip-row {
    display: flex;
    gap: 8px;
    flex-wrap: wrap;
    margin-bottom: 20px;
}
.chip {
    padding: 6px 14px;
    border-radius: 100px;
    font-size: 0.78rem;
    font-weight: 500;
    border: 1px solid rgba(255,255,255,0.1);
    color: #64748b;
    background: rgba(255,255,255,0.03);
    cursor: pointer;
    transition: all 0.2s;
    white-space: nowrap;
}
.chip.active {
    background: rgba(124,58,237,0.2);
    border-color: rgba(124,58,237,0.5);
    color: #a78bfa;
}

/* ─── INSIGHT CARDS ─── */
.insight-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 14px;
    margin-top: 24px;
}
.insight-card {
    background: rgba(255,255,255,0.025);
    border: 1px solid rgba(255,255,255,0.06);
    border-radius: 16px;
    padding: 18px 20px;
    display: flex;
    gap: 14px;
    align-items: flex-start;
    transition: all 0.2s;
}
.insight-card:hover { border-color: rgba(124,58,237,0.3); transform: translateY(-2px); }
.insight-icon {
    width: 36px; height: 36px;
    border-radius: 10px;
    display: flex; align-items: center; justify-content: center;
    font-size: 1rem;
    flex-shrink: 0;
}
.insight-text { font-size: 0.85rem; color: #cbd5e1; line-height: 1.5; }
.insight-text b { color: #e2e8f0; }

/* ─── AI PREDICTOR ─── */
.predictor-layout {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 20px;
    align-items: start;
}
.input-panel {
    background: rgba(255,255,255,0.025);
    border: 1px solid rgba(255,255,255,0.07);
    border-radius: 20px;
    padding: 28px;
}
.input-panel-title {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 1.1rem;
    font-weight: 600;
    color: #e2e8f0;
    margin-bottom: 24px;
    display: flex;
    align-items: center;
    gap: 10px;
}
.result-panel {
    background: rgba(255,255,255,0.025);
    border: 1px solid rgba(255,255,255,0.07);
    border-radius: 20px;
    padding: 28px;
    min-height: 400px;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
}
.score-ring-wrap {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 16px;
    padding: 24px 0;
}
.score-big {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 5rem;
    font-weight: 800;
    letter-spacing: -0.04em;
    line-height: 1;
}
.score-grade {
    font-size: 1rem;
    font-weight: 600;
    padding: 8px 20px;
    border-radius: 100px;
    border: 1px solid;
}
.recommendation-grid {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 12px;
    margin-top: 20px;
    width: 100%;
}
.rec-card {
    background: rgba(124,58,237,0.06);
    border: 1px solid rgba(124,58,237,0.2);
    border-radius: 12px;
    padding: 14px 16px;
    font-size: 0.82rem;
    color: #cbd5e1;
    line-height: 1.5;
}
.rec-card strong { color: #a78bfa; display: block; margin-bottom: 4px; font-size: 0.72rem; text-transform: uppercase; letter-spacing: 0.06em; }
.model-spec-row {
    display: grid;
    grid-template-columns: repeat(5, 1fr);
    gap: 12px;
    margin-top: 20px;
}
.model-spec {
    background: rgba(255,255,255,0.02);
    border: 1px solid rgba(255,255,255,0.06);
    border-radius: 12px;
    padding: 14px 16px;
    text-align: center;
}
.model-spec-val { font-size: 1rem; font-weight: 700; color: #a78bfa; margin-bottom: 4px; }
.model-spec-key { font-size: 0.7rem; color: #475569; text-transform: uppercase; letter-spacing: 0.06em; }

/* ─── TABLEAU PAGE ─── */
.tableau-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 20px;
}
.tableau-tabs {
    display: flex;
    gap: 4px;
    background: rgba(255,255,255,0.03);
    padding: 4px;
    border-radius: 14px;
    border: 1px solid rgba(255,255,255,0.07);
    flex-wrap: wrap;
}
.tableau-tab {
    padding: 8px 18px;
    border-radius: 10px;
    font-size: 0.82rem;
    font-weight: 500;
    color: #64748b;
    transition: all 0.2s;
    cursor: pointer;
    white-space: nowrap;
}
.tableau-tab.active {
    background: linear-gradient(135deg,rgba(124,58,237,0.3),rgba(6,182,212,0.15));
    color: #e2e8f0;
    border: 1px solid rgba(124,58,237,0.35);
}
.tableau-frame {
    background: rgba(255,255,255,0.02);
    border: 1px solid rgba(124,58,237,0.2);
    border-radius: 20px;
    overflow: hidden;
    position: relative;
}
.tableau-frame::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 2px;
    background: linear-gradient(90deg,#7c3aed,#2563eb,#06b6d4);
    z-index: 1;
}
.setup-box {
    background: rgba(124,58,237,0.06);
    border: 1px solid rgba(124,58,237,0.2);
    border-radius: 16px;
    padding: 28px 32px;
    margin-top: 20px;
}
.setup-box h3 {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 1rem;
    font-weight: 600;
    color: #a78bfa;
    margin-bottom: 16px;
    display: flex;
    align-items: center;
    gap: 8px;
}
.setup-step {
    display: flex;
    align-items: flex-start;
    gap: 14px;
    margin-bottom: 14px;
}
.step-num {
    width: 24px; height: 24px;
    background: linear-gradient(135deg,#7c3aed,#2563eb);
    border-radius: 50%;
    display: flex; align-items: center; justify-content: center;
    font-size: 0.72rem;
    font-weight: 700;
    color: white;
    flex-shrink: 0;
    margin-top: 1px;
}
.step-text { font-size: 0.85rem; color: #94a3b8; line-height: 1.6; }
.step-text code {
    background: rgba(255,255,255,0.06);
    padding: 1px 6px;
    border-radius: 4px;
    font-size: 0.82rem;
    color: #67e8f9;
}

/* ─── DATA TABLE ─── */
.stDataFrame { border-radius: 12px !important; overflow: hidden; }
[data-testid="stDataFrame"] > div { border-radius: 12px !important; }

/* ─── STREAMLIT WIDGET OVERRIDES ─── */
div[data-testid="stSelectbox"] > div > div,
div[data-testid="stMultiSelect"] > div > div {
    background: rgba(255,255,255,0.04) !important;
    border: 1px solid rgba(255,255,255,0.1) !important;
    border-radius: 10px !important;
    color: #e2e8f0 !important;
}
div[data-testid="stTextInput"] > div > div > input {
    background: rgba(255,255,255,0.04) !important;
    border: 1px solid rgba(255,255,255,0.1) !important;
    border-radius: 10px !important;
    color: #e2e8f0 !important;
    font-size: 0.95rem;
}
div[data-testid="stTextInput"] > div > div > input:focus {
    border-color: rgba(124,58,237,0.5) !important;
    box-shadow: 0 0 0 3px rgba(124,58,237,0.12) !important;
}
.stSlider > div > div > div > div { background: linear-gradient(90deg,#7c3aed,#06b6d4) !important; }
.stSlider > div > div > div > div > div { border-color: #7c3aed !important; }
div.stButton > button {
    background: linear-gradient(135deg, #7c3aed, #2563eb) !important;
    color: white !important;
    border: none !important;
    border-radius: 12px !important;
    padding: 12px 32px !important;
    font-weight: 600 !important;
    font-size: 0.9rem !important;
    letter-spacing: 0.02em !important;
    transition: all 0.2s !important;
    width: 100%;
}
div.stButton > button:hover {
    opacity: 0.85 !important;
    transform: translateY(-1px) !important;
    box-shadow: 0 8px 24px rgba(124,58,237,0.35) !important;
}
.stExpander {
    background: rgba(255,255,255,0.02) !important;
    border: 1px solid rgba(255,255,255,0.07) !important;
    border-radius: 12px !important;
}
label, .stSelectbox label, .stMultiSelect label,
.stSlider label, .stTextInput label { color: #64748b !important; font-size: 0.8rem !important; font-weight: 500 !important; text-transform: uppercase !important; letter-spacing: 0.06em !important; }
</style>
""", unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════════
#  HELPERS & CONSTANTS
# ═══════════════════════════════════════════════════════════════
PALETTE = ["#7c3aed","#2563eb","#06b6d4","#10b981","#f59e0b",
           "#ec4899","#8b5cf6","#3b82f6","#14b8a6","#f97316"]

PLOTLY_LAYOUT = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(color="#94a3b8", family="Inter", size=12),
    margin=dict(l=10, r=10, t=36, b=10),
    colorway=PALETTE,
    legend=dict(bgcolor="rgba(0,0,0,0)", bordercolor="rgba(255,255,255,0.07)",
                borderwidth=1, font=dict(size=11)),
    xaxis=dict(gridcolor="rgba(255,255,255,0.04)", zerolinecolor="rgba(255,255,255,0.08)"),
    yaxis=dict(gridcolor="rgba(255,255,255,0.04)", zerolinecolor="rgba(255,255,255,0.08)"),
)

def style_fig(fig, height=340):
    fig.update_layout(**PLOTLY_LAYOUT, height=height)
    return fig

@st.cache_data(show_spinner=False)
def load_data():
    return pd.read_csv("netflix_clean.csv")

@st.cache_resource(show_spinner=False)
def load_model():
    return joblib.load("model.pkl")

# ═══════════════════════════════════════════════════════════════
#  AMBIENT BACKGROUND
# ═══════════════════════════════════════════════════════════════
st.markdown("""
<div class="mesh-bg">
  <div class="mesh-orb orb1"></div>
  <div class="mesh-orb orb2"></div>
  <div class="mesh-orb orb3"></div>
</div>
""", unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════════
#  TOP NAVIGATION  —  fully functional, no sidebar
# ═══════════════════════════════════════════════════════════════
PAGES = ["🏠  Home", "📊  Analytics", "🔍  Explorer", "🤖  AI Predictor", "📈  Tableau"]

if "page_idx" not in st.session_state:
    st.session_state.page_idx = 0

# ── Nav shell: logo | segmented_control | badge ───────────────
nav_left, nav_mid, nav_right = st.columns([2, 5, 2])

with nav_left:
    st.markdown("""
    <div style="display:flex;align-items:center;gap:10px;height:64px;padding-top:4px">
      <div style="width:32px;height:32px;background:linear-gradient(135deg,#7c3aed,#06b6d4);
                  border-radius:8px;display:flex;align-items:center;justify-content:center;font-size:16px;flex-shrink:0">🎬</div>
      <div style="font-family:'Space Grotesk',sans-serif;font-weight:700;font-size:1.05rem;
                  background:linear-gradient(90deg,#a78bfa,#38bdf8);
                  -webkit-background-clip:text;-webkit-text-fill-color:transparent">
        Netflix Intelligence
      </div>
    </div>""", unsafe_allow_html=True)

with nav_mid:
    # st.segmented_control returns the selected label string
    selected = st.segmented_control(
        label="nav",
        options=PAGES,
        default=PAGES[st.session_state.page_idx],
        key="nav_ctrl",
        label_visibility="collapsed",
    )
    if selected and PAGES.index(selected) != st.session_state.page_idx:
        st.session_state.page_idx = PAGES.index(selected)
        st.rerun()

with nav_right:
    st.markdown("""
    <div style="display:flex;align-items:center;justify-content:flex-end;height:64px">
      <span style="font-size:0.7rem;background:rgba(124,58,237,0.2);color:#a78bfa;
                   padding:3px 12px;border-radius:20px;border:1px solid rgba(124,58,237,0.3)">
        5,849 titles
      </span>
    </div>""", unsafe_allow_html=True)

# Resolve current page name (strip emoji prefix)
page = PAGES[st.session_state.page_idx].split("  ")[-1]   # "Home" / "Analytics" etc.

st.markdown("<div style='margin-bottom:2rem'></div>", unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════════
#  DATA
# ═══════════════════════════════════════════════════════════════
df = load_data()

# ─────────────────────────────────────────────────────────────────
#  PAGE 1 · HOME
# ─────────────────────────────────────────────────────────────────
if page == "Home":

    # ── Hero ──────────────────────────────────────────────────────
    movies     = int((df["type"] == "MOVIE").sum())
    shows      = int((df["type"] == "SHOW").sum())
    avg_imdb   = round(df["imdb_score"].mean(), 2)
    n_countries = df["primary_country"].nunique()
    n_genres   = df["primary_genre"].nunique()
    top_genre  = df["primary_genre"].value_counts().idxmax().title()
    best_decade = df.groupby("decade")["imdb_score"].mean().idxmax()
    pct_us     = round(100 * (df["primary_country"] == "US").mean(), 1)

    st.markdown(f"""
    <div class="hero-wrap">
      <div class="hero-eyebrow">
        <div class="hero-dot"></div>
        AI-Powered Content Analytics Platform
      </div>
      <div class="hero-title">
        Decode What Makes<br><span>Netflix Content Succeed</span>
      </div>
      <div class="hero-sub">
        Analyze 5,849 global titles using IMDb, TMDB &amp; machine learning.
        Discover genre trends, country performance and success drivers.
      </div>
    </div>
    """, unsafe_allow_html=True)

    # ── KPI Grid ──────────────────────────────────────────────────
    st.markdown(f"""
    <div class="kpi-grid">
      <div class="kpi-card">
        <div class="kpi-card-glow" style="background:#7c3aed"></div>
        <div class="kpi-icon" style="background:rgba(124,58,237,0.15)">🎬</div>
        <div class="kpi-value">{movies:,}</div>
        <div class="kpi-label">Movies</div>
        <div class="kpi-delta up">↑ {round(movies/len(df)*100,1)}% of library</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-card-glow" style="background:#2563eb"></div>
        <div class="kpi-icon" style="background:rgba(37,99,235,0.15)">📺</div>
        <div class="kpi-value">{shows:,}</div>
        <div class="kpi-label">TV Shows</div>
        <div class="kpi-delta up">↑ {round(shows/len(df)*100,1)}% of library</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-card-glow" style="background:#06b6d4"></div>
        <div class="kpi-icon" style="background:rgba(6,182,212,0.15)">⭐</div>
        <div class="kpi-value">{avg_imdb}</div>
        <div class="kpi-label">Avg IMDb Score</div>
        <div class="kpi-delta neutral">out of 10</div>
      </div>
      <div class="kpi-card">
        <div class="kpi-card-glow" style="background:#10b981"></div>
        <div class="kpi-icon" style="background:rgba(16,185,129,0.15)">🌍</div>
        <div class="kpi-value">{n_countries}</div>
        <div class="kpi-label">Countries</div>
        <div class="kpi-delta up">↑ {n_genres} unique genres</div>
      </div>
    </div>
    """, unsafe_allow_html=True)

    # ── Charts row ────────────────────────────────────────────────
    col_a, col_b = st.columns([3, 2])

    with col_a:
        st.markdown("""<div class="chart-card">
          <div class="chart-header">
            <div>
              <div class="chart-title">Content Growth Over Time</div>
              <div class="chart-sub">Annual titles released by content type (2000–2022)</div>
            </div>
            <div class="chart-badge">Area Chart</div>
          </div>""", unsafe_allow_html=True)
        yr = df.groupby(["release_year","type"]).size().reset_index(name="count")
        yr = yr[yr["release_year"] >= 2000]
        fig = px.area(yr, x="release_year", y="count", color="type",
                      color_discrete_map={"MOVIE":"#7c3aed","SHOW":"#06b6d4"})
        fig = style_fig(fig, 300)
        fig.update_traces(line_width=2.5)
        fig.update_layout(legend_title="", xaxis_title="", yaxis_title="Titles Released")
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar":False})
        st.markdown("</div>", unsafe_allow_html=True)

    with col_b:
        st.markdown("""<div class="chart-card">
          <div class="chart-header">
            <div>
              <div class="chart-title">Success Distribution</div>
              <div class="chart-sub">Composite score across all titles</div>
            </div>
            <div class="chart-badge">Histogram</div>
          </div>""", unsafe_allow_html=True)
        fig2 = px.histogram(df, x="success_score", nbins=36,
                            color_discrete_sequence=["#7c3aed"])
        fig2 = style_fig(fig2, 300)
        fig2.update_traces(marker_line_width=0, opacity=0.85)
        fig2.update_layout(xaxis_title="Success Score (0–100)", yaxis_title="Count",
                           bargap=0.05)
        st.plotly_chart(fig2, use_container_width=True, config={"displayModeBar":False})
        st.markdown("</div>", unsafe_allow_html=True)

    # ── Insights row ──────────────────────────────────────────────
    top5_genres = df.groupby("primary_genre")["success_score"].mean().nlargest(5)
    top_rated_g = df.groupby("primary_genre")["imdb_score"].mean().idxmax().title()

    insights = [
        ("🎯", "#7c3aed", f"Top genre by success score: <b>{top5_genres.index[0].title()}</b> ({top5_genres.iloc[0]:.1f}/100)"),
        ("📅", "#2563eb", f"Best decade for quality: <b>{best_decade}</b>"),
        ("🇺🇸", "#06b6d4", f"US dominates production at <b>{pct_us}%</b> of all titles"),
        ("⭐", "#10b981", f"Highest IMDb-rated genre: <b>{top_rated_g}</b>"),
        ("🌏", "#f59e0b", f"Content spans <b>{n_countries}</b> unique countries"),
        ("📊", "#ec4899", f"Library covers <b>{df['release_year'].max() - df['release_year'].min()}</b> years of cinema"),
    ]

    html = '<div class="insight-grid">'
    for icon, color, text in insights:
        html += f"""
        <div class="insight-card">
          <div class="insight-icon" style="background:{color}22;color:{color}">{icon}</div>
          <div class="insight-text">{text}</div>
        </div>"""
    html += "</div>"
    st.markdown(html, unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────
#  PAGE 2 · ANALYTICS DASHBOARD
# ─────────────────────────────────────────────────────────────────
elif page == "Analytics":

    st.markdown("""
    <div class="section-header">
      <div class="section-tag">Deep Dive</div>
      <div class="section-h2">Analytics Dashboard</div>
      <div class="section-desc">Explore genre performance, country trends and content correlations</div>
    </div>""", unsafe_allow_html=True)

    # Filters
    with st.expander("⚙️  Filters & Controls", expanded=False):
        fc1, fc2, fc3 = st.columns(3)
        type_filter  = fc1.multiselect("Content Type", df["type"].unique(), default=list(df["type"].unique()))
        genre_filter = fc2.multiselect("Genre", sorted(df["primary_genre"].unique()),
                                       default=sorted(df["primary_genre"].unique())[:8])
        year_range   = fc3.slider("Release Year", int(df["release_year"].min()),
                                  int(df["release_year"].max()), (2000, 2022))

    fdf = df[df["type"].isin(type_filter) &
             df["primary_genre"].isin(genre_filter) &
             df["release_year"].between(*year_range)]

    # KPI strip
    m1, m2, m3, m4, m5 = st.columns(5)
    kpi_items = [
        (m1, f"{len(fdf):,}", "Filtered Titles", "#7c3aed"),
        (m2, f"{fdf['imdb_score'].mean():.2f}", "Avg IMDb", "#2563eb"),
        (m3, f"{fdf['success_score'].mean():.1f}", "Avg Success", "#06b6d4"),
        (m4, f"{int(fdf['runtime'].mean())} min", "Avg Runtime", "#10b981"),
        (m5, f"{fdf['primary_country'].nunique()}", "Countries", "#f59e0b"),
    ]
    for col, val, lbl, clr in kpi_items:
        col.markdown(f"""<div class="kpi-card" style="margin-bottom:20px;padding:18px">
            <div class="kpi-value" style="font-size:1.6rem;color:{clr}">{val}</div>
            <div class="kpi-label">{lbl}</div>
        </div>""", unsafe_allow_html=True)

    # Row 1
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("""<div class="chart-card"><div class="chart-header"><div>
          <div class="chart-title">Genre Performance</div>
          <div class="chart-sub">Average success score by genre</div></div>
          <div class="chart-badge">Horizontal Bar</div></div>""", unsafe_allow_html=True)

        gdf = (fdf.groupby("primary_genre")
                  .agg(avg_success=("success_score","mean"), count=("title","count"))
                  .reset_index().sort_values("avg_success").tail(12))
        fig = px.bar(gdf, x="avg_success", y="primary_genre", orientation="h",
                     color="avg_success",
                     color_continuous_scale=[[0,"#1e1b4b"],[0.5,"#7c3aed"],[1,"#06b6d4"]],
                     hover_data=["count"])
        fig = style_fig(fig)
        fig.update_layout(yaxis_title="", xaxis_title="Avg Success Score", coloraxis_showscale=False)
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar":False})
        st.markdown("</div>", unsafe_allow_html=True)

    with col2:
        st.markdown("""<div class="chart-card"><div class="chart-header"><div>
          <div class="chart-title">Country Volume</div>
          <div class="chart-sub">Top 15 producing countries, colored by Avg IMDb</div></div>
          <div class="chart-badge">Bar Chart</div></div>""", unsafe_allow_html=True)

        cdf = (fdf.groupby("primary_country")
                  .agg(count=("title","count"), avg_imdb=("imdb_score","mean"))
                  .reset_index().sort_values("count", ascending=False).head(15))
        fig2 = px.bar(cdf, x="primary_country", y="count",
                      color="avg_imdb",
                      color_continuous_scale=[[0,"#1e1b4b"],[0.5,"#2563eb"],[1,"#06b6d4"]],
                      hover_data=["avg_imdb"])
        fig2 = style_fig(fig2)
        fig2.update_layout(xaxis_title="", yaxis_title="Number of Titles",
                           coloraxis_colorbar_title="IMDb")
        st.plotly_chart(fig2, use_container_width=True, config={"displayModeBar":False})
        st.markdown("</div>", unsafe_allow_html=True)

    # Row 2
    col3, col4 = st.columns(2)
    with col3:
        st.markdown("""<div class="chart-card"><div class="chart-header"><div>
          <div class="chart-title">IMDb Score Distribution</div>
          <div class="chart-sub">Box plot — Movies vs TV Shows</div></div>
          <div class="chart-badge">Box Plot</div></div>""", unsafe_allow_html=True)

        fig3 = px.box(fdf, x="type", y="imdb_score", color="type",
                      color_discrete_map={"MOVIE":"#7c3aed","SHOW":"#06b6d4"},
                      points="outliers")
        fig3 = style_fig(fig3)
        fig3.update_layout(xaxis_title="", yaxis_title="IMDb Score", showlegend=False)
        fig3.update_traces(marker_size=3, line_color="rgba(255,255,255,0.3)")
        st.plotly_chart(fig3, use_container_width=True, config={"displayModeBar":False})
        st.markdown("</div>", unsafe_allow_html=True)

    with col4:
        st.markdown("""<div class="chart-card"><div class="chart-header"><div>
          <div class="chart-title">Genre × Decade Heatmap</div>
          <div class="chart-sub">Average IMDb score across decades</div></div>
          <div class="chart-badge">Heatmap</div></div>""", unsafe_allow_html=True)

        top_g = fdf["primary_genre"].value_counts().head(8).index.tolist()
        heat  = (fdf[fdf["primary_genre"].isin(top_g)]
                   .groupby(["decade","primary_genre"])["imdb_score"].mean().reset_index())
        pivot = heat.pivot(index="primary_genre", columns="decade", values="imdb_score")
        fig4  = px.imshow(pivot, color_continuous_scale=[[0,"#0f0c29"],[0.5,"#7c3aed"],[1,"#06b6d4"]],
                          aspect="auto", text_auto=".1f")
        fig4 = style_fig(fig4)
        fig4.update_layout(xaxis_title="", yaxis_title="")
        st.plotly_chart(fig4, use_container_width=True, config={"displayModeBar":False})
        st.markdown("</div>", unsafe_allow_html=True)

    # Row 3 — Full-width scatter
    st.markdown("""<div class="chart-card"><div class="chart-header"><div>
      <div class="chart-title">Runtime vs Success Score</div>
      <div class="chart-sub">Bubble size = IMDb vote volume · Color = genre</div></div>
      <div class="chart-badge">Bubble Scatter</div></div>""", unsafe_allow_html=True)

    sdf = fdf[fdf["runtime"].between(10, 220)].copy()
    sdf["votes_size"] = np.log1p(sdf["imdb_votes"]) * 0.7
    fig5 = px.scatter(sdf.sample(min(1500, len(sdf)), random_state=42),
                      x="runtime", y="success_score",
                      color="primary_genre", size="votes_size",
                      hover_data=["title","imdb_score"],
                      color_discrete_sequence=PALETTE, opacity=0.75)
    fig5 = style_fig(fig5, 380)
    fig5.update_layout(xaxis_title="Runtime (min)", yaxis_title="Success Score", legend_title="Genre")
    st.plotly_chart(fig5, use_container_width=True, config={"displayModeBar":False})
    st.markdown("</div>", unsafe_allow_html=True)

    # Row 4 — Correlation
    st.markdown("""<div class="chart-card"><div class="chart-header"><div>
      <div class="chart-title">Correlation Matrix</div>
      <div class="chart-sub">Pearson correlation between all numeric features</div></div>
      <div class="chart-badge">Heatmap</div></div>""", unsafe_allow_html=True)

    num_cols = ["imdb_score","tmdb_score","tmdb_popularity","imdb_votes","runtime","release_year","success_score"]
    corr = fdf[num_cols].corr().round(2)
    fig6 = px.imshow(corr, color_continuous_scale="RdBu_r", zmin=-1, zmax=1,
                     text_auto=True, aspect="auto")
    fig6 = style_fig(fig6, 360)
    st.plotly_chart(fig6, use_container_width=True, config={"displayModeBar":False})
    st.markdown("</div>", unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────
#  PAGE 3 · CONTENT EXPLORER
# ─────────────────────────────────────────────────────────────────
elif page == "Explorer":

    st.markdown("""
    <div class="section-header">
      <div class="section-tag">Browse Catalog</div>
      <div class="section-h2">Content Explorer</div>
      <div class="section-desc">Search, filter and rank every title in the Netflix catalogue</div>
    </div>""", unsafe_allow_html=True)

    # Search + controls
    sc1, sc2, sc3, sc4 = st.columns([3, 1, 1, 1])
    search  = sc1.text_input("", placeholder="🔎  Search title, e.g. Taxi Driver...", label_visibility="collapsed")
    c_type  = sc2.selectbox("Type",    ["All"] + sorted(df["type"].unique().tolist()), label_visibility="collapsed")
    c_genre = sc3.selectbox("Genre",   ["All"] + sorted(df["primary_genre"].unique().tolist()), label_visibility="collapsed")
    c_sort  = sc4.selectbox("Sort by", ["success_score","imdb_score","tmdb_score","release_year","runtime"], label_visibility="collapsed")

    edf = df.copy()
    if search:  edf = edf[edf["title"].str.contains(search, case=False, na=False)]
    if c_type  != "All": edf = edf[edf["type"] == c_type]
    if c_genre != "All": edf = edf[edf["primary_genre"] == c_genre]
    edf = edf.sort_values(c_sort, ascending=False)

    st.markdown(f'<div style="font-size:0.8rem;color:#475569;margin-bottom:20px">Showing <b style="color:#a78bfa">{len(edf):,}</b> titles</div>', unsafe_allow_html=True)

    if len(edf) == 0:
        st.markdown("""<div style="text-align:center;padding:64px;color:#334155">
            <div style="font-size:3rem;margin-bottom:16px">🔍</div>
            <div style="font-size:1.1rem;font-weight:600;color:#475569">No titles match your filters</div>
            <div style="font-size:0.85rem;margin-top:8px">Try adjusting your search or clearing filters</div>
        </div>""", unsafe_allow_html=True)
    else:
        # Poster-style card grid (top 20)
        top20 = edf.head(20)
        cards_html = '<div class="catalog-grid">'
        for _, row in top20.iterrows():
            type_cls  = "movie" if row["type"] == "MOVIE" else "show"
            type_lbl  = "MOVIE" if row["type"] == "MOVIE" else "TV SHOW"
            bar_width = int(row["success_score"])
            cards_html += f"""
            <div class="catalog-card">
              <div class="catalog-card-type {type_cls}">{type_lbl}</div>
              <div class="catalog-card-title">{row['title']}</div>
              <div class="catalog-card-meta">{int(row['release_year'])} · {row['primary_genre'].title()} · {row['primary_country']}</div>
              <div class="catalog-card-scores">
                <div class="score-pill">
                  <div class="val score-success">{row['success_score']:.1f}</div>
                  <div class="lbl">Score</div>
                </div>
                <div class="score-pill">
                  <div class="val">⭐ {row['imdb_score']:.1f}</div>
                  <div class="lbl">IMDb</div>
                </div>
                <div class="score-pill">
                  <div class="val">{int(row['runtime'])}m</div>
                  <div class="lbl">Runtime</div>
                </div>
              </div>
              <div class="catalog-card-bar" style="width:{bar_width}%"></div>
            </div>"""
        cards_html += "</div>"
        st.markdown(cards_html, unsafe_allow_html=True)

        # Quick stats strip
        s1, s2, s3, s4 = st.columns(4)
        for col, val, lbl, clr in [
            (s1, f"{edf['imdb_score'].mean():.2f}", "Avg IMDb", "#7c3aed"),
            (s2, f"{edf['success_score'].mean():.1f}", "Avg Success Score", "#2563eb"),
            (s3, f"{int(edf['runtime'].mean())} min", "Avg Runtime", "#06b6d4"),
            (s4, f"{int(edf['release_year'].min())}–{int(edf['release_year'].max())}", "Year Range", "#10b981"),
        ]:
            col.markdown(f"""<div class="kpi-card" style="padding:16px;margin-bottom:20px">
                <div class="kpi-value" style="font-size:1.4rem;color:{clr}">{val}</div>
                <div class="kpi-label">{lbl}</div>
            </div>""", unsafe_allow_html=True)

        # Full table
        st.markdown("""<div class="chart-card"><div class="chart-header"><div>
          <div class="chart-title">Full Results</div>
          <div class="chart-sub">Showing up to 200 rows — sorted by selected column</div></div></div>""", unsafe_allow_html=True)

        show_cols = ["title","type","primary_genre","release_year","primary_country",
                     "runtime","imdb_score","tmdb_score","success_score","age_certification"]
        st.dataframe(edf[show_cols].head(200).reset_index(drop=True),
                     use_container_width=True, height=380)
        st.markdown("</div>", unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────
#  PAGE 4 · AI SUCCESS PREDICTOR
# ─────────────────────────────────────────────────────────────────
elif page == "AI Predictor":

    st.markdown("""
    <div class="section-header">
      <div class="section-tag">Machine Learning</div>
      <div class="section-h2">AI Success Predictor</div>
      <div class="section-desc">Random Forest model trained on 5,849 Netflix titles · Composite success score (0–100)</div>
    </div>""", unsafe_allow_html=True)

    try:
        bundle   = load_model()
        model    = bundle["model"]
        le_genre = bundle["le_genre"]
        le_ctry  = bundle["le_country"]
        le_type  = bundle["le_type"]
        genres   = bundle["genres"]
        countries= bundle["countries"]
        types    = bundle["types"]

        left_col, right_col = st.columns([1, 1], gap="large")

        # ── Input Panel ───────────────────────────────────────────
        with left_col:
            st.markdown("""<div class="input-panel">
              <div class="input-panel-title">
                <span style="background:rgba(124,58,237,0.2);padding:6px 10px;border-radius:8px">⚙️</span>
                Configure Content Parameters
              </div>""", unsafe_allow_html=True)

            sel_type    = st.selectbox("Content Type",          types)
            sel_genre   = st.selectbox("Primary Genre",         genres)
            sel_country = st.selectbox("Production Country",    countries)
            sel_runtime = st.slider("Runtime (minutes)",        10, 240, 100)
            sel_year    = st.slider("Release Year",             1990, 2024, 2020)

            predict_btn = st.button("⚡  Run Prediction")
            st.markdown("</div>", unsafe_allow_html=True)

            # Feature importance (always visible)
            st.markdown("""<div class="chart-card" style="margin-top:20px"><div class="chart-header"><div>
              <div class="chart-title">Feature Importance</div>
              <div class="chart-sub">Which inputs drive the prediction most</div></div>
              <div class="chart-badge">RF Model</div></div>""", unsafe_allow_html=True)

            feat_names = ["Genre","Runtime","Release Year","Country","Type"]
            fidf = pd.DataFrame({"Feature": feat_names,
                                 "Importance": model.feature_importances_}).sort_values("Importance")
            fig_fi = px.bar(fidf, x="Importance", y="Feature", orientation="h",
                            color="Importance",
                            color_continuous_scale=[[0,"#1e1b4b"],[0.5,"#7c3aed"],[1,"#06b6d4"]])
            fig_fi = style_fig(fig_fi, 260)
            fig_fi.update_layout(coloraxis_showscale=False, yaxis_title="", xaxis_title="")
            st.plotly_chart(fig_fi, use_container_width=True, config={"displayModeBar":False})
            st.markdown("</div>", unsafe_allow_html=True)

        # ── Result Panel ──────────────────────────────────────────
        with right_col:
            if predict_btn:
                g_enc = le_genre.transform([sel_genre])[0]
                c_enc = le_ctry.transform([sel_country])[0]
                t_enc = le_type.transform([sel_type])[0]
                X_in  = pd.DataFrame([[g_enc, sel_runtime, sel_year, c_enc, t_enc]],
                                     columns=["genre_enc","runtime","release_year","country_enc","type_enc"])
                score = round(float(model.predict(X_in)[0]), 1)
                score = max(0.0, min(100.0, score))

                if score >= 70:
                    grade, clr, bg = "High Performer", "#34d399", "rgba(52,211,153,0.1)"
                    recs = [
                        ("📢 Release Strategy", "Wide theatrical or global streaming launch"),
                        ("💰 Budget Tier", "Premium production budget justified"),
                        ("🎯 Target Audience", "Broad — mainstream demographics"),
                        ("📣 Marketing Push", "Full campaign recommended"),
                    ]
                elif score >= 50:
                    grade, clr, bg = "Above Average", "#60a5fa", "rgba(96,165,250,0.1)"
                    recs = [
                        ("📢 Release Strategy", "Regional streaming + selective theatrical"),
                        ("💰 Budget Tier", "Mid-range production budget"),
                        ("🎯 Target Audience", "Genre enthusiasts + general audience"),
                        ("📣 Marketing Push", "Targeted digital campaign"),
                    ]
                elif score >= 35:
                    grade, clr, bg = "Average", "#fbbf24", "rgba(251,191,36,0.1)"
                    recs = [
                        ("📢 Release Strategy", "Streaming-first, limited theatrical"),
                        ("💰 Budget Tier", "Lean production budget recommended"),
                        ("🎯 Target Audience", "Niche genre fans"),
                        ("📣 Marketing Push", "Social media organic focus"),
                    ]
                else:
                    grade, clr, bg = "Below Average", "#f87171", "rgba(248,113,113,0.1)"
                    recs = [
                        ("📢 Release Strategy", "Digital-only, limited distribution"),
                        ("💰 Budget Tier", "Minimal budget — passion project"),
                        ("🎯 Target Audience", "Very niche audience only"),
                        ("📣 Marketing Push", "Community / grassroots only"),
                    ]

                # Score display
                st.markdown(f"""
                <div class="result-panel" style="border-color:rgba(124,58,237,0.2)">
                  <div class="score-ring-wrap">
                    <div style="font-size:0.75rem;color:#475569;text-transform:uppercase;letter-spacing:0.1em;font-weight:600">Predicted Success Score</div>
                    <div class="score-big" style="background:linear-gradient(135deg,{clr},{clr}88);-webkit-background-clip:text;-webkit-text-fill-color:transparent">{score}</div>
                    <div style="font-size:0.75rem;color:#475569">out of 100</div>
                    <div class="score-grade" style="color:{clr};background:{bg};border-color:{clr}44">{grade}</div>
                  </div>
                  <div class="recommendation-grid">
                """, unsafe_allow_html=True)

                for rec_title, rec_text in recs:
                    st.markdown(f"""<div class="rec-card">
                        <strong>{rec_title}</strong>{rec_text}
                    </div>""", unsafe_allow_html=True)

                st.markdown("</div></div>", unsafe_allow_html=True)

                # Gauge
                fig_g = go.Figure(go.Indicator(
                    mode="gauge+number",
                    value=score,
                    number={"font": {"color": clr, "size": 40, "family": "Space Grotesk"}, "suffix": ""},
                    gauge={
                        "axis": {"range": [0,100], "tickcolor":"#334155", "tickwidth":1,
                                 "tickfont":{"color":"#475569","size":10}},
                        "bar": {"color": clr, "thickness": 0.22},
                        "bgcolor": "rgba(0,0,0,0)",
                        "bordercolor": "rgba(0,0,0,0)",
                        "steps": [
                            {"range":[0,35],  "color":"rgba(248,113,113,0.1)"},
                            {"range":[35,50], "color":"rgba(251,191,36,0.1)"},
                            {"range":[50,70], "color":"rgba(96,165,250,0.1)"},
                            {"range":[70,100],"color":"rgba(52,211,153,0.1)"},
                        ],
                        "threshold": {"line":{"color":clr,"width":3},"thickness":0.75,"value":score},
                    },
                ))
                fig_g.update_layout(**PLOTLY_LAYOUT, height=250)
                st.plotly_chart(fig_g, use_container_width=True, config={"displayModeBar":False})

            else:
                st.markdown("""
                <div class="result-panel">
                  <div style="text-align:center">
                    <div style="font-size:4rem;margin-bottom:20px;opacity:0.3">◉</div>
                    <div style="font-size:1rem;font-weight:600;color:#334155;margin-bottom:8px">Awaiting Prediction</div>
                    <div style="font-size:0.85rem;color:#1e293b;max-width:240px;line-height:1.6">
                      Configure your content parameters on the left and click <b style="color:#7c3aed">Run Prediction</b>
                    </div>
                  </div>
                </div>""", unsafe_allow_html=True)

        # Model spec bar
        st.markdown("""
        <div class="model-spec-row">
          <div class="model-spec"><div class="model-spec-val">Random Forest</div><div class="model-spec-key">Algorithm</div></div>
          <div class="model-spec"><div class="model-spec-val">100</div><div class="model-spec-key">Estimators</div></div>
          <div class="model-spec"><div class="model-spec-val">~4,600</div><div class="model-spec-key">Training Rows</div></div>
          <div class="model-spec"><div class="model-spec-val">5</div><div class="model-spec-key">Features</div></div>
          <div class="model-spec"><div class="model-spec-val">0–100</div><div class="model-spec-key">Score Range</div></div>
        </div>""", unsafe_allow_html=True)

    except FileNotFoundError:
        st.markdown("""<div class="chart-card" style="border-color:rgba(248,113,113,0.3);text-align:center;padding:48px">
            <div style="font-size:2rem;margin-bottom:12px">⚠️</div>
            <div style="font-size:1rem;font-weight:600;color:#f87171">model.pkl not found</div>
            <div style="font-size:0.85rem;color:#475569;margin-top:8px">Run <code>python data_processor.py</code> locally, then push <code>model.pkl</code> to GitHub.</div>
        </div>""", unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────
#  PAGE 5 · TABLEAU DASHBOARD
# ─────────────────────────────────────────────────────────────────
elif page == "Tableau":

    st.markdown("""
    <div class="section-header">
      <div class="section-tag">Business Intelligence</div>
      <div class="section-h2">Tableau Dashboards</div>
      <div class="section-desc">Five fully interactive dashboards — Executive, Genre, Country, Success Drivers &amp; Explorer</div>
    </div>""", unsafe_allow_html=True)

    # ── REPLACE THIS WITH YOUR TABLEAU PUBLIC EMBED URL ──────────
    TABLEAU_BASE = "https://public.tableau.com/views/NetflixContentGrowth"
    # ─────────────────────────────────────────────────────────────

    VIEWS = [
        ("Executive Dashboard", "ExecutiveDashboard", "📊", "Executive KPIs"),
        ("Top Genres", "TopGenres", "🎭", "Genre Analysis"),
        ("Country Map", "CountryMap", "🌍", "Country Performance"),
        ("Growth Over Time", "NetflixContentGrowthOverTime", "📈", "Content Growth"),
        ("Success Drivers", "SuccessDrivers", "🚀", "Success Analysis"),
    ]

    # Tab selector
    if "tab_idx" not in st.session_state:
        st.session_state.tab_idx = 0

    # tab_html = '<div class="tableau-tabs">'
    # for i, (name, _, icon, _) in enumerate(VIEWS):
    #     active = "active" if i == st.session_state.tab_idx else ""
    #     tab_html += f'<div class="tableau-tab {active}">{icon} {name}</div>'
    # tab_html += "</div>"
    # st.markdown(tab_html, unsafe_allow_html=True)

    # Actual tab radio (hidden via CSS override, using columns as workaround)
    tcols = st.columns(len(VIEWS))
    for i, (col, (name, _, icon, _)) in enumerate(zip(tcols, VIEWS)):
        if col.button(f"{icon} {name}", key=f"tab_{i}"):
            st.session_state.tab_idx = i

    sel_view = VIEWS[st.session_state.tab_idx]
    view_url = f"{TABLEAU_BASE}/{sel_view[1]}"

    # Description strip
    st.markdown(f"""
    <div style="margin:16px 0;padding:14px 20px;background:rgba(124,58,237,0.06);
                border-left:3px solid #7c3aed;border-radius:0 12px 12px 0">
      <span style="font-size:0.78rem;font-weight:600;color:#7c3aed;text-transform:uppercase;letter-spacing:0.08em">{sel_view[0]}</span>
      <div style="font-size:0.88rem;color:#64748b;margin-top:4px">{sel_view[3]}</div>
    </div>
    """, unsafe_allow_html=True)

    # Embedded Tableau
    embed_code = f"""
    <div class="tableau-frame">
      <script type='module'
        src='https://public.tableau.com/javascripts/api/tableau.embedding.3.latest.min.js'>
      </script>
      <tableau-viz id='tviz-{st.session_state.tab_idx}'
        src='{view_url}'
        width='100%'
        height='800'
        hide-tabs='false'
        toolbar='bottom'
        device='desktop'>
      </tableau-viz>
    </div>
    """
    st.components.v1.html(embed_code, height=820, scrolling=False)

    # Setup guide (collapsible, clean)
#     with st.expander("📖  Tableau Publishing Guide", expanded=False):
#         st.markdown("""
#         <div class="setup-box">
#           <h3>⚡ One-time Setup</h3>
#           <div class="setup-step">
#             <div class="step-num">1</div>
#             <div class="step-text">Open <b>Tableau Desktop</b> → Connect to <code>netflix_clean.csv</code></div>
#           </div>
#           <div class="setup-step">
#             <div class="step-num">2</div>
#             <div class="step-text">Build 10 worksheets (Genre Bars, Country Map, Scatter, Heatmap, Box Plot, etc.)</div>
#           </div>
#           <div class="setup-step">
#             <div class="step-num">3</div>
#             <div class="step-text">Assemble into 5 dashboards: <b>ExecutiveOverview, GenreIntelligence, CountryAnalytics, SuccessDrivers, ContentExplorer</b></div>
#           </div>
#           <div class="setup-step">
#             <div class="step-num">4</div>
#             <div class="step-text">Add Dashboard Actions (Filter + Highlight) for full interactivity</div>
#           </div>
#           <div class="setup-step">
#             <div class="step-num">5</div>
#             <div class="step-text">File → Tableau Public → Save to Cloud → Copy your workbook URL</div>
#           </div>
#           <div class="setup-step">
#             <div class="step-num">6</div>
#             <div class="step-text">In <code>app.py</code>, replace <code>TABLEAU_BASE</code> with your URL (without the view name at the end) → redeploy</div>
#           </div>
#         </div>
#         """, unsafe_allow_html=True)

#         st.markdown("""
# | # | Worksheet | Chart Type | Key Fields |
# |---|-----------|-----------|------------|
# | 1 | Volume Over Time | Area Chart | release_year, COUNT, type (color) |
# | 2 | Genre Bars | Horizontal Bar | primary_genre, AVG(success_score) |
# | 3 | Country Map | Filled Map | primary_country, COUNT (color) |
# | 4 | IMDb vs Success | Scatter | imdb_score, success_score, genre (color) |
# | 5 | Type Donut | Pie/Donut | type, COUNT |
# | 6 | Decade Heatmap | Heatmap | decade, primary_genre, AVG(imdb_score) |
# | 7 | Top 20 Titles | Bar | title, success_score |
# | 8 | Runtime Box | Box Plot | type, runtime |
# | 9 | TMDB vs IMDb | Scatter | tmdb_score, imdb_score |
# | 10 | Age Cert Donut | Donut | age_certification, COUNT |
# """)