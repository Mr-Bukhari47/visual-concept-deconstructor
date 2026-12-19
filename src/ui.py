"""Stitch-generated DESIGN.md implementation for Visual Concept Deconstructor.

All tokens (colors, typography, radii, elevation, logo SVG, and responsive rules)
come directly from Google Stitch project 9529468018878812779 (DESIGN.md).
"""

from __future__ import annotations

import html
import streamlit as st

BRAND_LOGO_SVG = """<svg width="36" height="36" viewBox="0 0 36 36" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true" style="flex-shrink:0;display:block;">
  <rect width="36" height="36" rx="10" fill="#18181B"/>
  <path d="M22 4H30C31.1046 4 32 4.89543 32 6V14C26.4772 14 22 9.52285 22 4Z" fill="#E85D3F" fill-opacity="0.24"/>
  <path d="M18 9L27 25H9L18 9Z" stroke="#FFFFFF" stroke-width="1.8" stroke-linejoin="round"/>
  <path d="M12.5 19L23.5 15.5" stroke="#E85D3F" stroke-width="2" stroke-linecap="round"/>
  <circle cx="18" cy="9" r="2.2" fill="#F59E0B"/>
  <circle cx="9.5" cy="25" r="2.2" fill="#FFFFFF"/>
  <circle cx="26.5" cy="25" r="2.2" fill="#E85D3F"/>
</svg>"""


def inject_custom_css() -> None:
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=Source+Code+Pro:wght@500;600&display=swap');

        :root {
            --bg-cream: #FCF9F4;
            --surface-white: #FFFFFF;
            --surface-low: #F6F3EE;
            --surface-track: #F0EDE9;
            --surface-high: #EBE8E3;
            --outline-variant: #DFDCD6;
            --ink-primary: #18181B;
            --ink-body: #1C1C19;
            --ink-muted: #47464B;
            --coral: #E85D3F;
            --coral-soft: #FFEDE9;
            --coral-on-soft: #680F00;
            --amber: #F59E0B;
            --amber-soft: #FEF3C7;
            --amber-on-soft: #78350F;
            --bento-lavender: #F3EFFE;
            --bento-lavender-ink: #2E1F5E;
            --bento-rose: #FDF0F4;
            --bento-rose-ink: #5E1930;
            --bento-mint: #ECF7F1;
            --bento-mint-ink: #13472C;
            --bento-coral: #FFF1EC;
            --bento-coral-ink: #631B08;
            --success: #15803D;
            --success-bg: #DCFCE7;
            --success-ink: #14532D;
            --shadow-card: 0 8px 24px -8px rgba(28, 28, 25, 0.06);
            --shadow-dock: 0 12px 32px -4px rgba(24, 24, 27, 0.28);
            --radius-xl: 24px;
            --radius-lg: 20px;
            --radius-md: 16px;
            --radius-sm: 12px;
            --radius-pill: 9999px;
        }

        html, body, [class*="css"], .stApp {
            font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif !important;
            color: var(--ink-body);
        }

        code, pre, .stCode, [data-testid="stCode"] {
            font-family: 'Source Code Pro', monospace !important;
        }

        /* Warm editorial cream background with soft atmospheric washes */
        .stApp {
            background:
                radial-gradient(ellipse 68% 42% at 6% 0%, rgba(243, 239, 254, 0.85), transparent 60%),
                radial-gradient(ellipse 56% 38% at 96% 4%, rgba(255, 237, 233, 0.78), transparent 58%),
                radial-gradient(ellipse 46% 32% at 50% 98%, rgba(236, 247, 241, 0.65), transparent 60%),
                var(--bg-cream);
        }

        /* Hide default Streamlit chrome spacing / footer clutter */
        #MainMenu { visibility: hidden; }
        footer { visibility: hidden; }
        header[data-testid="stHeader"] {
            background: transparent !important;
            height: 2.2rem !important;
        }

        .block-container {
            max-width: 1160px !important;
            padding-top: 0.75rem !important;
            padding-bottom: 4.5rem !important;
            padding-left: 1.5rem !important;
            padding-right: 1.5rem !important;
        }

        /* Sidebar styling */
        section[data-testid="stSidebar"] {
            background: var(--surface-low) !important;
            border-right: 1px solid var(--outline-variant) !important;
        }
        section[data-testid="stSidebar"] * {
            font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif !important;
        }

        /* Top Navigation Bar (Desktop & Mobile) */
        .vcd-topbar {
            background: rgba(255, 255, 255, 0.88);
            backdrop-filter: blur(12px);
            -webkit-backdrop-filter: blur(12px);
            border: 1px solid var(--outline-variant);
            border-radius: var(--radius-pill);
            padding: 0.55rem 0.75rem 0.55rem 0.65rem;
            margin-bottom: 1.25rem;
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 0.75rem;
            box-shadow: var(--shadow-card);
        }
        .vcd-brand {
            display: flex;
            align-items: center;
            gap: 0.65rem;
            min-width: 0;
        }
        .vcd-wordmark-desktop {
            font-size: 0.96rem;
            font-weight: 800;
            letter-spacing: -0.02em;
            color: var(--ink-primary);
            white-space: nowrap;
        }
        .vcd-wordmark-mobile {
            display: none;
            font-size: 0.95rem;
            font-weight: 800;
            letter-spacing: -0.02em;
            color: var(--ink-primary);
        }
        .vcd-nav-pills {
            display: flex;
            align-items: center;
            gap: 4px;
            background: var(--surface-track);
            border-radius: var(--radius-pill);
            padding: 4px;
        }
        .vcd-nav-pill {
            font-size: 0.8rem;
            font-weight: 600;
            color: var(--ink-muted);
            padding: 0.34rem 0.85rem;
            border-radius: var(--radius-pill);
            white-space: nowrap;
            text-decoration: none;
        }
        .vcd-nav-pill.active {
            background: var(--ink-primary);
            color: #FFFFFF;
            font-weight: 700;
        }
        .vcd-status-pill {
            display: inline-flex;
            align-items: center;
            gap: 6px;
            background: var(--bento-mint);
            color: var(--bento-mint-ink);
            border: 1px solid rgba(21, 128, 61, 0.22);
            border-radius: var(--radius-pill);
            padding: 0.36rem 0.85rem;
            font-size: 0.74rem;
            font-weight: 700;
            white-space: nowrap;
        }
        .vcd-status-dot {
            width: 7px;
            height: 7px;
            border-radius: 50%;
            background: var(--success);
            display: inline-block;
        }

        /* Editorial Hero Section */
        .vcd-hero {
            display: flex;
            align-items: flex-end;
            justify-content: space-between;
            gap: 1.5rem;
            margin: 0.35rem 0 1.25rem 0;
            flex-wrap: wrap;
        }
        .vcd-eyebrow {
            display: inline-flex;
            align-items: center;
            gap: 6px;
            background: var(--coral-soft);
            color: var(--coral-on-soft);
            font-size: 0.76rem;
            font-weight: 700;
            padding: 0.28rem 0.8rem;
            border-radius: var(--radius-pill);
            margin-bottom: 0.65rem;
            border: 1px solid rgba(232, 93, 63, 0.22);
        }
        .vcd-hero-title {
            font-size: 42px;
            font-weight: 800;
            line-height: 1.12;
            letter-spacing: -0.03em;
            color: var(--ink-primary);
            margin: 0;
        }
        .vcd-hero-accent {
            color: var(--coral);
        }
        .vcd-hero-sub {
            font-size: 1rem;
            color: var(--ink-muted);
            line-height: 1.5;
            margin: 0.55rem 0 0 0;
            max-width: 600px;
        }
        .vcd-streak-card {
            background: var(--surface-white);
            border: 1px solid var(--outline-variant);
            border-radius: var(--radius-lg);
            padding: 0.85rem 1.15rem;
            box-shadow: var(--shadow-card);
            min-width: 215px;
        }
        .vcd-streak-top {
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 8px;
            font-size: 0.75rem;
            font-weight: 700;
            color: var(--ink-muted);
            margin-bottom: 0.35rem;
        }
        .vcd-streak-badge {
            background: var(--amber-soft);
            color: var(--amber-on-soft);
            padding: 2px 8px;
            border-radius: var(--radius-pill);
            font-size: 0.72rem;
            font-weight: 700;
            font-variant-numeric: tabular-nums;
        }
        .vcd-stars {
            font-size: 1.15rem;
            letter-spacing: 3px;
            color: var(--amber);
            line-height: 1;
        }

        /* 4-Column Pastel Bento KPI Grid */
        .vcd-kpi-grid {
            display: grid;
            grid-template-columns: repeat(4, minmax(0, 1fr));
            gap: 14px;
            margin-bottom: 1.35rem;
        }
        .vcd-kpi {
            border-radius: var(--radius-lg);
            padding: 1rem 1.15rem;
            border: 1px solid rgba(28, 28, 25, 0.06);
            transition: transform 120ms ease-out;
        }
        .vcd-kpi:hover { transform: translateY(-2px); }
        .vcd-kpi.lavender { background: var(--bento-lavender); color: var(--bento-lavender-ink); }
        .vcd-kpi.coral    { background: var(--bento-coral);    color: var(--bento-coral-ink); }
        .vcd-kpi.mint     { background: var(--bento-mint);     color: var(--bento-mint-ink); }
        .vcd-kpi.rose     { background: var(--bento-rose);     color: var(--bento-rose-ink); }
        .vcd-kpi-label {
            font-size: 0.76rem;
            font-weight: 700;
            opacity: 0.85;
            margin-bottom: 0.3rem;
        }
        .vcd-kpi-value {
            font-size: 1.75rem;
            font-weight: 800;
            letter-spacing: -0.025em;
            line-height: 1.1;
            font-variant-numeric: tabular-nums;
        }
        .vcd-kpi-foot {
            font-size: 0.72rem;
            font-weight: 600;
            opacity: 0.72;
            margin-top: 0.25rem;
        }

        /* Main Elevated White Containers */
        div[data-testid="stVerticalBlockBorderWrapper"] {
            background: var(--surface-white) !important;
            border: 1px solid var(--outline-variant) !important;
            border-radius: var(--radius-xl) !important;
            box-shadow: var(--shadow-card) !important;
            padding: 1.25rem 1.35rem !important;
            margin-bottom: 1rem !important;
        }

        /* Custom content cards */
        .vcd-card {
            background: var(--surface-white);
            border: 1px solid var(--outline-variant);
            border-radius: var(--radius-xl);
            padding: 1.2rem 1.35rem;
            margin-bottom: 0.9rem;
            box-shadow: var(--shadow-card);
        }
        .vcd-card.lavender { background: var(--bento-lavender); border-color: rgba(46, 31, 94, 0.08); box-shadow: none; }
        .vcd-card.coral    { background: var(--bento-coral);    border-color: rgba(99, 27, 8, 0.08);  box-shadow: none; }
        .vcd-card.mint     { background: var(--bento-mint);     border-color: rgba(19, 71, 44, 0.08); box-shadow: none; }
        .vcd-card.rose     { background: var(--bento-rose);     border-color: rgba(94, 25, 48, 0.08); box-shadow: none; }
        .vcd-card.cream    { background: var(--surface-low);    border-color: var(--outline-variant); box-shadow: none; }

        .vcd-card-kicker {
            font-size: 0.72rem;
            font-weight: 800;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            opacity: 0.72;
            margin-bottom: 0.3rem;
        }
        .vcd-card-title {
            font-size: 1.12rem;
            font-weight: 800;
            letter-spacing: -0.015em;
            color: var(--ink-primary);
            margin: 0 0 0.35rem 0;
        }
        .vcd-card-headline {
            font-size: 1.03rem;
            font-weight: 600;
            line-height: 1.55;
            color: var(--ink-body);
            margin: 0;
        }

        /* Pill Chips */
        .vcd-chips {
            display: flex;
            flex-wrap: wrap;
            gap: 7px;
            margin: 0.4rem 0 0.9rem 0;
        }
        .vcd-chip {
            display: inline-flex;
            align-items: center;
            gap: 5px;
            padding: 0.3rem 0.8rem;
            border-radius: var(--radius-pill);
            font-size: 0.75rem;
            font-weight: 700;
            background: var(--surface-low);
            border: 1px solid var(--outline-variant);
            color: var(--ink-body);
        }
        .vcd-chip.dark {
            background: var(--ink-primary);
            color: #FFFFFF;
            border-color: var(--ink-primary);
        }
        .vcd-chip.coral {
            background: var(--coral-soft);
            color: var(--coral-on-soft);
            border-color: rgba(232, 93, 63, 0.28);
        }
        .vcd-chip.lilac {
            background: var(--bento-lavender);
            color: var(--bento-lavender-ink);
            border-color: rgba(46, 31, 94, 0.14);
        }
        .vcd-chip.mint {
            background: var(--bento-mint);
            color: var(--bento-mint-ink);
            border-color: rgba(19, 71, 44, 0.16);
        }

        /* Obsidian Primary Pill Buttons & Secondary Pills */
        .stButton > button,
        .stDownloadButton > button {
            border-radius: var(--radius-pill) !important;
            font-weight: 700 !important;
            font-size: 0.88rem !important;
            border: 1px solid var(--outline-variant) !important;
            background: var(--surface-white) !important;
            color: var(--ink-primary) !important;
            padding: 0.52rem 1.2rem !important;
            transition: transform 120ms ease-out, background 120ms ease-out, border-color 120ms ease-out !important;
        }
        .stButton > button[kind="primary"] {
            background: var(--ink-primary) !important;
            color: #FFFFFF !important;
            border-color: var(--ink-primary) !important;
            box-shadow: 0 6px 16px -6px rgba(24, 24, 27, 0.42) !important;
        }
        .stButton > button[kind="primary"]:hover {
            background: var(--coral) !important;
            border-color: var(--coral) !important;
            transform: translateY(-1px);
        }
        .stButton > button:hover,
        .stDownloadButton > button:hover {
            border-color: var(--ink-primary) !important;
            transform: translateY(-1px);
        }

        /* Inputs & Selects */
        .stTextArea textarea,
        .stTextInput input,
        .stSelectbox div[data-baseweb="select"] > div {
            border-radius: var(--radius-sm) !important;
            background: var(--surface-low) !important;
            border: 1px solid var(--outline-variant) !important;
            color: var(--ink-body) !important;
            font-size: 0.92rem !important;
        }
        .stTextArea textarea:focus,
        .stTextInput input:focus {
            background: var(--surface-white) !important;
            border-color: var(--coral) !important;
            box-shadow: 0 0 0 3px rgba(232, 93, 63, 0.14) !important;
        }

        /* Segmented Pill Radio (Input Selector) */
        div[data-testid="stRadio"] > div[role="radiogroup"] {
            gap: 6px;
        }

        /* Obsidian Segmented Output Tabs */
        .stTabs [data-baseweb="tab-list"] {
            background: var(--surface-track);
            border: 1px solid var(--outline-variant);
            border-radius: var(--radius-pill);
            padding: 5px;
            gap: 4px;
            overflow-x: auto;
            flex-wrap: nowrap;
            scrollbar-width: none;
        }
        .stTabs [data-baseweb="tab-list"]::-webkit-scrollbar { display: none; }
        .stTabs [data-baseweb="tab"] {
            border-radius: var(--radius-pill) !important;
            font-weight: 700 !important;
            font-size: 0.85rem !important;
            padding: 0.48rem 1.15rem !important;
            color: var(--ink-muted) !important;
            white-space: nowrap !important;
            border: none !important;
            background: transparent !important;
            transition: background 120ms ease-out, color 120ms ease-out !important;
        }
        .stTabs [aria-selected="true"] {
            background: var(--ink-primary) !important;
            color: #FFFFFF !important;
        }
        .stTabs [data-baseweb="tab-highlight"],
        .stTabs [data-baseweb="tab-border"] {
            display: none !important;
        }

        /* Semantic Quiz Feedback Cards */
        .vcd-feedback-ok {
            background: var(--success-bg);
            color: var(--success-ink);
            border: 1px solid rgba(21, 128, 61, 0.28);
            border-radius: var(--radius-md);
            padding: 0.8rem 1rem;
            margin-top: 0.55rem;
            font-size: 0.9rem;
            line-height: 1.45;
        }
        .vcd-feedback-err {
            background: var(--coral-soft);
            color: var(--coral-on-soft);
            border: 1px solid rgba(232, 93, 63, 0.35);
            border-radius: var(--radius-md);
            padding: 0.8rem 1rem;
            margin-top: 0.55rem;
            font-size: 0.9rem;
            line-height: 1.45;
        }

        /* Caveat Card */
        .vcd-caveat {
            background: var(--bento-rose);
            color: var(--bento-rose-ink);
            border-left: 4px solid var(--coral);
            border-radius: var(--radius-sm);
            padding: 0.9rem 1.1rem;
            font-size: 0.92rem;
            line-height: 1.5;
            margin-top: 0.85rem;
        }

        /* Flashcard */
        .vcd-flashcard {
            background: var(--surface-white);
            border: 1px solid var(--outline-variant);
            border-radius: var(--radius-lg);
            padding: 1.05rem 1.15rem;
            box-shadow: var(--shadow-card);
            height: 100%;
        }
        .vcd-fc-front {
            font-weight: 800;
            font-size: 0.98rem;
            color: var(--ink-primary);
            margin-bottom: 0.35rem;
        }
        .vcd-fc-back {
            font-size: 0.87rem;
            color: var(--ink-muted);
            line-height: 1.5;
        }

        /* Mobile Floating Obsidian Navigation Dock */
        .vcd-mobile-dock {
            display: none;
        }

        /* Responsive Mobile Rules (390px - 768px) */
        @media (max-width: 768px) {
            .block-container {
                padding-top: 0.45rem !important;
                padding-bottom: 6.2rem !important;
                padding-left: 0.85rem !important;
                padding-right: 0.85rem !important;
            }
            .vcd-wordmark-desktop,
            .vcd-nav-pills {
                display: none !important;
            }
            .vcd-wordmark-mobile {
                display: inline-block !important;
            }
            .vcd-topbar {
                padding: 0.45rem 0.6rem;
                margin-bottom: 0.85rem;
            }
            .vcd-hero {
                flex-direction: column;
                align-items: flex-start;
                gap: 0.85rem;
                margin-bottom: 1rem;
            }
            .vcd-hero-title {
                font-size: 28px;
                line-height: 1.18;
                letter-spacing: -0.025em;
            }
            .vcd-hero-sub {
                font-size: 0.9rem;
            }
            .vcd-streak-card {
                width: 100%;
            }
            .vcd-kpi-grid {
                grid-template-columns: repeat(2, minmax(0, 1fr));
                gap: 10px;
                margin-bottom: 1rem;
            }
            .vcd-kpi {
                padding: 0.85rem 0.95rem;
            }
            .vcd-kpi-value {
                font-size: 1.4rem;
            }
            div[data-testid="stVerticalBlockBorderWrapper"] {
                padding: 0.95rem 0.95rem !important;
                border-radius: 20px !important;
            }
            .stTabs [data-baseweb="tab"] {
                font-size: 0.78rem !important;
                padding: 0.42rem 0.82rem !important;
            }
            .vcd-mobile-dock {
                display: flex;
                position: fixed;
                bottom: 14px;
                left: 50%;
                transform: translateX(-50%);
                z-index: 9999;
                background: var(--ink-primary);
                color: #FFFFFF;
                border-radius: var(--radius-pill);
                padding: 7px 14px;
                gap: 18px;
                align-items: center;
                box-shadow: var(--shadow-dock);
                border: 1px solid rgba(255, 255, 255, 0.12);
            }
            .vcd-dock-item {
                display: flex;
                flex-direction: column;
                align-items: center;
                font-size: 0.65rem;
                font-weight: 700;
                color: rgba(255, 255, 255, 0.68);
                letter-spacing: 0.01em;
                text-decoration: none;
                gap: 1px;
            }
            .vcd-dock-item.active {
                color: #FFFFFF;
            }
            .vcd-dock-dot {
                font-size: 0.95rem;
                line-height: 1;
            }
            .vcd-dock-item.active .vcd-dock-dot {
                color: var(--coral);
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_topbar(model_status: str = "Qwen-First · Free") -> None:
    st.markdown(
        f"""
        <div class="vcd-topbar">
            <div class="vcd-brand">
                {BRAND_LOGO_SVG}
                <span class="vcd-wordmark-desktop">Visual Concept Deconstructor</span>
                <span class="vcd-wordmark-mobile">Deconstruct</span>
            </div>
            <div class="vcd-nav-pills">
                <span class="vcd-nav-pill active">Workspace</span>
                <span class="vcd-nav-pill">Study Pack</span>
                <span class="vcd-nav-pill">Free Models</span>
            </div>
            <div class="vcd-status-pill">
                <span class="vcd-status-dot"></span>
                <span>{html.escape(model_status)}</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_hero(analyzed_count: int) -> None:
    stars_filled = min(5, max(1, analyzed_count))
    stars_html = ("★" * stars_filled) + (f"<span style='opacity:0.25'>{'★' * (5 - stars_filled)}</span>")
    st.markdown(
        f"""
        <div class="vcd-hero">
            <div>
                <div class="vcd-eyebrow">✦ AI Study Companion · Mobile &amp; Desktop</div>
                <h1 class="vcd-hero-title">Deconstruct anything into<br/><span class="vcd-hero-accent">visual understanding.</span></h1>
                <p class="vcd-hero-sub">Paste a question, upload a textbook photo, or drop a PDF — get an adaptive explanation, interactive diagram, real-world analogy, and misconception quiz in under 30 seconds.</p>
            </div>
            <div class="vcd-streak-card">
                <div class="vcd-streak-top">
                    <span>Study Streak</span>
                    <span class="vcd-streak-badge">{analyzed_count} session{"s" if analyzed_count != 1 else ""}</span>
                </div>
                <div class="vcd-stars">{stars_html}</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_kpi_row(analyzed_count: int, concepts_count: int, quiz_score: str, elapsed: str) -> None:
    st.markdown(
        f"""
        <div class="vcd-kpi-grid">
            <div class="vcd-kpi lavender">
                <div class="vcd-kpi-label">Topics Analyzed</div>
                <div class="vcd-kpi-value">{analyzed_count}</div>
                <div class="vcd-kpi-foot">This session</div>
            </div>
            <div class="vcd-kpi coral">
                <div class="vcd-kpi-label">Concepts Mapped</div>
                <div class="vcd-kpi-value">{concepts_count}</div>
                <div class="vcd-kpi-foot">Structured graph</div>
            </div>
            <div class="vcd-kpi mint">
                <div class="vcd-kpi-label">Quiz Score</div>
                <div class="vcd-kpi-value">{html.escape(quiz_score)}</div>
                <div class="vcd-kpi-foot">Misconception check</div>
            </div>
            <div class="vcd-kpi rose">
                <div class="vcd-kpi-label">Last Run Time</div>
                <div class="vcd-kpi-value">{html.escape(elapsed)}</div>
                <div class="vcd-kpi-foot">Target &lt; 30s</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_chips(items: list[tuple[str, str]]) -> None:
    """Render pill chips from (text, variant) tuples where variant in {'dark','coral','lilac','mint',''}."""
    spans = "".join(
        f'<span class="vcd-chip {variant}">{html.escape(text)}</span>'
        for text, variant in items
        if text
    )
    st.markdown(f'<div class="vcd-chips">{spans}</div>', unsafe_allow_html=True)


def render_mobile_dock() -> None:
    """Floating obsidian mobile navigation dock matching Stitch Mobile screens."""
    st.markdown(
        """
        <nav class="vcd-mobile-dock" aria-label="Mobile Navigation">
            <a class="vcd-dock-item active" href="#top"><span class="vcd-dock-dot">⌂</span><span>Home</span></a>
            <a class="vcd-dock-item" href="#study-pack"><span class="vcd-dock-dot">◈</span><span>Map</span></a>
            <a class="vcd-dock-item" href="#study-pack"><span class="vcd-dock-dot">◎</span><span>Quiz</span></a>
            <a class="vcd-dock-item" href="#study-pack"><span class="vcd-dock-dot">▤</span><span>Cards</span></a>
        </nav>
        """,
        unsafe_allow_html=True,
    )
