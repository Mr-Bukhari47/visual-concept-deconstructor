"""Mermaid sanitization, syntax validation, deterministic fallback, and interactive HTML renderer."""

from __future__ import annotations

import json
import re
from typing import Tuple

from src.schemas import ExtractionResult

VALID_HEADERS = (
    "flowchart ",
    "graph ",
    "mindmap",
    "sequenceDiagram",
    "classDiagram",
    "stateDiagram",
    "erDiagram",
)

DANGEROUS_PATTERNS = [
    r"<script.*?</script>",
    r"javascript:",
    r"click\s+\w+\s+.*",
    r"%%\{.*?\}%%",
    r"</?\w+[^>]*>",
]


def _clean_label(text: str, max_words: int = 6) -> str:
    """Escape Mermaid-breaking characters and enforce short, legible labels."""
    text = re.sub(r"[<>\[\]{}()\"'`#;]", " ", str(text or "")).strip()
    text = re.sub(r"\s+", " ", text)
    words = text.split()
    if len(words) > max_words:
        text = " ".join(words[:max_words])
    return text or "Concept"


def _safe_id(raw: str, fallback: str) -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9_]", "_", str(raw or "").strip())
    if not cleaned or cleaned[0].isdigit():
        cleaned = fallback
    return cleaned[:28]


def sanitize_mermaid(code: str) -> str:
    """Strip markdown fences, HTML tags, click directives, and script payloads."""
    raw = (code or "").strip()
    fence = re.search(r"```(?:mermaid)?\s*([\s\S]*?)```", raw, re.IGNORECASE)
    if fence:
        raw = fence.group(1).strip()
    for pat in DANGEROUS_PATTERNS:
        raw = re.sub(pat, "", raw, flags=re.IGNORECASE | re.DOTALL)
    lines = [ln.rstrip() for ln in raw.splitlines() if ln.strip()]
    return "\n".join(lines)


def validate_mermaid(code: str) -> Tuple[bool, str]:
    """Lightweight structural validator so invalid Mermaid never reaches the user."""
    cleaned = sanitize_mermaid(code)
    if not cleaned:
        return False, "Empty Mermaid code."
    lines = cleaned.splitlines()
    first = lines[0].strip()
    if not any(first.startswith(h) for h in VALID_HEADERS):
        return False, f"Invalid Mermaid header: '{first}'. Must start with flowchart, graph, mindmap, or sequenceDiagram."
    if len(lines) < 2:
        return False, "Diagram has only a header line and no nodes or edges."
    if first.startswith("flowchart") or first.startswith("graph"):
        if "-->" not in cleaned and "---" not in cleaned and "-." not in cleaned:
            return False, "Flowchart/graph is missing edge arrows (-->)."
    # Basic bracket balance check per line for non-mindmap diagrams
    if not first.startswith("mindmap"):
        for idx, line in enumerate(lines[1:], start=2):
            if line.count("[") != line.count("]"):
                return False, f"Unbalanced square brackets on line {idx}."
            if line.count("(") != line.count(")"):
                return False, f"Unbalanced parentheses on line {idx}."
    return True, ""


def build_fallback_mermaid(extraction: ExtractionResult) -> str:
    """Deterministic JSON-to-Mermaid flowchart that is guaranteed valid."""
    lines = ["flowchart TD"]
    concepts = extraction.concepts[:15]
    if not concepts:
        topic = _clean_label(extraction.topic, 5)
        lines.append(f'    T["{topic}"] --> K["Key Ideas"]')
        return "\n".join(lines)

    id_map: dict[str, str] = {}
    for i, c in enumerate(concepts, start=1):
        sid = _safe_id(c.id, f"N{i}")
        # Prevent duplicate sanitized IDs
        if sid in id_map.values():
            sid = f"{sid}_{i}"
        id_map[c.id] = sid
        label = _clean_label(c.label, 5)
        lines.append(f'    {sid}["{label}"]')

    edge_count = 0
    for r in extraction.relationships:
        if r.source in id_map and r.target in id_map and r.source != r.target:
            rel = _clean_label(r.relation, 3)
            lines.append(f'    {id_map[r.source]} -->|"{rel}"| {id_map[r.target]}')
            edge_count += 1
        if edge_count >= 22:
            break

    # Guarantee at least one connection chain if relationships didn't match
    if edge_count == 0 and len(concepts) >= 2:
        sids = list(id_map.values())
        for a, b in zip(sids, sids[1:]):
            lines.append(f"    {a} --> {b}")

    return "\n".join(lines)


def render_mermaid_html(
    mermaid_code: str,
    height: int = 440,
    dark_mode: bool = True,
    accent: str = "#34D399",
    bg: str = "#0B120F",
    node_bg: str = "#15251E",
    text_color: str = "#F3FAF6",
) -> str:
    """Interactive zoom/pan/downloadable Mermaid HTML component synced with the active theme."""
    safe_code = sanitize_mermaid(mermaid_code)
    code_json = json.dumps(safe_code)
    toolbar_bg = "#151F1B" if dark_mode else "#F1F5F3"
    border_col = "rgba(255,255,255,0.12)" if dark_mode else "rgba(15,23,42,0.12)"
    btn_bg = "#1C2923" if dark_mode else "#FFFFFF"
    btn_ink = "#F3FAF6" if dark_mode else "#0F172A"
    primary_ink = "#042819" if dark_mode else "#FFFFFF"
    muted_ink = "#8FA69B" if dark_mode else "#64748B"
    mermaid_theme = "dark" if dark_mode else "base"
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    background: {bg};
    color: {text_color};
    overflow: hidden;
  }}
  .toolbar {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
    padding: 8px 12px;
    border-bottom: 1px solid {border_col};
    background: {toolbar_bg};
    flex-wrap: wrap;
  }}
  .btn-group {{ display: flex; gap: 6px; align-items: center; }}
  button {{
    border: 1px solid {border_col};
    background: {btn_bg};
    color: {btn_ink};
    border-radius: 999px;
    padding: 5px 12px;
    font-size: 12px;
    font-weight: 600;
    cursor: pointer;
    transition: all 0.15s ease;
  }}
  button:hover {{ background: {accent}; color: {primary_ink}; border-color: {accent}; }}
  button.primary {{ background: {accent}; color: {primary_ink}; border-color: {accent}; }}
  .viewport {{
    width: 100%;
    height: {height - 50}px;
    overflow: auto;
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 16px;
    background:
      radial-gradient({accent}29 1px, transparent 1px),
      {bg};
    background-size: 20px 20px;
  }}
  #diagram-wrap {{
    transform-origin: top center;
    transition: transform 0.18s ease;
    display: inline-block;
  }}
  #diagram-wrap svg {{
    max-width: none !important;
    height: auto;
  }}
  .hint {{
    font-size: 11px;
    color: {muted_ink};
  }}
  .error-box {{
    padding: 16px;
    border-radius: 14px;
    background: rgba(251,113,133,0.16);
    color: {text_color};
    font-size: 13px;
    max-width: 90%;
  }}
</style>
</head>
<body>
  <div class="toolbar">
    <div class="btn-group">
      <button onclick="zoom(-0.15)">−</button>
      <button onclick="resetZoom()">100%</button>
      <button onclick="zoom(0.15)">+</button>
    </div>
    <span class="hint">Scroll to pan · Tap buttons to zoom</span>
    <div class="btn-group">
      <button class="primary" onclick="downloadSvg()">Download SVG</button>
    </div>
  </div>
  <div class="viewport" id="viewport">
    <div id="diagram-wrap">Rendering diagram…</div>
  </div>
  <script type="module">
    import mermaid from 'https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.esm.min.mjs';
    const code = {code_json};
    let scale = 1;
    window.zoom = (delta) => {{
      scale = Math.min(2.4, Math.max(0.45, +(scale + delta).toFixed(2)));
      document.getElementById('diagram-wrap').style.transform = `scale(${{scale}})`;
    }};
    window.resetZoom = () => {{
      scale = 1;
      document.getElementById('diagram-wrap').style.transform = 'scale(1)';
    }};
    window.downloadSvg = () => {{
      const svg = document.querySelector('#diagram-wrap svg');
      if (!svg) return;
      const serializer = new XMLSerializer();
      const source = serializer.serializeToString(svg);
      const blob = new Blob([source], {{ type: 'image/svg+xml;charset=utf-8' }});
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = 'concept-map.svg';
      a.click();
      URL.revokeObjectURL(url);
    }};
    mermaid.initialize({{
      startOnLoad: false,
      securityLevel: 'strict',
      theme: '{mermaid_theme}',
      themeVariables: {{
        darkMode: {str(dark_mode).lower()},
        background: '{bg}',
        primaryColor: '{node_bg}',
        primaryTextColor: '{text_color}',
        primaryBorderColor: '{accent}',
        lineColor: '{accent}',
        secondaryColor: '{toolbar_bg}',
        tertiaryColor: '{bg}',
        nodeTextColor: '{text_color}',
        edgeLabelBackground: '{toolbar_bg}',
        fontFamily: 'Plus Jakarta Sans, -apple-system, BlinkMacSystemFont, sans-serif',
        fontSize: '14px'
      }}
    }});
    try {{
      const {{ svg }} = await mermaid.render('vcdGraph', code);
      document.getElementById('diagram-wrap').innerHTML = svg;
    }} catch (err) {{
      document.getElementById('diagram-wrap').innerHTML =
        '<div class="error-box">Diagram preview unavailable right now. Switch to the Mermaid code tab to copy or adjust it.</div>';
    }}
  </script>
</body>
</html>"""
