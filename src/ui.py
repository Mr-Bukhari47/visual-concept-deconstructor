"""Unified Studyloop-inspired Emerald-Dark UI for Visual Concept Deconstructor.

Visually synthesized from all 4 user-uploaded AI Study Assistant references:
- Ref 4 (Studyloop AI Tutor Dashboard): deep obsidian-forest canvas (#090E0C),
  dark glass surfaces (#111815 / #16201B), luminous emerald-mint orb & glow (#10B981 / #34D399),
  centered "What do you want to master today?" prompt bar, dark progress cards.
- Ref 1 (Ask-Scan-Solve): crisp emerald answer badges, step-by-step explanations, model switcher pills.
- Ref 2 (Virtual Study Buddy): glowing orb centerpiece, subject filter pills, generous rounded composer.
- Ref 3 (AI Study Assistant Mobile): clean status accents, concise hierarchy, mobile-first spacing.

Anti-bug guarantees:
- Matches Streamlit native `base = "dark"` theme so dropdowns, uploaders, tables, and focus states align.
- Does NOT override Streamlit's Material icon font or clip `header[data-testid="stHeader"]`.
- Every navigation button is a REAL Streamlit widget in app.py (no dead static HTML pills).
- Explicit line-heights and safe bottom padding prevent overlapping or overlined text on all screens.
"""

from __future__ import annotations

import html
import streamlit as st

BRAND_LOGO_SVG = """<svg width="38" height="38" viewBox="0 0 40 40" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true" style="flex-shrink:0;display:block;">
  <rect width="40" height="40" rx="12" fill="#0F1714" stroke="#34D399" stroke-opacity="0.38" stroke-width="1.2"/>
  <circle cx="20" cy="20" r="10" fill="#10B981" fill-opacity="0.18"/>
  <path d="M20 10L29 26.5H11L20 10Z" stroke="#E6FBF2" stroke-width="1.8" stroke-linejoin="round"/>
  <path d="M13.5 21L26.5 16.5" stroke="#34D399" stroke-width="2" stroke-linecap="round"/>
  <circle cx="20" cy="10" r="2.4" fill="#34D399"/>
  <circle cx="11" cy="26.5" r="2.2" fill="#E6FBF2"/>
  <circle cx="29" cy="26.5" r="2.2" fill="#10B981"/>
</svg>"""


def inject_custom_css() -> None:
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=Source+Code+Pro:wght@500;600&display=swap');

        :root {
            --bg-canvas: #090E0C;
            --surface-1: #101714;
            --surface-2: #151F1B;
            --surface-3: #1C2923;
            --border-subtle: rgba(255, 255, 255, 0.09);
            --border-emerald: rgba(52, 211, 153, 0.28);
            --emerald: #10B981;
            --emerald-bright: #34D399;
            --emerald-soft: rgba(16, 185, 129, 0.14);
            --coral-warn: #FB7185;
            --coral-soft: rgba(251, 113, 133, 0.14);
            --amber: #FBBF24;
            --text-primary: #F3FAF6;
            --text-secondary: #A9C2B6;
            --text-muted: #7C968A;
            --radius-xl: 22px;
            --radius-lg: 16px;
            --radius-md: 12px;
            --radius-pill: 9999px;
        }

        /* Apply font safely WITHOUT breaking Streamlit's icon fonts */
        html, body, .stApp, .stMarkdown, .stText, p, li, label, input, textarea, button, h1, h2, h3, h4 {
            font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
        }
        code, pre, [data-testid="stCode"] code {
            font-family: 'Source Code Pro', monospace !important;
        }

        /* Studyloop Obsidian-Forest Canvas with luminous emerald glow */
        .stApp {
            background:
                radial-gradient(ellipse 65% 40% at 50% 0%, rgba(16, 185, 129, 0.17), transparent 62%),
                radial-gradient(ellipse 40% 30% at 8% 12%, rgba(52, 211, 153, 0.08), transparent 60%),
                radial-gradient(ellipse 40% 30% at 92% 18%, rgba(16, 185, 129, 0.07), transparent 60%),
                var(--bg-canvas) !important;
            color: var(--text-primary);
        }

        /* Keep Streamlit header transparent but do NOT shrink it to avoid overlap */
        header[data-testid="stHeader"] {
            background: rgba(9, 14, 12, 0.65) !important;
            backdrop-filter: blur(8px);
        }
        #MainMenu, footer { visibility: hidden; }

        .block-container {
            max-width: 1080px !important;
            padding-top: 3.2rem !important;
            padding-bottom: 3.5rem !important;
            padding-left: 1.5rem !important;
            padding-right: 1.5rem !important;
        }

        /* Fix markdown text spacing so nothing ever looks overlined or stacked */
        .stMarkdown p, .stMarkdown li {
            line-height: 1.6 !important;
            color: var(--text-primary);
        }
        .stMarkdown h1, .stMarkdown h2, .stMarkdown h3, .stMarkdown h4 {
            color: var(--text-primary) !important;
            line-height: 1.28 !important;
            letter-spacing: -0.02em;
            margin-top: 0.4rem !important;
            margin-bottom: 0.5rem !important;
        }
        [data-testid="stCaptionContainer"] p,
        .stCaption {
            color: var(--text-muted) !important;
            line-height: 1.45 !important;
        }
        hr {
            border-color: var(--border-subtle) !important;
            margin: 1.25rem 0 !important;
        }

        /* Sidebar */
        section[data-testid="stSidebar"] {
            background: #0D1411 !important;
            border-right: 1px solid var(--border-subtle) !important;
        }

        /* Brand Header Strip */
        .sl-brand-row {
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 12px;
            padding: 0.35rem 0 0.75rem 0;
            border-bottom: 1px solid var(--border-subtle);
            margin-bottom: 0.9rem;
            flex-wrap: wrap;
        }
        .sl-brand-left {
            display: flex;
            align-items: center;
            gap: 12px;
        }
        .sl-wordmark {
            font-size: 1.05rem;
            font-weight: 800;
            letter-spacing: -0.02em;
            color: var(--text-primary);
            line-height: 1.2;
        }
        .sl-subword {
            font-size: 0.74rem;
            font-weight: 600;
            color: var(--emerald-bright);
            display: flex;
            align-items: center;
            gap: 6px;
            margin-top: 2px;
        }
        .sl-dot {
            width: 7px;
            height: 7px;
            border-radius: 50%;
            background: var(--emerald-bright);
            box-shadow: 0 0 8px var(--emerald-bright);
            display: inline-block;
        }
        .sl-streak-pill {
            display: inline-flex;
            align-items: center;
            gap: 7px;
            background: var(--emerald-soft);
            border: 1px solid var(--border-emerald);
            color: var(--emerald-bright);
            border-radius: var(--radius-pill);
            padding: 0.38rem 0.95rem;
            font-size: 0.78rem;
            font-weight: 700;
            white-space: nowrap;
            font-variant-numeric: tabular-nums;
        }

        /* Centered Luminous Emerald Orb Hero (Ref 2 + Ref 4 Studyloop) */
        .sl-hero {
            text-align: center;
            padding: 1.1rem 0.5rem 1.25rem 0.5rem;
            max-width: 720px;
            margin: 0 auto;
        }
        .sl-orb-wrap {
            display: flex;
            justify-content: center;
            margin-bottom: 1rem;
        }
        .sl-orb {
            width: 68px;
            height: 68px;
            border-radius: 50%;
            background: radial-gradient(circle at 35% 30%, #A7F3D0 0%, #34D399 38%, #059669 78%, #064E3B 100%);
            box-shadow:
                0 0 38px rgba(16, 185, 129, 0.55),
                0 0 85px rgba(16, 185, 129, 0.22),
                inset 0 -6px 14px rgba(0, 0, 0, 0.28);
            position: relative;
        }
        .sl-orb::after {
            content: "";
            position: absolute;
            inset: -11px;
            border-radius: 50%;
            border: 1px solid rgba(52, 211, 153, 0.22);
        }
        .sl-eyebrow {
            font-size: 0.74rem;
            font-weight: 700;
            letter-spacing: 0.14em;
            text-transform: uppercase;
            color: var(--emerald-bright);
            margin-bottom: 0.45rem;
        }
        .sl-hero-title {
            font-size: clamp(1.75rem, 4.2vw, 2.75rem);
            font-weight: 800;
            line-height: 1.16;
            letter-spacing: -0.03em;
            color: var(--text-primary);
            margin: 0;
        }
        .sl-hero-sub {
            font-size: 0.96rem;
            line-height: 1.55;
            color: var(--text-secondary);
            margin: 0.6rem auto 0 auto;
            max-width: 560px;
        }

        /* Elevated Dark Surface Containers */
        div[data-testid="stVerticalBlockBorderWrapper"] {
            background: var(--surface-1) !important;
            border: 1px solid var(--border-subtle) !important;
            border-radius: var(--radius-xl) !important;
            padding: 1.15rem 1.25rem !important;
            margin-bottom: 0.9rem !important;
        }

        /* Dark Progress / KPI Cards (Ref 4 bottom row) */
        .sl-kpi-grid {
            display: grid;
            grid-template-columns: repeat(4, minmax(0, 1fr));
            gap: 12px;
            margin: 0.85rem 0 1.25rem 0;
        }
        .sl-kpi {
            background: var(--surface-1);
            border: 1px solid var(--border-subtle);
            border-radius: var(--radius-lg);
            padding: 0.95rem 1.05rem;
        }
        .sl-kpi-label {
            font-size: 0.72rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.06em;
            color: var(--text-muted);
            margin-bottom: 0.35rem;
        }
        .sl-kpi-val {
            font-size: 1.5rem;
            font-weight: 800;
            color: var(--text-primary);
            line-height: 1.15;
            font-variant-numeric: tabular-nums;
        }
        .sl-kpi-accent {
            font-size: 0.75rem;
            font-weight: 600;
            color: var(--emerald-bright);
            margin-top: 0.3rem;
        }

        /* Styled Content Cards */
        .sl-card {
            background: var(--surface-1);
            border: 1px solid var(--border-subtle);
            border-radius: var(--radius-lg);
            padding: 1.15rem 1.25rem;
            margin-bottom: 0.85rem;
        }
        .sl-card.emerald {
            background: linear-gradient(135deg, rgba(16, 185, 129, 0.14), rgba(16, 23, 20, 0.95));
            border-color: var(--border-emerald);
        }
        .sl-card.warn {
            background: var(--coral-soft);
            border-color: rgba(251, 113, 133, 0.32);
        }
        .sl-card-kicker {
            font-size: 0.72rem;
            font-weight: 800;
            letter-spacing: 0.08em;
            text-transform: uppercase;
            color: var(--emerald-bright);
            margin-bottom: 0.35rem;
        }
        .sl-card.warn .sl-card-kicker {
            color: #FDA4AF;
        }
        .sl-card-title {
            font-size: 1.08rem;
            font-weight: 800;
            color: var(--text-primary);
            line-height: 1.3;
            margin: 0 0 0.35rem 0;
        }
        .sl-card-body {
            font-size: 0.96rem;
            line-height: 1.6;
            color: var(--text-primary);
            margin: 0;
        }

        /* Chips */
        .sl-chips {
            display: flex;
            flex-wrap: wrap;
            gap: 8px;
            margin: 0.4rem 0 0.9rem 0;
        }
        .sl-chip {
            display: inline-flex;
            align-items: center;
            padding: 0.28rem 0.78rem;
            border-radius: var(--radius-pill);
            font-size: 0.75rem;
            font-weight: 700;
            line-height: 1.3;
            background: var(--surface-2);
            border: 1px solid var(--border-subtle);
            color: var(--text-secondary);
        }
        .sl-chip.emerald {
            background: var(--emerald-soft);
            border-color: var(--border-emerald);
            color: var(--emerald-bright);
        }
        .sl-chip.coral {
            background: var(--coral-soft);
            border-color: rgba(251, 113, 133, 0.32);
            color: #FDA4AF;
        }
        .sl-chip.amber {
            background: rgba(251, 191, 36, 0.14);
            border-color: rgba(251, 191, 36, 0.32);
            color: #FDE68A;
        }

        /* Buttons — real interactive pills with crisp contrast */
        .stButton > button,
        .stDownloadButton > button {
            border-radius: var(--radius-pill) !important;
            font-weight: 700 !important;
            font-size: 0.86rem !important;
            line-height: 1.25 !important;
            min-height: 2.55rem !important;
            border: 1px solid var(--border-subtle) !important;
            background: var(--surface-2) !important;
            color: var(--text-primary) !important;
            transition: background 0.15s ease, border-color 0.15s ease, transform 0.12s ease !important;
        }
        .stButton > button:hover,
        .stDownloadButton > button:hover {
            border-color: var(--emerald-bright) !important;
            background: var(--surface-3) !important;
            color: #FFFFFF !important;
        }
        .stButton > button[kind="primary"] {
            background: var(--emerald) !important;
            color: #052E1E !important;
            border-color: var(--emerald-bright) !important;
            box-shadow: 0 0 22px rgba(16, 185, 129, 0.32) !important;
        }
        .stButton > button[kind="primary"]:hover {
            background: var(--emerald-bright) !important;
            color: #022014 !important;
            transform: translateY(-1px);
        }

        /* Form Inputs */
        .stTextArea textarea,
        .stTextInput input,
        .stSelectbox div[data-baseweb="select"] > div {
            background: var(--surface-2) !important;
            border: 1px solid var(--border-subtle) !important;
            border-radius: var(--radius-md) !important;
            color: var(--text-primary) !important;
        }
        .stTextArea textarea:focus,
        .stTextInput input:focus {
            border-color: var(--emerald-bright) !important;
            box-shadow: 0 0 0 3px rgba(16, 185, 129, 0.18) !important;
        }
        .stTextArea label, .stTextInput label, .stSelectbox label, .stFileUploader label {
            color: var(--text-secondary) !important;
            font-weight: 600 !important;
            font-size: 0.82rem !important;
            margin-bottom: 0.25rem !important;
        }

        /* Quiz & Radio Readability */
        div[data-testid="stRadio"] label p {
            color: var(--text-primary) !important;
            font-size: 0.92rem !important;
            line-height: 1.45 !important;
        }

        /* Tables */
        [data-testid="stTable"] table {
            background: var(--surface-1) !important;
            color: var(--text-primary) !important;
            border-radius: var(--radius-md) !important;
            overflow: hidden;
        }
        [data-testid="stTable"] th {
            background: var(--surface-2) !important;
            color: var(--emerald-bright) !important;
        }
        [data-testid="stTable"] td {
            border-color: var(--border-subtle) !important;
            color: var(--text-primary) !important;
        }

        /* Quiz Feedback Banners */
        .sl-feedback-ok {
            background: var(--emerald-soft);
            border: 1px solid var(--border-emerald);
            border-radius: var(--radius-md);
            padding: 0.8rem 1rem;
            margin-top: 0.55rem;
            color: #D1FAE5;
            font-size: 0.9rem;
            line-height: 1.5;
        }
        .sl-feedback-err {
            background: var(--coral-soft);
            border: 1px solid rgba(251, 113, 133, 0.35);
            border-radius: var(--radius-md);
            padding: 0.8rem 1rem;
            margin-top: 0.55rem;
            color: #FFE4E6;
            font-size: 0.9rem;
            line-height: 1.5;
        }

        /* Flashcard */
        .sl-flashcard {
            background: var(--surface-1);
            border: 1px solid var(--border-subtle);
            border-radius: var(--radius-lg);
            padding: 1.05rem 1.15rem;
            margin-bottom: 0.7rem;
        }
        .sl-fc-front {
            font-weight: 800;
            font-size: 0.98rem;
            color: var(--emerald-bright);
            margin-bottom: 0.35rem;
            line-height: 1.3;
        }
        .sl-fc-back {
            font-size: 0.89rem;
            color: var(--text-secondary);
            line-height: 1.55;
        }

        /* Mobile Optimization */
        @media (max-width: 768px) {
            .block-container {
                padding-top: 3rem !important;
                padding-left: 0.85rem !important;
                padding-right: 0.85rem !important;
                padding-bottom: 3rem !important;
            }
            .sl-hero {
                padding: 0.65rem 0.25rem 0.9rem 0.25rem;
            }
            .sl-orb {
                width: 56px;
                height: 56px;
            }
            .sl-kpi-grid {
                grid-template-columns: repeat(2, minmax(0, 1fr));
                gap: 9px;
            }
            .sl-kpi {
                padding: 0.8rem 0.85rem;
            }
            .sl-kpi-val {
                font-size: 1.25rem;
            }
            div[data-testid="stVerticalBlockBorderWrapper"] {
                padding: 0.9rem 0.9rem !important;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_brand_header(status_label: str, analyzed_count: int) -> None:
    streak_txt = f"{analyzed_count} session{'s' if analyzed_count != 1 else ''}"
    st.markdown(
        f"""
        <div class="sl-brand-row">
            <div class="sl-brand-left">
                {BRAND_LOGO_SVG}
                <div>
                    <div class="sl-wordmark">Visual Concept Deconstructor</div>
                    <div class="sl-subword"><span class="sl-dot"></span><span>{html.escape(status_label)}</span></div>
                </div>
            </div>
            <div class="sl-streak-pill">⚡ {html.escape(streak_txt)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_hero() -> None:
    st.markdown(
        """
        <div class="sl-hero">
            <div class="sl-orb-wrap"><div class="sl-orb"></div></div>
            <div class="sl-eyebrow">AI Study Companion · Mobile &amp; Desktop</div>
            <h1 class="sl-hero-title">What do you want to master today?</h1>
            <p class="sl-hero-sub">Ask a question, upload a textbook photo, or drop a PDF — get a tailored explanation, interactive diagram, analogy, quiz, and flashcards in seconds.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_kpi_row(analyzed_count: int, concepts_count: int, quiz_score: str, elapsed: str) -> None:
    st.markdown(
        f"""
        <div class="sl-kpi-grid">
            <div class="sl-kpi">
                <div class="sl-kpi-label">Topics Studied</div>
                <div class="sl-kpi-val">{analyzed_count}</div>
                <div class="sl-kpi-accent">Active session</div>
            </div>
            <div class="sl-kpi">
                <div class="sl-kpi-label">Concepts Mapped</div>
                <div class="sl-kpi-val">{concepts_count}</div>
                <div class="sl-kpi-accent">Graph ready</div>
            </div>
            <div class="sl-kpi">
                <div class="sl-kpi-label">Quiz Score</div>
                <div class="sl-kpi-val">{html.escape(quiz_score)}</div>
                <div class="sl-kpi-accent">Misconception check</div>
            </div>
            <div class="sl-kpi">
                <div class="sl-kpi-label">Run Time</div>
                <div class="sl-kpi-val">{html.escape(elapsed)}</div>
                <div class="sl-kpi-accent">Target &lt; 30s</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_chips(items: list[tuple[str, str]]) -> None:
    spans = "".join(
        f'<span class="sl-chip {variant}">{html.escape(text)}</span>'
        for text, variant in items
        if text
    )
    st.markdown(f'<div class="sl-chips">{spans}</div>', unsafe_allow_html=True)
