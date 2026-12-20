"""Multi-language Mermaid sanitization, normalization, validation, fallback, and themed HTML renderer."""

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


def _clean_label(text: str, max_words: int = 7) -> str:
    """Preserve Unicode scripts (Urdu, Arabic, Hindi, CJK, Latin) while stripping Mermaid-breaking symbols."""
    text = re.sub(r"[<>\[\]{}()\"'`#;|\\]", " ", str(text or "")).strip()
    text = re.sub(r"\s+", " ", text)
    words = text.split()
    if len(words) > max_words:
        text = " ".join(words[:max_words])
    return text or "Concept"


def _safe_id(raw: str, fallback: str) -> str:
    """Ensure pure ASCII alphanumeric node IDs so Mermaid never crashes on non-ASCII IDs."""
    cleaned = re.sub(r"[^a-zA-Z0-9_]", "", str(raw or "").strip())
    if not cleaned or cleaned[0].isdigit():
        cleaned = fallback
    return cleaned[:24]


def _quote_unquoted_labels(code: str) -> str:
    """Force double quotes around unquoted node labels [label] and edge labels |label| for Unicode safety."""
    lines = code.splitlines()
    if not lines:
        return code
    first = lines[0].strip()
    if not (first.startswith("flowchart") or first.startswith("graph")):
        return code

    fixed: list[str] = [lines[0]]
    for line in lines[1:]:
        # Quote [label] when not already quoted ["label"]
        def _repl_bracket(m: re.Match) -> str:
            inner = _clean_label(m.group(1), max_words=8)
            return f'["{inner}"]'

        line = re.sub(r'\[([^"\[\]]+)\]', _repl_bracket, line)

        # Quote |edge label| when not already quoted |"edge label"|
        def _repl_pipe(m: re.Match) -> str:
            inner = _clean_label(m.group(1), max_words=5)
            return f'|"{inner}"|'

        line = re.sub(r'\|([^"|]+)\|', _repl_pipe, line)
        fixed.append(line)
    return "\n".join(fixed)


def sanitize_mermaid(code: str) -> str:
    """Strip markdown fences, HTML/script payloads, and quote Unicode labels safely."""
    raw = (code or "").strip()
    fence = re.search(r"```(?:mermaid)?\s*([\s\S]*?)```", raw, re.IGNORECASE)
    if fence:
        raw = fence.group(1).strip()
    for pat in DANGEROUS_PATTERNS:
        raw = re.sub(pat, "", raw, flags=re.IGNORECASE | re.DOTALL)
    lines = [ln.rstrip() for ln in raw.splitlines() if ln.strip()]
    cleaned = "\n".join(lines)
    return _quote_unquoted_labels(cleaned)


def validate_mermaid(code: str) -> Tuple[bool, str]:
    """Structural validator ensuring Mermaid never breaks on syntax or non-ASCII node IDs."""
    cleaned = sanitize_mermaid(code)
    if not cleaned:
        return False, "Empty Mermaid code."
    lines = cleaned.splitlines()
    first = lines[0].strip()
    if not any(first.startswith(h) for h in VALID_HEADERS):
        return False, f"Invalid Mermaid header: '{first}'."
    if len(lines) < 2:
        return False, "Diagram has only a header line and no nodes or edges."
    if first.startswith("flowchart") or first.startswith("graph"):
        if "-->" not in cleaned and "---" not in cleaned and "-." not in cleaned:
            return False, "Flowchart/graph is missing edge arrows (-->)."
        for idx, line in enumerate(lines[1:], start=2):
            stripped = line.strip()
            if stripped.startswith("subgraph") or stripped == "end" or stripped.startswith("style") or stripped.startswith("class"):
                continue
            # Reject non-ASCII bare node IDs before brackets/arrows
            first_tok = re.split(r"[\[\(\{\s\-]", stripped, maxsplit=1)[0]
            if first_tok and not re.match(r"^[a-zA-Z0-9_]+$", first_tok):
                return False, f"Non-ASCII node ID '{first_tok}' on line {idx}."
            if line.count("[") != line.count("]"):
                return False, f"Unbalanced square brackets on line {idx}."
    return True, ""


def build_fallback_mermaid(extraction: ExtractionResult) -> str:
    """Deterministic multi-language JSON-to-Mermaid flowchart guaranteed to parse in any language."""
    lines = ["flowchart TD"]
    concepts = extraction.concepts[:15]
    if not concepts:
        topic = _clean_label(extraction.topic, 6)
        lines.append(f'    N1["{topic}"] --> N2["Key Ideas"]')
        return "\n".join(lines)

    id_map: dict[str, str] = {}
    for i, c in enumerate(concepts, start=1):
        sid = _safe_id(c.id, f"N{i}")
        if sid in id_map.values():
            sid = f"N{i}"
        id_map[c.id] = sid
        label = _clean_label(c.label, 6)
        lines.append(f'    {sid}["{label}"]')

    edge_count = 0
    for r in extraction.relationships:
        if r.source in id_map and r.target in id_map and r.source != r.target:
            rel = _clean_label(r.relation, 4)
            lines.append(f'    {id_map[r.source]} -->|"{rel}"| {id_map[r.target]}')
            edge_count += 1
        if edge_count >= 22:
            break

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
    node_bg: str = "#13231C",
    text_color: str = "#F3FAF6",
    edge_bg: str = "#101714",
) -> str:
    """Theme-aligned, multi-language (RTL/Urdu/Arabic/Hindi/CJK/Latin) Mermaid HTML renderer."""
    safe_code = sanitize_mermaid(mermaid_code)
    code_json = json.dumps(safe_code)
    toolbar_bg = edge_bg
    border_col = "rgba(255,255,255,0.12)" if dark_mode else "rgba(15,23,42,0.14)"
    btn_bg = node_bg if dark_mode else "#FFFFFF"
    btn_ink = text_color
    primary_ink = "#042819" if dark_mode else "#FFFFFF"
    muted_ink = "#8FA69B" if dark_mode else "#5C7367"
    dot_col = "rgba(255,255,255,0.08)" if dark_mode else "rgba(15,23,42,0.09)"
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<link rel="preconnect" href="https://fonts.googleapis.com" />
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+Arabic:wght@500;700&family=Noto+Sans+Devanagari:wght@500;700&family=Plus+Jakarta+Sans:wght@500;600;700&display=swap" rel="stylesheet" />
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    height: 100%;
    font-family: 'Plus Jakarta Sans', 'Noto Sans Arabic', 'Noto Sans Devanagari', -apple-system, sans-serif;
    background: {bg};
    color: {text_color};
    overflow: hidden;
  }}
  .frame {{
    height: 100%;
    display: flex;
    flex-direction: column;
    border: 1px solid {border_col};
    border-radius: 16px;
    overflow: hidden;
    background: {bg};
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
    flex-shrink: 0;
  }}
  .btn-group {{ display: flex; gap: 6px; align-items: center; }}
  button {{
    border: 1px solid {border_col};
    background: {btn_bg};
    color: {btn_ink};
    border-radius: 999px;
    padding: 5px 12px;
    font-size: 12px;
    font-weight: 700;
    cursor: pointer;
    transition: all 0.15s ease;
  }}
  button:hover {{ background: {accent}; color: {primary_ink}; border-color: {accent}; }}
  button.primary {{ background: {accent}; color: {primary_ink}; border-color: {accent}; }}
  .viewport {{
    flex: 1;
    width: 100%;
    overflow: auto;
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 18px;
    background:
      radial-gradient({dot_col} 1.2px, transparent 1.2px),
      {bg};
    background-size: 20px 20px;
  }}
  #diagram-wrap {{
    transform-origin: center center;
    transition: transform 0.18s ease;
    display: inline-flex;
    justify-content: center;
    align-items: center;
  }}
  #diagram-wrap svg {{
    max-width: none !important;
    height: auto;
    font-family: 'Plus Jakarta Sans', 'Noto Sans Arabic', 'Noto Sans Devanagari', sans-serif !important;
  }}
  #diagram-wrap svg foreignObject div,
  #diagram-wrap svg text {{
    unicode-bidi: plaintext;
    font-family: 'Plus Jakarta Sans', 'Noto Sans Arabic', 'Noto Sans Devanagari', sans-serif !important;
  }}
  .hint {{
    font-size: 11px;
    color: {muted_ink};
    font-weight: 600;
  }}
  .fallback-flow {{
    display: flex;
    flex-direction: column;
    gap: 8px;
    max-width: 520px;
    width: 100%;
  }}
  .fallback-node {{
    background: {node_bg};
    border: 1.5px solid {accent};
    color: {text_color};
    border-radius: 12px;
    padding: 9px 14px;
    font-size: 13px;
    font-weight: 600;
    text-align: center;
    unicode-bidi: plaintext;
  }}
</style>
</head>
<body>
  <div class="frame">
    <div class="toolbar">
      <div class="btn-group">
        <button onclick="zoom(-0.15)">−</button>
        <button onclick="resetZoom()">100%</button>
        <button onclick="zoom(0.15)">+</button>
      </div>
      <span class="hint">Scroll to pan · Buttons to zoom</span>
      <div class="btn-group">
        <button class="primary" onclick="downloadSvg()">Download SVG</button>
      </div>
    </div>
    <div class="viewport" id="viewport">
      <div id="diagram-wrap">Rendering diagram…</div>
    </div>
  </div>
  <script type="module">
    import mermaid from 'https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.esm.min.mjs';
    const code = {code_json};
    let scale = 1.05;
    const applyScale = () => {{
      document.getElementById('diagram-wrap').style.transform = `scale(${{scale}})`;
    }};
    window.zoom = (delta) => {{
      scale = Math.min(2.4, Math.max(0.45, +(scale + delta).toFixed(2)));
      applyScale();
    }};
    window.resetZoom = () => {{
      scale = 1.0;
      applyScale();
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
      theme: 'base',
      flowchart: {{ htmlLabels: true, curve: 'basis', padding: 14 }},
      themeVariables: {{
        darkMode: {str(dark_mode).lower()},
        background: '{bg}',
        mainBkg: '{node_bg}',
        primaryColor: '{node_bg}',
        primaryTextColor: '{text_color}',
        primaryBorderColor: '{accent}',
        nodeBorder: '{accent}',
        lineColor: '{accent}',
        secondaryColor: '{toolbar_bg}',
        tertiaryColor: '{bg}',
        clusterBkg: '{toolbar_bg}',
        clusterBorder: '{accent}',
        textColor: '{text_color}',
        nodeTextColor: '{text_color}',
        titleColor: '{text_color}',
        edgeLabelBackground: '{edge_bg}',
        actorBkg: '{node_bg}',
        actorBorder: '{accent}',
        actorTextColor: '{text_color}',
        signalColor: '{accent}',
        signalTextColor: '{text_color}',
        fontFamily: 'Plus Jakarta Sans, Noto Sans Arabic, Noto Sans Devanagari, sans-serif',
        fontSize: '14px'
      }}
    }});
    try {{
      const {{ svg }} = await mermaid.render('vcdGraph', code);
      document.getElementById('diagram-wrap').innerHTML = svg;
      applyScale();
    }} catch (err) {{
      // Client-side structured fallback so multi-language diagrams NEVER show a raw error box
      const labels = [...code.matchAll(/"([^"]+)"/g)].map(m => m[1]).slice(0, 8);
      const wrap = document.getElementById('diagram-wrap');
      if (labels.length > 0) {{
        wrap.innerHTML = '<div class="fallback-flow">' +
          labels.map(l => '<div class="fallback-node">' + l.replace(/</g,'&lt;') + '</div>').join('') +
          '</div>';
      }} else {{
        wrap.innerHTML = '<div class="fallback-node">Switch to Edit Mermaid Code to adjust this diagram.</div>';
      }}
    }}
  </script>
</body>
</html>"""
