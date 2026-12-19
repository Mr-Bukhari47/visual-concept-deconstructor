"""Mobile-first CSS and UI components inspired by the uploaded Dribbble EdTech designs.

Design palette synthesis:
- Screenshot 1 (Anastasia): Warm cream canvas (#F8F4EF), coral primary (#EE6C4D),
  amber streak stars (#F4C95D), obsidian active pills (#161618), clean stat cards.
- Screenshot 2 (Nixtio): Soft lilac (#EAE4F4), blush rose (#F3E1E5), sage mint (#E2F0EB),
  rounded bento cards, pill filter chips, bold display typography.
"""

from __future__ import annotations

import html
import streamlit as st


def inject_custom_css() -> None:
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

        :root {
            --bg-cream: #F8F4EF;
            --surface-white: #FFFFFF;
            --surface-sand: #F1EBE3;
            --surface-lilac: #EAE4F4;
            --surface-rose: #F4E2E6;
            --surface-mint: #E2F0EB;
            --surface-coral-soft: #FDECE7;
            --accent-coral: #EE6C4D;
            --accent-coral-dark: #D8583A;
            --accent-amber: #F4C95D;
            --ink: #161618;
            --ink-muted: #5F5A54;
            --border-soft: rgba(22, 22, 24, 0.08);
            --radius-lg: 22px;
            --radius-md: 16px;
            --radius-pill: 999px;
        }

        html, body, [class*="css"] {
            font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif !important;
            color: var(--ink);
        }

        .stApp {
            background:
                radial-gradient(circle at 8% 4%, rgba(234, 228, 244, 0.65), transparent 34%),
                radial-gradient(circle at 92% 6%, rgba(253, 236, 231, 0.72), transparent 32%),
                var(--bg-cream);
        }

        .block-container {
            max-width: 980px !important;
            padding-top: 1.25rem !important;
            padding-bottom: 3rem !important;
            padding-left: 1.1rem !important;
            padding-right: 1.1rem !important;
        }

        /* Sidebar polish */
        section[data-testid="stSidebar"] {
            background: #FBF8F4 !important;
            border-right: 1px solid var(--border-soft);
        }

        /* Hero greeting banner */
        .vcd-hero {
            background: var(--surface-white);
            border: 1px solid var(--border-soft);
            border-radius: var(--radius-lg);
            padding: 1.25rem 1.4rem;
            margin-bottom: 1rem;
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 1rem;
            flex-wrap: wrap;
        }
        .vcd-hero-kicker {
            font-size: 0.78rem;
            font-weight: 700;
            letter-spacing: 0.02em;
            color: var(--accent-coral);
            background: var(--surface-coral-soft);
            display: inline-flex;
            align-items: center;
            gap: 6px;
            padding: 4px 12px;
            border-radius: var(--radius-pill);
            margin-bottom: 0.45rem;
        }
        .vcd-hero-title {
            font-size: clamp(1.55rem, 3.2vw, 2.25rem);
            font-weight: 800;
            letter-spacing: -0.03em;
            line-height: 1.12;
            margin: 0;
            color: var(--ink);
        }
        .vcd-hero-sub {
            font-size: 0.92rem;
            color: var(--ink-muted);
            margin: 0.35rem 0 0 0;
            line-height: 1.45;
        }
        .vcd-streak-box {
            background: var(--surface-sand);
            border-radius: var(--radius-md);
            padding: 0.7rem 0.95rem;
            min-width: 185px;
        }
        .vcd-streak-label {
            font-size: 0.72rem;
            font-weight: 700;
            color: var(--ink-muted);
            margin-bottom: 4px;
            display: flex;
            justify-content: space-between;
        }
        .vcd-stars {
            font-size: 1.05rem;
            letter-spacing: 3px;
            color: var(--accent-amber);
        }

        /* Bento KPI cards */
        .vcd-kpi-grid {
            display: grid;
            grid-template-columns: repeat(4, minmax(0, 1fr));
            gap: 0.75rem;
            margin-bottom: 1rem;
        }
        .vcd-kpi {
            border-radius: var(--radius-md);
            padding: 0.85rem 1rem;
            border: 1px solid var(--border-soft);
        }
        .vcd-kpi.lilac { background: var(--surface-lilac); }
        .vcd-kpi.coral { background: var(--surface-coral-soft); }
        .vcd-kpi.mint  { background: var(--surface-mint); }
        .vcd-kpi.rose  { background: var(--surface-rose); }
        .vcd-kpi-val {
            font-size: 1.45rem;
            font-weight: 800;
            letter-spacing: -0.02em;
            color: var(--ink);
            line-height: 1.1;
        }
        .vcd-kpi-lbl {
            font-size: 0.74rem;
            font-weight: 600;
            color: var(--ink-muted);
            margin-top: 3px;
        }

        /* Soft rounded content cards */
        .vcd-card {
            background: var(--surface-white);
            border: 1px solid var(--border-soft);
            border-radius: var(--radius-lg);
            padding: 1.15rem 1.25rem;
            margin-bottom: 0.85rem;
        }
        .vcd-card.lilac { background: var(--surface-lilac); }
        .vcd-card.coral { background: var(--surface-coral-soft); }
        .vcd-card.mint  { background: var(--surface-mint); }
        .vcd-card.rose  { background: var(--surface-rose); }
        .vcd-card.sand  { background: var(--surface-sand); }

        .vcd-card-title {
            font-size: 1.05rem;
            font-weight: 800;
            letter-spacing: -0.015em;
            color: var(--ink);
            margin: 0 0 0.35rem 0;
        }
        .vcd-card-headline {
            font-size: 1.02rem;
            font-weight: 600;
            line-height: 1.5;
            color: var(--ink);
            margin: 0;
        }

        /* Pill chips */
        .vcd-chips {
            display: flex;
            flex-wrap: wrap;
            gap: 6px;
            margin: 0.45rem 0 0.85rem 0;
        }
        .vcd-chip {
            display: inline-flex;
            align-items: center;
            gap: 5px;
            padding: 4px 11px;
            border-radius: var(--radius-pill);
            font-size: 0.75rem;
            font-weight: 700;
            background: var(--surface-white);
            border: 1px solid var(--border-soft);
            color: var(--ink);
        }
        .vcd-chip.dark {
            background: var(--ink);
            color: #FFFFFF;
            border-color: var(--ink);
        }
        .vcd-chip.coral {
            background: var(--surface-coral-soft);
            color: #9E341D;
            border-color: rgba(238, 108, 77, 0.28);
        }
        .vcd-chip.lilac {
            background: var(--surface-lilac);
            color: #3D2B66;
            border-color: rgba(124, 92, 191, 0.22);
        }

        /* Buttons — rounded pills */
        .stButton > button,
        .stDownloadButton > button {
            border-radius: var(--radius-pill) !important;
            font-weight: 700 !important;
            border: 1px solid var(--border-soft) !important;
            padding: 0.5rem 1.15rem !important;
            transition: transform 0.12s ease, background 0.15s ease !important;
        }
        .stButton > button[kind="primary"] {
            background: var(--ink) !important;
            color: #FFFFFF !important;
            border-color: var(--ink) !important;
        }
        .stButton > button[kind="primary"]:hover {
            background: var(--accent-coral) !important;
            border-color: var(--accent-coral) !important;
            transform: translateY(-1px);
        }
        .stButton > button:hover,
        .stDownloadButton > button:hover {
            border-color: var(--ink) !important;
            transform: translateY(-1px);
        }

        /* Inputs */
        .stTextArea textarea,
        .stTextInput input,
        .stSelectbox div[data-baseweb="select"] > div {
            border-radius: var(--radius-md) !important;
            background: #FFFFFF !important;
            border: 1px solid var(--border-soft) !important;
        }

        /* Segmented Tabs inspired by Screenshot 1 & 2 */
        .stTabs [data-baseweb="tab-list"] {
            background: var(--surface-white);
            border: 1px solid var(--border-soft);
            border-radius: var(--radius-pill);
            padding: 5px;
            gap: 4px;
            overflow-x: auto;
            flex-wrap: nowrap;
        }
        .stTabs [data-baseweb="tab"] {
            border-radius: var(--radius-pill) !important;
            font-weight: 700 !important;
            font-size: 0.85rem !important;
            padding: 0.45rem 1rem !important;
            color: var(--ink-muted) !important;
            white-space: nowrap !important;
            border: none !important;
            background: transparent !important;
        }
        .stTabs [aria-selected="true"] {
            background: var(--ink) !important;
            color: #FFFFFF !important;
        }
        .stTabs [data-baseweb="tab-highlight"],
        .stTabs [data-baseweb="tab-border"] {
            display: none !important;
        }

        /* Quiz option feedback card */
        .vcd-feedback-ok {
            background: var(--surface-mint);
            border: 1px solid rgba(45, 134, 98, 0.28);
            border-radius: var(--radius-md);
            padding: 0.7rem 0.95rem;
            margin-top: 0.4rem;
            font-size: 0.88rem;
        }
        .vcd-feedback-err {
            background: var(--surface-coral-soft);
            border: 1px solid rgba(238, 108, 77, 0.35);
            border-radius: var(--radius-md);
            padding: 0.7rem 0.95rem;
            margin-top: 0.4rem;
            font-size: 0.88rem;
        }

        /* Caveat note */
        .vcd-caveat {
            background: var(--surface-rose);
            border-left: 4px solid var(--accent-coral);
            border-radius: 12px;
            padding: 0.8rem 1rem;
            font-size: 0.9rem;
            margin-top: 0.75rem;
        }

        /* Flashcard */
        .vcd-flashcard {
            background: var(--surface-white);
            border: 1px solid var(--border-soft);
            border-radius: var(--radius-md);
            padding: 0.9rem 1rem;
            height: 100%;
        }
        .vcd-fc-front {
            font-weight: 800;
            font-size: 0.95rem;
            color: var(--ink);
            margin-bottom: 0.3rem;
        }
        .vcd-fc-back {
            font-size: 0.84rem;
            color: var(--ink-muted);
            line-height: 1.45;
        }

        /* Mobile responsiveness */
        @media (max-width: 768px) {
            .block-container {
                padding-top: 0.75rem !important;
                padding-left: 0.75rem !important;
                padding-right: 0.75rem !important;
            }
            .vcd-hero {
                padding: 1rem;
                flex-direction: column;
                align-items: flex-start;
            }
            .vcd-streak-box {
                width: 100%;
            }
            .vcd-kpi-grid {
                grid-template-columns: repeat(2, minmax(0, 1fr));
                gap: 0.55rem;
            }
            .vcd-kpi {
                padding: 0.75rem 0.85rem;
            }
            .vcd-kpi-val {
                font-size: 1.25rem;
            }
            .stTabs [data-baseweb="tab"] {
                font-size: 0.78rem !important;
                padding: 0.4rem 0.75rem !important;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_hero(analyzed_count: int) -> None:
    stars_filled = min(5, max(1, analyzed_count))
    stars_html = ("★" * stars_filled) + ("<span style='opacity:0.28'>" + "★" * (5 - stars_filled) + "</span>")
    st.markdown(
        f"""
        <div class="vcd-hero">
            <div>
                <div class="vcd-hero-kicker">✦ Visual Concept Deconstructor</div>
                <h1 class="vcd-hero-title">Turn any question, page, or PDF<br/>into visual understanding.</h1>
                <p class="vcd-hero-sub">Adaptive explanation, interactive diagram, real-world analogy &amp; misconception quiz — powered by free multi-models (Qwen-first).</p>
            </div>
            <div class="vcd-streak-box">
                <div class="vcd-streak-label">
                    <span>Study Streak</span>
                    <span>{analyzed_count} session{"s" if analyzed_count != 1 else ""}</span>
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
            <div class="vcd-kpi lilac">
                <div class="vcd-kpi-val">{analyzed_count}</div>
                <div class="vcd-kpi-lbl">Topics Analyzed</div>
            </div>
            <div class="vcd-kpi coral">
                <div class="vcd-kpi-val">{concepts_count}</div>
                <div class="vcd-kpi-lbl">Concepts Mapped</div>
            </div>
            <div class="vcd-kpi mint">
                <div class="vcd-kpi-val">{html.escape(quiz_score)}</div>
                <div class="vcd-kpi-lbl">Quiz Score</div>
            </div>
            <div class="vcd-kpi rose">
                <div class="vcd-kpi-val">{html.escape(elapsed)}</div>
                <div class="vcd-kpi-lbl">Last Run Time</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_chips(items: list[tuple[str, str]]) -> None:
    """Render pill chips from (text, variant) tuples where variant in {'dark','coral','lilac',''}."""
    spans = "".join(
        f'<span class="vcd-chip {variant}">{html.escape(text)}</span>'
        for text, variant in items
        if text
    )
    st.markdown(f'<div class="vcd-chips">{spans}</div>', unsafe_allow_html=True)
