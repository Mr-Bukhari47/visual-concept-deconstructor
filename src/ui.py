"""Personalized 4-Theme (Dark + Light) Design System for Visual Concept Deconstructor.

Each theme is crafted from the user's uploaded Dribbble references:
1. "emerald" — Studyloop Emerald (Ref 4 Studyloop + Ref 2 Study Buddy)
2. "coral"   — Editorial Coral (Anastasia warm cream/coral + Stitch DESIGN.md)
3. "lime"    — Lime Ask & Solve (Ref 1 Ask-Scan-Solve + Ref 2 Study Buddy)
4. "aura"    — Aura Mint & Lilac (Ref 3 AI Study Assistant + Nixtio pastel bento)

Every theme supports BOTH stabilized Dark and Light modes with zero text-overlap bugs,
explicit line-heights, accessible contrast, and smooth GPU-accelerated animations.
"""

from __future__ import annotations

import html
import streamlit as st

THEMES: dict[str, dict] = {
    "emerald": {
        "name": "Studyloop Emerald",
        "tag": "Obsidian · Luminous Mint",
        "desc": "Inspired by Studyloop AI Tutor — deep focus canvas with glowing emerald accents.",
        "swatch": ["#090E0C", "#10B981", "#34D399", "#F4FBF7"],
        "dark": {
            "bg": "#090E0C",
            "glow_1": "rgba(16, 185, 129, 0.19)",
            "glow_2": "rgba(52, 211, 153, 0.09)",
            "surface_1": "#101714",
            "surface_2": "#151F1B",
            "surface_3": "#1C2A24",
            "border": "rgba(255, 255, 255, 0.09)",
            "border_accent": "rgba(52, 211, 153, 0.30)",
            "accent": "#10B981",
            "accent_bright": "#34D399",
            "accent_soft": "rgba(16, 185, 129, 0.14)",
            "accent_ink": "#042819",
            "warn": "#FB7185",
            "warn_soft": "rgba(251, 113, 133, 0.14)",
            "warn_text": "#FFE4E6",
            "ok_soft": "rgba(16, 185, 129, 0.16)",
            "ok_text": "#D1FAE5",
            "text": "#F3FAF6",
            "text_sec": "#A9C2B6",
            "text_muted": "#7C968A",
            "header_bg": "rgba(9, 14, 12, 0.72)",
            "orb": "radial-gradient(circle at 34% 28%, #A7F3D0 0%, #34D399 40%, #059669 78%, #064E3B 100%)",
            "orb_glow": "rgba(16, 185, 129, 0.55)",
            "mermaid_mode": "dark",
            "mermaid_bg": "#0B120F",
            "mermaid_node": "#15251E",
        },
        "light": {
            "bg": "#F4FAF7",
            "glow_1": "rgba(16, 185, 129, 0.16)",
            "glow_2": "rgba(52, 211, 153, 0.12)",
            "surface_1": "#FFFFFF",
            "surface_2": "#EFF7F3",
            "surface_3": "#E2F1EA",
            "border": "rgba(15, 45, 34, 0.10)",
            "border_accent": "rgba(5, 150, 105, 0.28)",
            "accent": "#059669",
            "accent_bright": "#047857",
            "accent_soft": "rgba(16, 185, 129, 0.12)",
            "accent_ink": "#FFFFFF",
            "warn": "#DC2626",
            "warn_soft": "#FEF2F2",
            "warn_text": "#7F1D1D",
            "ok_soft": "#ECFDF5",
            "ok_text": "#065F46",
            "text": "#0E1F18",
            "text_sec": "#355145",
            "text_muted": "#5C786C",
            "header_bg": "rgba(244, 250, 247, 0.80)",
            "orb": "radial-gradient(circle at 34% 28%, #D1FAE5 0%, #34D399 44%, #059669 85%)",
            "orb_glow": "rgba(5, 150, 105, 0.40)",
            "mermaid_mode": "light",
            "mermaid_bg": "#F7FCF9",
            "mermaid_node": "#E7F7EF",
        },
    },
    "coral": {
        "name": "Editorial Coral",
        "tag": "Warm Cream · Coral & Amber",
        "desc": "Inspired by warm editorial EdTech — calm cream surfaces with energetic coral highlights.",
        "swatch": ["#FCF9F4", "#E85D3F", "#F59E0B", "#18181B"],
        "dark": {
            "bg": "#12100E",
            "glow_1": "rgba(232, 93, 63, 0.18)",
            "glow_2": "rgba(245, 158, 11, 0.10)",
            "surface_1": "#1A1714",
            "surface_2": "#231F1B",
            "surface_3": "#2E2823",
            "border": "rgba(255, 245, 235, 0.09)",
            "border_accent": "rgba(232, 93, 63, 0.35)",
            "accent": "#E85D3F",
            "accent_bright": "#FB8467",
            "accent_soft": "rgba(232, 93, 63, 0.16)",
            "accent_ink": "#FFFFFF",
            "warn": "#F59E0B",
            "warn_soft": "rgba(245, 158, 11, 0.15)",
            "warn_text": "#FEF3C7",
            "ok_soft": "rgba(16, 185, 129, 0.16)",
            "ok_text": "#D1FAE5",
            "text": "#FAF5EF",
            "text_sec": "#D1C5B9",
            "text_muted": "#9A8E83",
            "header_bg": "rgba(18, 16, 14, 0.78)",
            "orb": "radial-gradient(circle at 34% 28%, #FED7AA 0%, #FB8467 38%, #E85D3F 76%, #7C2D12 100%)",
            "orb_glow": "rgba(232, 93, 63, 0.50)",
            "mermaid_mode": "dark",
            "mermaid_bg": "#151210",
            "mermaid_node": "#261E19",
        },
        "light": {
            "bg": "#FCF9F4",
            "glow_1": "rgba(232, 93, 63, 0.13)",
            "glow_2": "rgba(245, 158, 11, 0.10)",
            "surface_1": "#FFFFFF",
            "surface_2": "#F5F0E8",
            "surface_3": "#ECE5DA",
            "border": "rgba(28, 28, 25, 0.09)",
            "border_accent": "rgba(232, 93, 63, 0.30)",
            "accent": "#E85D3F",
            "accent_bright": "#C84327",
            "accent_soft": "#FFEDE9",
            "accent_ink": "#FFFFFF",
            "warn": "#B45309",
            "warn_soft": "#FEF3C7",
            "warn_text": "#78350F",
            "ok_soft": "#ECFDF5",
            "ok_text": "#065F46",
            "text": "#18181B",
            "text_sec": "#4B4742",
            "text_muted": "#726C66",
            "header_bg": "rgba(252, 249, 244, 0.84)",
            "orb": "radial-gradient(circle at 34% 28%, #FDE68A 0%, #FB8467 42%, #E85D3F 84%)",
            "orb_glow": "rgba(232, 93, 63, 0.38)",
            "mermaid_mode": "light",
            "mermaid_bg": "#FFFDF9",
            "mermaid_node": "#FFEDE9",
        },
    },
    "lime": {
        "name": "Lime Ask & Solve",
        "tag": "Crisp · Electric Lime",
        "desc": "Inspired by Ask-Scan-Solve & Study Buddy — punchy lime energy built for fast Q&A.",
        "swatch": ["#0D110C", "#84CC16", "#A3E635", "#F7FBF3"],
        "dark": {
            "bg": "#0D110C",
            "glow_1": "rgba(132, 204, 22, 0.18)",
            "glow_2": "rgba(163, 230, 53, 0.08)",
            "surface_1": "#141A13",
            "surface_2": "#1B231A",
            "surface_3": "#242E22",
            "border": "rgba(255, 255, 255, 0.09)",
            "border_accent": "rgba(163, 230, 53, 0.32)",
            "accent": "#84CC16",
            "accent_bright": "#A3E635",
            "accent_soft": "rgba(132, 204, 22, 0.15)",
            "accent_ink": "#142402",
            "warn": "#FB7185",
            "warn_soft": "rgba(251, 113, 133, 0.14)",
            "warn_text": "#FFE4E6",
            "ok_soft": "rgba(132, 204, 22, 0.16)",
            "ok_text": "#ECFCCB",
            "text": "#F5FAF0",
            "text_sec": "#BAC9B0",
            "text_muted": "#87987E",
            "header_bg": "rgba(13, 17, 12, 0.76)",
            "orb": "radial-gradient(circle at 34% 28%, #ECFCCB 0%, #A3E635 38%, #65A30D 78%, #365314 100%)",
            "orb_glow": "rgba(132, 204, 22, 0.52)",
            "mermaid_mode": "dark",
            "mermaid_bg": "#0F140E",
            "mermaid_node": "#1D2818",
        },
        "light": {
            "bg": "#F7FBF3",
            "glow_1": "rgba(132, 204, 22, 0.16)",
            "glow_2": "rgba(77, 124, 15, 0.08)",
            "surface_1": "#FFFFFF",
            "surface_2": "#EFF5EA",
            "surface_3": "#E3ECDC",
            "border": "rgba(26, 46, 5, 0.10)",
            "border_accent": "rgba(101, 163, 13, 0.30)",
            "accent": "#65A30D",
            "accent_bright": "#4D7C0F",
            "accent_soft": "#ECFCCB",
            "accent_ink": "#FFFFFF",
            "warn": "#DC2626",
            "warn_soft": "#FEF2F2",
            "warn_text": "#7F1D1D",
            "ok_soft": "#ECFCCB",
            "ok_text": "#365314",
            "text": "#1A2412",
            "text_sec": "#405232",
            "text_muted": "#647657",
            "header_bg": "rgba(247, 251, 243, 0.84)",
            "orb": "radial-gradient(circle at 34% 28%, #F7FEE7 0%, #A3E635 45%, #65A30D 88%)",
            "orb_glow": "rgba(101, 163, 13, 0.38)",
            "mermaid_mode": "light",
            "mermaid_bg": "#FAFDF7",
            "mermaid_node": "#ECFCCB",
        },
    },
    "aura": {
        "name": "Aura Mint & Lilac",
        "tag": "Twilight · Aqua & Lavender",
        "desc": "Inspired by Authly & Nixtio — airy icy-mint fused with calm lavender geometry.",
        "swatch": ["#0E0D17", "#2DD4BF", "#A78BFA", "#F5F3FA"],
        "dark": {
            "bg": "#0E0D17",
            "glow_1": "rgba(167, 139, 250, 0.18)",
            "glow_2": "rgba(45, 212, 191, 0.13)",
            "surface_1": "#151423",
            "surface_2": "#1D1B2E",
            "surface_3": "#27243D",
            "border": "rgba(255, 255, 255, 0.09)",
            "border_accent": "rgba(167, 139, 250, 0.35)",
            "accent": "#2DD4BF",
            "accent_bright": "#5EEAD4",
            "accent_soft": "rgba(167, 139, 250, 0.16)",
            "accent_ink": "#042F2E",
            "warn": "#FB7185",
            "warn_soft": "rgba(251, 113, 133, 0.15)",
            "warn_text": "#FFE4E6",
            "ok_soft": "rgba(45, 212, 191, 0.16)",
            "ok_text": "#CCFBF1",
            "text": "#F5F3FF",
            "text_sec": "#C4BEDB",
            "text_muted": "#8F88AD",
            "header_bg": "rgba(14, 13, 23, 0.78)",
            "orb": "radial-gradient(circle at 32% 28%, #CCFBF1 0%, #2DD4BF 38%, #7C3AED 80%, #2E1065 100%)",
            "orb_glow": "rgba(45, 212, 191, 0.48)",
            "mermaid_mode": "dark",
            "mermaid_bg": "#11101C",
            "mermaid_node": "#1F1B36",
        },
        "light": {
            "bg": "#F5F3FA",
            "glow_1": "rgba(124, 58, 237, 0.13)",
            "glow_2": "rgba(13, 148, 136, 0.13)",
            "surface_1": "#FFFFFF",
            "surface_2": "#EEEAF7",
            "surface_3": "#E3DDF1",
            "border": "rgba(46, 16, 101, 0.10)",
            "border_accent": "rgba(124, 58, 237, 0.28)",
            "accent": "#0D9488",
            "accent_bright": "#7C3AED",
            "accent_soft": "#EDE9FE",
            "accent_ink": "#FFFFFF",
            "warn": "#BE123C",
            "warn_soft": "#FFF1F2",
            "warn_text": "#881337",
            "ok_soft": "#CCFBF1",
            "ok_text": "#115E59",
            "text": "#1A152E",
            "text_sec": "#473E66",
            "text_muted": "#6D638E",
            "header_bg": "rgba(245, 243, 250, 0.84)",
            "orb": "radial-gradient(circle at 32% 28%, #CCFBF1 0%, #5EEAD4 36%, #8B5CF6 82%)",
            "orb_glow": "rgba(124, 58, 237, 0.36)",
            "mermaid_mode": "light",
            "mermaid_bg": "#FAF9FD",
            "mermaid_node": "#EDE9FE",
        },
    },
}


def get_theme_tokens(theme_id: str = "emerald", mode: str = "dark") -> dict:
    theme = THEMES.get(theme_id, THEMES["emerald"])
    mode_key = "light" if mode == "light" else "dark"
    return theme[mode_key]


def build_logo_svg(accent: str, accent_bright: str, size: int = 38) -> str:
    return f"""<svg width="{size}" height="{size}" viewBox="0 0 40 40" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true" style="flex-shrink:0;display:block;">
  <rect width="40" height="40" rx="12" fill="#0F1714" stroke="{accent_bright}" stroke-opacity="0.45" stroke-width="1.2"/>
  <circle cx="20" cy="20" r="10" fill="{accent}" fill-opacity="0.22"/>
  <path d="M20 10L29 26.5H11L20 10Z" stroke="#F8FAFC" stroke-width="1.8" stroke-linejoin="round"/>
  <path d="M13.5 21L26.5 16.5" stroke="{accent_bright}" stroke-width="2" stroke-linecap="round"/>
  <circle cx="20" cy="10" r="2.4" fill="{accent_bright}"/>
  <circle cx="11" cy="26.5" r="2.2" fill="#F8FAFC"/>
  <circle cx="29" cy="26.5" r="2.2" fill="{accent}"/>
</svg>"""


def inject_custom_css(theme_id: str = "emerald", mode: str = "dark") -> None:
    t = get_theme_tokens(theme_id, mode)
    st.markdown(
        f"""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=Source+Code+Pro:wght@500;600&display=swap');

        :root {{
            --bg-canvas: {t["bg"]};
            --surface-1: {t["surface_1"]};
            --surface-2: {t["surface_2"]};
            --surface-3: {t["surface_3"]};
            --border-subtle: {t["border"]};
            --border-accent: {t["border_accent"]};
            --accent: {t["accent"]};
            --accent-bright: {t["accent_bright"]};
            --accent-soft: {t["accent_soft"]};
            --accent-ink: {t["accent_ink"]};
            --warn: {t["warn"]};
            --warn-soft: {t["warn_soft"]};
            --warn-text: {t["warn_text"]};
            --ok-soft: {t["ok_soft"]};
            --ok-text: {t["ok_text"]};
            --text-primary: {t["text"]};
            --text-secondary: {t["text_sec"]};
            --text-muted: {t["text_muted"]};
            --radius-xl: 22px;
            --radius-lg: 16px;
            --radius-md: 12px;
            --radius-pill: 9999px;
        }}

        /* Smooth animations & transitions */
        @keyframes vcdFadeUp {{
            from {{ opacity: 0; transform: translateY(10px); }}
            to   {{ opacity: 1; transform: translateY(0); }}
        }}
        @keyframes vcdOrbFloat {{
            0%, 100% {{ transform: translateY(0px) scale(1); }}
            50%      {{ transform: translateY(-6px) scale(1.03); }}
        }}
        @keyframes vcdPulseDot {{
            0%, 100% {{ transform: scale(1); opacity: 1; }}
            50%      {{ transform: scale(1.35); opacity: 0.6; }}
        }}
        @keyframes vcdRingSpin {{
            from {{ transform: rotate(0deg); }}
            to   {{ transform: rotate(360deg); }}
        }}
        @media (prefers-reduced-motion: reduce) {{
            *, *::before, *::after {{
                animation-duration: 0.01ms !important;
                animation-iteration-count: 1 !important;
                transition-duration: 0.01ms !important;
            }}
        }}

        /* Safe font application (preserves Streamlit's Material icon font) */
        html, body, .stApp, .stMarkdown, .stText, p, li, label, input, textarea, button, h1, h2, h3, h4 {{
            font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
        }}
        code, pre, [data-testid="stCode"] code {{
            font-family: 'Source Code Pro', monospace !important;
        }}

        .stApp {{
            background:
                radial-gradient(ellipse 65% 42% at 50% 0%, {t["glow_1"]}, transparent 62%),
                radial-gradient(ellipse 42% 32% at 10% 14%, {t["glow_2"]}, transparent 60%),
                radial-gradient(ellipse 42% 32% at 90% 18%, {t["glow_2"]}, transparent 60%),
                var(--bg-canvas) !important;
            color: var(--text-primary) !important;
            transition: background 280ms ease, color 220ms ease;
        }}

        header[data-testid="stHeader"] {{
            background: {t["header_bg"]} !important;
            backdrop-filter: blur(10px);
            -webkit-backdrop-filter: blur(10px);
        }}
        #MainMenu, footer {{ visibility: hidden; }}

        .block-container {{
            max-width: 1100px !important;
            padding-top: 3.2rem !important;
            padding-bottom: 3.5rem !important;
            padding-left: 1.5rem !important;
            padding-right: 1.5rem !important;
        }}

        /* Explicit readable typography for BOTH Light and Dark modes */
        .stMarkdown p, .stMarkdown li, .stMarkdown span {{
            line-height: 1.6 !important;
            color: var(--text-primary);
        }}
        .stMarkdown h1, .stMarkdown h2, .stMarkdown h3, .stMarkdown h4 {{
            color: var(--text-primary) !important;
            line-height: 1.28 !important;
            letter-spacing: -0.02em;
            margin-top: 0.4rem !important;
            margin-bottom: 0.5rem !important;
        }}
        [data-testid="stCaptionContainer"] p,
        .stCaption {{
            color: var(--text-muted) !important;
            line-height: 1.45 !important;
        }}
        hr {{
            border-color: var(--border-subtle) !important;
            margin: 1.25rem 0 !important;
        }}

        /* Sidebar */
        section[data-testid="stSidebar"] {{
            background: var(--surface-1) !important;
            border-right: 1px solid var(--border-subtle) !important;
        }}

        /* Brand Header */
        .sl-brand-row {{
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 12px;
            padding: 0.35rem 0 0.8rem 0;
            border-bottom: 1px solid var(--border-subtle);
            margin-bottom: 0.9rem;
            flex-wrap: wrap;
            animation: vcdFadeUp 360ms cubic-bezier(0.2, 0, 0, 1);
        }}
        .sl-brand-left {{
            display: flex;
            align-items: center;
            gap: 12px;
        }}
        .sl-wordmark {{
            font-size: 1.06rem;
            font-weight: 800;
            letter-spacing: -0.02em;
            color: var(--text-primary);
            line-height: 1.2;
        }}
        .sl-subword {{
            font-size: 0.74rem;
            font-weight: 600;
            color: var(--accent-bright);
            display: flex;
            align-items: center;
            gap: 6px;
            margin-top: 2px;
        }}
        .sl-dot {{
            width: 7px;
            height: 7px;
            border-radius: 50%;
            background: var(--accent-bright);
            box-shadow: 0 0 8px var(--accent-bright);
            display: inline-block;
            animation: vcdPulseDot 2.2s ease-in-out infinite;
        }}
        .sl-streak-pill {{
            display: inline-flex;
            align-items: center;
            gap: 7px;
            background: var(--accent-soft);
            border: 1px solid var(--border-accent);
            color: var(--accent-bright);
            border-radius: var(--radius-pill);
            padding: 0.38rem 0.95rem;
            font-size: 0.78rem;
            font-weight: 700;
            white-space: nowrap;
            font-variant-numeric: tabular-nums;
        }}

        /* Animated Glowing Orb Hero */
        .sl-hero {{
            text-align: center;
            padding: 1.1rem 0.5rem 1.25rem 0.5rem;
            max-width: 720px;
            margin: 0 auto;
            animation: vcdFadeUp 420ms cubic-bezier(0.2, 0, 0, 1);
        }}
        .sl-orb-wrap {{
            display: flex;
            justify-content: center;
            margin-bottom: 1.1rem;
        }}
        .sl-orb {{
            width: 70px;
            height: 70px;
            border-radius: 50%;
            background: {t["orb"]};
            box-shadow:
                0 0 38px {t["orb_glow"]},
                0 0 80px {t["glow_1"]},
                inset 0 -6px 14px rgba(0, 0, 0, 0.22);
            position: relative;
            animation: vcdOrbFloat 4.8s ease-in-out infinite;
        }}
        .sl-orb::after {{
            content: "";
            position: absolute;
            inset: -11px;
            border-radius: 50%;
            border: 1.5px dashed var(--border-accent);
            animation: vcdRingSpin 22s linear infinite;
        }}
        .sl-eyebrow {{
            font-size: 0.74rem;
            font-weight: 700;
            letter-spacing: 0.14em;
            text-transform: uppercase;
            color: var(--accent-bright);
            margin-bottom: 0.45rem;
        }}
        .sl-hero-title {{
            font-size: clamp(1.75rem, 4.2vw, 2.75rem);
            font-weight: 800;
            line-height: 1.16;
            letter-spacing: -0.03em;
            color: var(--text-primary);
            margin: 0;
        }}
        .sl-hero-sub {{
            font-size: 0.96rem;
            line-height: 1.55;
            color: var(--text-secondary);
            margin: 0.6rem auto 0 auto;
            max-width: 560px;
        }}

        /* Elevated Containers */
        div[data-testid="stVerticalBlockBorderWrapper"] {{
            background: var(--surface-1) !important;
            border: 1px solid var(--border-subtle) !important;
            border-radius: var(--radius-xl) !important;
            padding: 1.15rem 1.25rem !important;
            margin-bottom: 0.9rem !important;
            transition: border-color 180ms ease, background 240ms ease, box-shadow 180ms ease;
            animation: vcdFadeUp 360ms cubic-bezier(0.2, 0, 0, 1);
        }}
        div[data-testid="stVerticalBlockBorderWrapper"]:hover {{
            border-color: var(--border-accent) !important;
        }}

        /* KPI Grid */
        .sl-kpi-grid {{
            display: grid;
            grid-template-columns: repeat(4, minmax(0, 1fr));
            gap: 12px;
            margin: 0.85rem 0 1.25rem 0;
            animation: vcdFadeUp 380ms cubic-bezier(0.2, 0, 0, 1);
        }}
        .sl-kpi {{
            background: var(--surface-1);
            border: 1px solid var(--border-subtle);
            border-radius: var(--radius-lg);
            padding: 0.95rem 1.05rem;
            transition: transform 180ms ease, border-color 180ms ease;
        }}
        .sl-kpi:hover {{
            transform: translateY(-3px);
            border-color: var(--border-accent);
        }}
        .sl-kpi-label {{
            font-size: 0.72rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.06em;
            color: var(--text-muted);
            margin-bottom: 0.35rem;
        }}
        .sl-kpi-val {{
            font-size: 1.5rem;
            font-weight: 800;
            color: var(--text-primary);
            line-height: 1.15;
            font-variant-numeric: tabular-nums;
        }}
        .sl-kpi-accent {{
            font-size: 0.75rem;
            font-weight: 600;
            color: var(--accent-bright);
            margin-top: 0.3rem;
        }}

        /* Content Cards */
        .sl-card {{
            background: var(--surface-1);
            border: 1px solid var(--border-subtle);
            border-radius: var(--radius-lg);
            padding: 1.15rem 1.25rem;
            margin-bottom: 0.85rem;
            animation: vcdFadeUp 340ms cubic-bezier(0.2, 0, 0, 1);
            transition: transform 180ms ease, border-color 180ms ease;
        }}
        .sl-card:hover {{
            border-color: var(--border-accent);
        }}
        .sl-card.accent {{
            background: linear-gradient(135deg, var(--accent-soft), var(--surface-1));
            border-color: var(--border-accent);
        }}
        .sl-card.warn {{
            background: var(--warn-soft);
            border-color: var(--warn);
        }}
        .sl-card-kicker {{
            font-size: 0.72rem;
            font-weight: 800;
            letter-spacing: 0.08em;
            text-transform: uppercase;
            color: var(--accent-bright);
            margin-bottom: 0.35rem;
        }}
        .sl-card.warn .sl-card-kicker {{ color: var(--warn); }}
        .sl-card-title {{
            font-size: 1.08rem;
            font-weight: 800;
            color: var(--text-primary);
            line-height: 1.3;
            margin: 0 0 0.35rem 0;
        }}
        .sl-card-body {{
            font-size: 0.96rem;
            line-height: 1.6;
            color: var(--text-primary);
            margin: 0;
        }}
        .sl-card.warn .sl-card-body {{ color: var(--warn-text); }}

        /* Theme Preview Card */
        .sl-theme-card {{
            background: var(--surface-2);
            border: 1px solid var(--border-subtle);
            border-radius: var(--radius-lg);
            padding: 1rem 1.05rem 0.85rem 1.05rem;
            margin-bottom: 0.65rem;
            transition: transform 180ms ease, border-color 180ms ease;
        }}
        .sl-theme-card.active {{
            border: 1.8px solid var(--accent);
            box-shadow: 0 0 0 3px var(--accent-soft);
        }}
        .sl-theme-card:hover {{
            transform: translateY(-2px);
            border-color: var(--accent-bright);
        }}
        .sl-swatches {{
            display: flex;
            gap: 6px;
            margin-bottom: 0.6rem;
        }}
        .sl-swatch {{
            width: 24px;
            height: 24px;
            border-radius: 50%;
            border: 1px solid rgba(128, 128, 128, 0.32);
        }}

        /* Chips */
        .sl-chips {{
            display: flex;
            flex-wrap: wrap;
            gap: 8px;
            margin: 0.4rem 0 0.9rem 0;
        }}
        .sl-chip {{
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
        }}
        .sl-chip.accent {{
            background: var(--accent-soft);
            border-color: var(--border-accent);
            color: var(--accent-bright);
        }}
        .sl-chip.warn {{
            background: var(--warn-soft);
            border-color: var(--warn);
            color: var(--warn-text);
        }}

        /* Buttons */
        .stButton > button,
        .stDownloadButton > button {{
            border-radius: var(--radius-pill) !important;
            font-weight: 700 !important;
            font-size: 0.85rem !important;
            line-height: 1.25 !important;
            min-height: 2.55rem !important;
            border: 1px solid var(--border-subtle) !important;
            background: var(--surface-2) !important;
            color: var(--text-primary) !important;
            transition: transform 150ms cubic-bezier(0.2, 0, 0, 1), background 160ms ease, border-color 160ms ease, box-shadow 160ms ease !important;
        }}
        .stButton > button:hover,
        .stDownloadButton > button:hover {{
            border-color: var(--accent-bright) !important;
            background: var(--surface-3) !important;
            color: var(--text-primary) !important;
            transform: translateY(-2px);
        }}
        .stButton > button:active,
        .stDownloadButton > button:active {{
            transform: translateY(0px) scale(0.98);
        }}
        .stButton > button[kind="primary"] {{
            background: var(--accent) !important;
            color: var(--accent-ink) !important;
            border-color: var(--accent) !important;
            box-shadow: 0 6px 20px -4px {t["orb_glow"]} !important;
        }}
        .stButton > button[kind="primary"]:hover {{
            background: var(--accent-bright) !important;
            border-color: var(--accent-bright) !important;
            color: var(--accent-ink) !important;
        }}

        /* Inputs, Selects, Uploader & Expander stabilized for BOTH Dark & Light */
        .stTextArea textarea,
        .stTextInput input,
        .stSelectbox div[data-baseweb="select"] > div {{
            background: var(--surface-2) !important;
            border: 1px solid var(--border-subtle) !important;
            border-radius: var(--radius-md) !important;
            color: var(--text-primary) !important;
            transition: border-color 160ms ease, box-shadow 160ms ease;
        }}
        .stTextArea textarea:focus,
        .stTextInput input:focus {{
            border-color: var(--accent) !important;
            box-shadow: 0 0 0 3px var(--accent-soft) !important;
        }}
        .stTextArea label, .stTextInput label, .stSelectbox label, .stFileUploader label {{
            color: var(--text-secondary) !important;
            font-weight: 600 !important;
            font-size: 0.82rem !important;
            margin-bottom: 0.25rem !important;
        }}
        [data-testid="stFileUploaderDropzone"] {{
            background: var(--surface-2) !important;
            border: 1.5px dashed var(--border-accent) !important;
            border-radius: var(--radius-lg) !important;
            color: var(--text-primary) !important;
        }}
        [data-testid="stFileUploaderDropzone"] * {{
            color: var(--text-secondary) !important;
        }}
        [data-testid="stExpander"] {{
            background: var(--surface-1) !important;
            border: 1px solid var(--border-subtle) !important;
            border-radius: var(--radius-lg) !important;
            color: var(--text-primary) !important;
        }}
        [data-testid="stExpander"] summary {{
            color: var(--text-primary) !important;
        }}
        div[data-testid="stRadio"] label p {{
            color: var(--text-primary) !important;
            font-size: 0.92rem !important;
            line-height: 1.45 !important;
        }}

        /* Tables */
        [data-testid="stTable"] table {{
            background: var(--surface-1) !important;
            color: var(--text-primary) !important;
            border-radius: var(--radius-md) !important;
            overflow: hidden;
        }}
        [data-testid="stTable"] th {{
            background: var(--surface-2) !important;
            color: var(--accent-bright) !important;
            border-color: var(--border-subtle) !important;
        }}
        [data-testid="stTable"] td {{
            border-color: var(--border-subtle) !important;
            color: var(--text-primary) !important;
        }}

        /* Quiz Feedback */
        .sl-feedback-ok {{
            background: var(--ok-soft);
            border: 1px solid var(--accent);
            border-radius: var(--radius-md);
            padding: 0.8rem 1rem;
            margin-top: 0.55rem;
            color: var(--ok-text);
            font-size: 0.9rem;
            line-height: 1.5;
            animation: vcdFadeUp 260ms ease-out;
        }}
        .sl-feedback-err {{
            background: var(--warn-soft);
            border: 1px solid var(--warn);
            border-radius: var(--radius-md);
            padding: 0.8rem 1rem;
            margin-top: 0.55rem;
            color: var(--warn-text);
            font-size: 0.9rem;
            line-height: 1.5;
            animation: vcdFadeUp 260ms ease-out;
        }}

        /* Flashcard */
        .sl-flashcard {{
            background: var(--surface-1);
            border: 1px solid var(--border-subtle);
            border-radius: var(--radius-lg);
            padding: 1.05rem 1.15rem;
            margin-bottom: 0.7rem;
            transition: transform 180ms ease, border-color 180ms ease;
            animation: vcdFadeUp 340ms ease-out;
        }}
        .sl-flashcard:hover {{
            transform: translateY(-3px);
            border-color: var(--border-accent);
        }}
        .sl-fc-front {{
            font-weight: 800;
            font-size: 0.98rem;
            color: var(--accent-bright);
            margin-bottom: 0.35rem;
            line-height: 1.3;
        }}
        .sl-fc-back {{
            font-size: 0.89rem;
            color: var(--text-secondary);
            line-height: 1.55;
        }}

        /* ChatGPT-style User Prompt Bubble */
        .sl-chat-user {
            background: var(--surface-2);
            border: 1px solid var(--border-subtle);
            border-radius: 18px 18px 4px 18px;
            padding: 0.85rem 1.15rem;
            margin: 0.4rem 0 0.9rem auto;
            max-width: 82%;
            color: var(--text-primary);
            font-size: 0.95rem;
            line-height: 1.5;
            animation: vcdFadeUp 260ms ease-out;
        }
        .sl-chat-user-meta {
            font-size: 0.72rem;
            font-weight: 700;
            color: var(--accent-bright);
            margin-bottom: 3px;
        }

        /* Mobile Optimization */
        @media (max-width: 768px) {{
            .block-container {{
                padding-top: 3rem !important;
                padding-left: 0.85rem !important;
                padding-right: 0.85rem !important;
                padding-bottom: 3rem !important;
            }}
            .sl-hero {{ padding: 0.65rem 0.25rem 0.9rem 0.25rem; }}
            .sl-orb {{ width: 58px; height: 58px; }}
            .sl-kpi-grid {{
                grid-template-columns: repeat(2, minmax(0, 1fr));
                gap: 9px;
            }}
            .sl-kpi {{ padding: 0.8rem 0.85rem; }}
            .sl-kpi-val {{ font-size: 1.25rem; }}
            div[data-testid="stVerticalBlockBorderWrapper"] {{
                padding: 0.9rem 0.9rem !important;
            }}
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_brand_header(status_label: str, analyzed_count: int, theme_id: str, mode: str) -> None:
    t = get_theme_tokens(theme_id, mode)
    logo = build_logo_svg(t["accent"], t["accent_bright"], size=38)
    theme_name = THEMES.get(theme_id, THEMES["emerald"])["name"]
    mode_tag = "Dark" if mode == "dark" else "Light"
    streak_txt = f"{analyzed_count} session{'s' if analyzed_count != 1 else ''}"
    st.markdown(
        f"""
        <div class="sl-brand-row">
            <div class="sl-brand-left">
                {logo}
                <div>
                    <div class="sl-wordmark">Visual Concept Deconstructor</div>
                    <div class="sl-subword"><span class="sl-dot"></span><span>{html.escape(status_label)} · {html.escape(theme_name)} ({mode_tag})</span></div>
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
            <p class="sl-hero-sub">Ask a question, upload a textbook photo, or drop a PDF (up to 200 MB) — get a tailored explanation, interactive diagram, analogy, quiz, and flashcards.</p>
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
