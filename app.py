"""Visual Concept Deconstructor — ChatGPT-style AI Study App with Multi-Model Auto-Switch & Hybrid RAG."""

from __future__ import annotations

import importlib
import inspect
import uuid
import streamlit as st
import streamlit.components.v1 as components

from src.config import (
    ALLOWED_IMAGE_TYPES,
    ANALOGY_STYLES,
    AUTO_OPTION,
    LANGUAGES,
    SAMPLE_PASSAGES,
    STUDY_LEVELS,
    SUBJECTS,
)
from src import ingest as _ingest
from src import llm_client as _llm_client
from src import mermaid_utils as _mermaid_utils
from src import pipeline as _pipeline
from src import rag as _rag
from src import schemas as _schemas
from src import ui as _ui

# Reload any cached module on Streamlit Cloud if its signature/attributes are stale
if not hasattr(_schemas, "RagCitation"):
    _schemas = importlib.reload(_schemas)
if not hasattr(_ingest.IngestedInput, "full_text"):
    _ingest = importlib.reload(_ingest)
if not hasattr(_llm_client, "list_all_selectable_models") or "task_hint" not in inspect.signature(_llm_client.MultiModelClient.call_json).parameters:
    _llm_client = importlib.reload(_llm_client)
if not hasattr(_rag, "SessionRAGIndex"):
    _rag = importlib.reload(_rag)
if "rag_index" not in inspect.signature(_pipeline.run_full_pipeline).parameters:
    _pipeline = importlib.reload(_pipeline)
if not hasattr(_ui, "THEMES"):
    _ui = importlib.reload(_ui)

MultiModelClient = _llm_client.MultiModelClient
get_all_provider_keys = _llm_client.get_all_provider_keys
list_all_selectable_models = _llm_client.list_all_selectable_models
discover_free_models = _llm_client.discover_free_models

process_image_bytes = _ingest.process_image_bytes
process_pdf_bytes = _ingest.process_pdf_bytes
validate_text_input = _ingest.validate_text_input

render_mermaid_html = _mermaid_utils.render_mermaid_html
sanitize_mermaid = _mermaid_utils.sanitize_mermaid
validate_mermaid = _mermaid_utils.validate_mermaid

build_demo_study_pack = _pipeline.build_demo_study_pack
export_study_sheet_md = _pipeline.export_study_sheet_md
regenerate_component = _pipeline.regenerate_component
run_full_pipeline = _pipeline.run_full_pipeline

SessionRAGIndex = _rag.SessionRAGIndex

THEMES = _ui.THEMES
build_logo_svg = _ui.build_logo_svg
get_theme_tokens = _ui.get_theme_tokens
inject_custom_css = _ui.inject_custom_css
render_brand_header = _ui.render_brand_header
render_chips = _ui.render_chips
render_hero = _ui.render_hero
render_kpi_row = _ui.render_kpi_row

from src.schemas import ConceptItem, StudyPack

st.set_page_config(
    page_title="Visual Concept Deconstructor",
    page_icon="assets/logo.svg",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- Session State Initialization ---
if "chats" not in st.session_state:
    st.session_state.chats = {}  # chat_id -> {"title": str, "packs": list[StudyPack]}
if "current_chat_id" not in st.session_state:
    st.session_state.current_chat_id = None
if "rag_index" not in st.session_state:
    st.session_state.rag_index = SessionRAGIndex()

defaults = {
    "analyzed_count": 0,
    "quiz_answers": {},
    "feedback_log": [],
    "active_view": "chat",           # "chat" | "themes"
    "pack_section": "Explanation",    # "Explanation" | "Diagram" | "Analogy" | "Quiz" | "Flashcards"
    "preferred_model": "auto",
    "language": AUTO_OPTION,
    "level": AUTO_OPTION,
    "subject": AUTO_OPTION,
    "analogy_style": AUTO_OPTION,
    "theme_id": "emerald",
    "color_mode": "dark",
    "composer_draft": "",
    "show_sidebar_attach": False,
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v

inject_custom_css(theme_id=st.session_state.theme_id, mode=st.session_state.color_mode)
tokens = get_theme_tokens(st.session_state.theme_id, st.session_state.color_mode)

# Read ONLY integrated server-side API keys (NO user API-key input bar!)
provider_keys = get_all_provider_keys()
model_options = list_all_selectable_models(provider_keys)
model_values = [v for v, _ in model_options]
model_labels = dict(model_options)
if st.session_state.preferred_model not in model_values:
    st.session_state.preferred_model = "auto"

rag_index: SessionRAGIndex = st.session_state.rag_index


def _save_pack_to_chat(pack: StudyPack) -> None:
    cid = st.session_state.current_chat_id
    if not cid or cid not in st.session_state.chats:
        cid = uuid.uuid4().hex[:8]
        st.session_state.chats[cid] = {
            "title": pack.extraction.topic[:42],
            "subject": pack.extraction.detected_subject,
            "packs": [],
        }
        st.session_state.current_chat_id = cid
    st.session_state.chats[cid]["packs"].append(pack)
    st.session_state.analyzed_count += 1


def _current_chat_packs() -> list[StudyPack]:
    cid = st.session_state.current_chat_id
    if cid and cid in st.session_state.chats:
        return st.session_state.chats[cid]["packs"]
    return []


def _render_feedback_bar(section: str, pack_id: str) -> None:
    c1, c2, _ = st.columns([1, 1.15, 2.85])
    if c1.button("👍 Helpful", key=f"up_{pack_id}_{section}", use_container_width=True):
        st.session_state.feedback_log.append({"request_id": pack_id, "section": section, "vote": "up"})
        st.toast("Thanks! Marked helpful.")
    if c2.button("👎 Needs work", key=f"dn_{pack_id}_{section}", use_container_width=True):
        st.session_state.feedback_log.append({"request_id": pack_id, "section": section, "vote": "down"})
        st.toast("Feedback recorded!")


def _trigger_regen(pack_idx: int, component: str, simplify: bool = False) -> None:
    packs = _current_chat_packs()
    if pack_idx >= len(packs):
        return
    if not provider_keys:
        st.warning("No integrated API keys found in Streamlit Secrets.")
        return
    current = packs[pack_idx]
    with st.spinner(f"Regenerating {component}…"):
        try:
            client = MultiModelClient(
                preferred_model=st.session_state.preferred_model,
                extra_keys=provider_keys,
            )
            updated = regenerate_component(
                client=client,
                pack=current,
                component=component,
                language=st.session_state.language,
                level=st.session_state.level,
                analogy_style=st.session_state.analogy_style,
                simplify=simplify,
            )
            packs[pack_idx] = updated
            if component == "quiz":
                for q_i in range(3):
                    st.session_state.quiz_answers.pop(f"{current.request_id}_{q_i}", None)
            st.rerun()
        except Exception as exc:
            st.error(f"Regeneration failed: {exc}")


# =====================================================================
# CHATGPT-STYLE SIDEBAR (New Chat, + Quick Upload to RAG, Chat History, Models, Themes)
# =====================================================================
with st.sidebar:
    logo_svg = build_logo_svg(tokens["accent"], tokens["accent_bright"], size=34)
    st.markdown(
        f"""
        <div style="display:flex;align-items:center;gap:10px;margin-bottom:0.85rem;">
            {logo_svg}
            <div>
                <div style="font-weight:800;font-size:0.98rem;line-height:1.15;color:var(--text-primary);">Deconstruct AI</div>
                <div style="font-size:0.72rem;color:var(--accent-bright);font-weight:600;">Study Workspace · RAG</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    sb1, sb2 = st.columns([2.2, 1])
    if sb1.button("＋ New Chat", type="primary", use_container_width=True, key="sb_new_chat"):
        st.session_state.current_chat_id = None
        st.session_state.active_view = "chat"
        st.rerun()
    if sb2.button("＋ RAG", use_container_width=True, key="sb_toggle_rag", help="Add PDF or notes to Knowledge Base"):
        st.session_state.show_sidebar_attach = not st.session_state.show_sidebar_attach

    # Sidebar '+' Knowledge Base Uploader
    if st.session_state.show_sidebar_attach:
        with st.container(border=True):
            st.caption("Index a PDF (up to 200 MB) into RAG Knowledge Base")
            rag_pdf = st.file_uploader(
                "Add PDF to RAG",
                type=["pdf"],
                key="sb_rag_pdf",
                label_visibility="collapsed",
            )
            if rag_pdf is not None:
                res = process_pdf_bytes(rag_pdf.getvalue(), filename=rag_pdf.name)
                if res.error:
                    st.error(res.error)
                else:
                    if rag_pdf.name not in rag_index.sources:
                        count = rag_index.add_document(res.full_text or res.text, source_name=rag_pdf.name)
                        st.success(f"Indexed {count} chunks from {rag_pdf.name}!")
                    else:
                        st.info(f"{rag_pdf.name} is already indexed.")

    # Chat History List (newest first)
    st.markdown("---")
    st.caption("RECENT CHATS")
    if not st.session_state.chats:
        st.caption("No chats yet. Start a deconstruction or try the instant demo!")
    else:
        for cid in reversed(list(st.session_state.chats.keys())):
            chat_info = st.session_state.chats[cid]
            is_cur = cid == st.session_state.current_chat_id and st.session_state.active_view == "chat"
            label = f"{'▸ ' if is_cur else ''}{chat_info['title']}"
            if st.button(
                label,
                type="primary" if is_cur else "secondary",
                use_container_width=True,
                key=f"chat_btn_{cid}",
            ):
                st.session_state.current_chat_id = cid
                st.session_state.active_view = "chat"
                st.rerun()

    # RAG Knowledge Base Status
    st.markdown("---")
    st.caption(f"KNOWLEDGE BASE (RAG) · {len(rag_index.chunks)} chunks")
    if rag_index.sources:
        for src_name, cnt in rag_index.sources.items():
            st.caption(f"• {src_name} ({cnt})")
        if st.button("Clear RAG Index", use_container_width=True, key="clear_rag"):
            rag_index.clear()
            st.rerun()
    else:
        st.caption("Upload any PDF or passage to enable cited RAG answers.")

    # Model Selector + Integrated Providers Status (NO API Key Input Bar!)
    st.markdown("---")
    st.caption("AI MODEL")
    cur_idx = (
        model_values.index(st.session_state.preferred_model)
        if st.session_state.preferred_model in model_values
        else 0
    )
    st.session_state.preferred_model = st.selectbox(
        "Select Model",
        options=model_values,
        format_func=lambda v: model_labels.get(v, v),
        index=cur_idx,
        key="sb_model_select",
        label_visibility="collapsed",
    )

    if provider_keys:
        integrated = " · ".join(f"{p.title()} ✓" for p in provider_keys.keys())
        st.caption(f"Integrated: **{integrated}**")
    else:
        st.caption("No server keys detected in Secrets (Demo mode active).")

    # Theme & Mode Controls
    st.markdown("---")
    th1, th2 = st.columns(2)
    if th1.button(
        "🎨 Themes",
        type="primary" if st.session_state.active_view == "themes" else "secondary",
        use_container_width=True,
        key="sb_themes",
    ):
        st.session_state.active_view = "themes"
        st.rerun()

    mode_lbl = "☀️ Light" if st.session_state.color_mode == "dark" else "🌙 Dark"
    if th2.button(mode_lbl, use_container_width=True, key="sb_mode"):
        st.session_state.color_mode = "light" if st.session_state.color_mode == "dark" else "dark"
        st.rerun()


# =====================================================================
# TOP BAR
# =====================================================================
active_model_display = model_labels.get(st.session_state.preferred_model, "Auto (Smart Switch)")
if provider_keys:
    prov_summary = " + ".join(p.title() for p in provider_keys.keys())
    status_label = f"{prov_summary} Integrated · {active_model_display}"
else:
    status_label = "Demo Mode · Integrated Keys Ready"

render_brand_header(
    status_label=status_label,
    analyzed_count=st.session_state.analyzed_count,
    theme_id=st.session_state.theme_id,
    mode=st.session_state.color_mode,
)


# =====================================================================
# VIEW A: THEMES CUSTOMIZER
# =====================================================================
if st.session_state.active_view == "themes":
    top_l, top_r = st.columns([3, 1])
    top_l.markdown("### 🎨 Customize Your Theme")
    if top_r.button("← Back to Chat", use_container_width=True, key="back_to_chat"):
        st.session_state.active_view = "chat"
        st.rerun()

    st.caption("Choose from 4 signature themes inspired by your design references — stabilized in both **Dark** and **Light** modes.")

    with st.container(border=True):
        m1, m2 = st.columns(2)
        if m1.button(
            "🌙 Dark Mode",
            type="primary" if st.session_state.color_mode == "dark" else "secondary",
            use_container_width=True,
            key="pick_dark",
        ):
            st.session_state.color_mode = "dark"
            st.rerun()
        if m2.button(
            "☀️ Light Mode",
            type="primary" if st.session_state.color_mode == "light" else "secondary",
            use_container_width=True,
            key="pick_light",
        ):
            st.session_state.color_mode = "light"
            st.rerun()

    t_cols = st.columns(2)
    for idx, (tid, tinfo) in enumerate(THEMES.items()):
        is_active = st.session_state.theme_id == tid
        swatches_html = "".join(
            f'<span class="sl-swatch" style="background:{c};"></span>' for c in tinfo["swatch"]
        )
        with t_cols[idx % 2]:
            st.markdown(
                f"""
                <div class="sl-theme-card {'active' if is_active else ''}">
                    <div class="sl-swatches">{swatches_html}</div>
                    <div class="sl-card-kicker">{tinfo['tag']}</div>
                    <div class="sl-card-title">{tinfo['name']}</div>
                    <p style="font-size:0.86rem; color:var(--text-secondary); margin:0; line-height:1.45;">{tinfo['desc']}</p>
                </div>
                """,
                unsafe_allow_html=True,
            )
            btn_label = "✓ Active Theme" if is_active else f"Apply {tinfo['name']}"
            if st.button(
                btn_label,
                type="primary" if is_active else "secondary",
                use_container_width=True,
                key=f"apply_theme_{tid}",
            ):
                st.session_state.theme_id = tid
                st.rerun()


# =====================================================================
# VIEW B: CHATGPT-STYLE STUDY WORKSPACE
# =====================================================================
else:
    chat_packs = _current_chat_packs()

    # Empty State: Welcome Hero + Quick Sample Cards
    if not chat_packs:
        render_hero()
        q1, q2, q3, q4 = st.columns([1.15, 1.15, 1.15, 1.05])
        for col, (s_title, s_text) in zip((q1, q2, q3), SAMPLE_PASSAGES.items()):
            short = s_title.split(":")[0]
            if col.button(f"Sample: {short}", use_container_width=True, key=f"welcome_sample_{short}"):
                st.session_state.composer_draft = s_text
                st.rerun()
        if q4.button("✦ Instant Demo", type="primary", use_container_width=True, key="welcome_demo"):
            demo = build_demo_study_pack()
            demo.user_prompt = "Explain Photosynthesis with a diagram, analogy & quiz"
            _save_pack_to_chat(demo)
            st.session_state.pack_section = "Explanation"
            st.rerun()

    # Active Chat Feed: Render Deconstructed Study Packs
    else:
        latest_idx = len(chat_packs) - 1
        pack = chat_packs[latest_idx]
        ext = pack.extraction

        if pack.user_prompt:
            st.markdown(
                f"""
                <div class="sl-chat-user">
                    <div class="sl-chat-user-meta">You</div>
                    <div>{pack.user_prompt}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        st.markdown(f"### {ext.topic}")
        chips = [
            (ext.detected_subject, "accent"),
            (ext.detected_level, ""),
            (ext.detected_language, ""),
            (f"Intent: {ext.user_intent.title()}", "accent"),
        ]
        if pack.rag_citations:
            chips.append((f"RAG Grounded ({len(pack.rag_citations)} sources)", "accent"))
        if pack.is_demo:
            chips.append(("Demo Preview", "warn"))
        render_chips(chips)

        # KPI Row
        total_q = len(pack.quiz.questions)
        answered_q = sum(
            1 for idx in range(total_q) if f"{pack.request_id}_{idx}" in st.session_state.quiz_answers
        )
        correct_q = sum(
            1
            for idx, q in enumerate(pack.quiz.questions)
            for o in q.options
            if o.label == st.session_state.quiz_answers.get(f"{pack.request_id}_{idx}") and o.is_correct
        )
        score_str = f"{correct_q}/{total_q}" if answered_q else "—"
        render_kpi_row(
            analyzed_count=st.session_state.analyzed_count,
            concepts_count=len(ext.concepts),
            quiz_score=score_str,
            elapsed=f"{pack.elapsed_seconds:.1f}s",
        )

        # RAG Citations Drawer (when grounded in uploaded PDF/notes)
        if pack.rag_citations:
            with st.expander(f"📚 RAG Grounded Sources ({len(pack.rag_citations)} retrieved passages)"):
                for idx, cit in enumerate(pack.rag_citations, start=1):
                    st.markdown(f"**[{idx}] {cit.source_name}** · `{cit.page_label}` *(score: {cit.score})*")
                    st.caption(cit.snippet)

        # Real Clickable Output Section Switcher
        sections = ["Explanation", "Diagram", "Analogy", "Quiz", "Flashcards"]
        sec_icons = {
            "Explanation": "📖 Explanation",
            "Diagram": "🗺️ Diagram",
            "Analogy": "💡 Analogy",
            "Quiz": "🎯 Quiz",
            "Flashcards": "🗂️ Cards",
        }
        sec_cols = st.columns(5)
        for col, sec in zip(sec_cols, sections):
            if col.button(
                sec_icons[sec],
                type="primary" if st.session_state.pack_section == sec else "secondary",
                use_container_width=True,
                key=f"sec_{pack.request_id}_{sec}",
            ):
                st.session_state.pack_section = sec
                st.rerun()

        st.write("")

        # HITL Checkpoint
        with st.expander("✏️ Review & Edit Extracted Text / Concepts (HITL Check)"):
            edited_text = st.text_area(
                "Extracted / cleaned source text",
                value=ext.cleaned_text,
                height=105,
                key=f"hitl_txt_{pack.request_id}",
            )
            concept_lines = "\n".join(f"{c.label}: {c.definition}" for c in ext.concepts)
            edited_concepts = st.text_area(
                "Key concepts (one per line — Label: Definition)",
                value=concept_lines,
                height=115,
                key=f"hitl_con_{pack.request_id}",
            )
            if st.button("Re-run all outputs from edited concepts", key=f"hitl_btn_{pack.request_id}"):
                if not provider_keys:
                    st.warning("No integrated API keys found in Streamlit Secrets.")
                else:
                    new_concepts: list[ConceptItem] = []
                    for idx, line in enumerate(edited_concepts.splitlines(), start=1):
                        if ":" in line:
                            lbl, dfn = line.split(":", 1)
                            new_concepts.append(ConceptItem(id=f"c_{idx}", label=lbl.strip(), definition=dfn.strip()))
                        elif line.strip():
                            new_concepts.append(ConceptItem(id=f"c_{idx}", label=line.strip(), definition="User-edited concept"))
                    updated_ext = ext.model_copy(
                        update={"cleaned_text": edited_text, "concepts": new_concepts or ext.concepts}
                    )
                    with st.spinner("Regenerating all sections from your edits…"):
                        try:
                            client = MultiModelClient(
                                preferred_model=st.session_state.preferred_model,
                                extra_keys=provider_keys,
                            )
                            re_pack = run_full_pipeline(
                                client=client,
                                ingested=validate_text_input(edited_text or ext.cleaned_text),
                                language=st.session_state.language,
                                level=st.session_state.level,
                                subject=st.session_state.subject,
                                analogy_style=st.session_state.analogy_style,
                                existing_extraction=updated_ext,
                                rag_index=rag_index,
                                user_label=pack.user_prompt,
                            )
                            chat_packs[latest_idx] = re_pack
                            st.rerun()
                        except Exception as exc:
                            st.error(f"Couldn't re-run: {exc}")

        active_sec = st.session_state.pack_section
        if active_sec == "Explanation":
            st.markdown(
                f'<div class="sl-card accent"><div class="sl-card-kicker">Direct Answer</div>'
                f'<p class="sl-card-body">{pack.explanation.headline}</p></div>',
                unsafe_allow_html=True,
            )
            for sec in pack.explanation.sections:
                with st.container(border=True):
                    st.markdown(f"**{sec.heading}**")
                    st.markdown(sec.content)
            if pack.explanation.key_takeaways:
                items_html = "".join(
                    f"<div style='margin:5px 0;font-size:0.92rem;line-height:1.5;'>• {t}</div>"
                    for t in pack.explanation.key_takeaways
                )
                st.markdown(
                    f'<div class="sl-card"><div class="sl-card-kicker">Key Takeaways</div>{items_html}</div>',
                    unsafe_allow_html=True,
                )
            a1, a2, _ = st.columns([1.15, 1.15, 2.7])
            if a1.button("↻ Regenerate", key=f"regen_exp_{pack.request_id}", use_container_width=True):
                _trigger_regen(latest_idx, "explanation", simplify=False)
            if a2.button("✨ Simplify", key=f"simp_exp_{pack.request_id}", use_container_width=True):
                _trigger_regen(latest_idx, "explanation", simplify=True)
            _render_feedback_bar("explanation", pack.request_id)

        elif active_sec == "Diagram":
            st.caption(f"Diagram type: **{pack.diagram.diagram_type}** · {pack.diagram.caption}")
            if pack.diagram.used_fallback:
                st.info("Showing the verified auto-structured fallback concept map so you always get a clean diagram.")
            show_editor = st.toggle("Edit Mermaid Code Live", value=False, key=f"edit_toggle_{pack.request_id}")
            current_code = pack.diagram.mermaid_code
            if show_editor:
                edited_code = st.text_area(
                    "Mermaid code", value=current_code, height=175, key=f"m_editor_{pack.request_id}"
                )
                ok, err = validate_mermaid(edited_code)
                if ok:
                    current_code = sanitize_mermaid(edited_code)
                else:
                    st.warning(f"Syntax issue: {err} (showing last valid diagram below)")
            components.html(
                render_mermaid_html(
                    current_code,
                    height=440,
                    dark_mode=(st.session_state.color_mode == "dark"),
                    accent=tokens["accent_bright"],
                    bg=tokens["mermaid_bg"],
                    node_bg=tokens["mermaid_node"],
                    text_color=tokens["text"],
                ),
                height=450,
                scrolling=False,
            )
            with st.expander("View / Copy Mermaid Code"):
                st.code(current_code, language="mermaid")
            d1, _ = st.columns([1.4, 3.6])
            if d1.button("↻ Regenerate Diagram", key=f"regen_dia_{pack.request_id}", use_container_width=True):
                _trigger_regen(latest_idx, "diagram")
            _render_feedback_bar("diagram", pack.request_id)

        elif active_sec == "Analogy":
            ana = pack.analogy
            st.markdown(
                f'<div class="sl-card accent"><div class="sl-card-kicker">Real-World Analogy · {ana.style_used}</div>'
                f'<div class="sl-card-title">{ana.title}</div>'
                f'<p class="sl-card-body">{ana.analogy_text}</p></div>',
                unsafe_allow_html=True,
            )
            if ana.mappings:
                st.markdown("#### Element Mapping")
                st.table([{"Real-World Element": m.real_world, "Concept": m.concept} for m in ana.mappings])
            st.markdown(
                f'<div class="sl-card warn"><div class="sl-card-kicker">Where this analogy breaks down</div>'
                f'<p class="sl-card-body">{ana.breaks_down}</p></div>',
                unsafe_allow_html=True,
            )
            a1, a2, _ = st.columns([1.15, 1.15, 2.7])
            if a1.button("↻ New Analogy", key=f"regen_ana_{pack.request_id}", use_container_width=True):
                _trigger_regen(latest_idx, "analogy", simplify=False)
            if a2.button("✨ Simplify", key=f"simp_ana_{pack.request_id}", use_container_width=True):
                _trigger_regen(latest_idx, "analogy", simplify=True)
            _render_feedback_bar("analogy", pack.request_id)

        elif active_sec == "Quiz":
            st.caption("Three targeted questions designed to catch common misconceptions — not rote memorization.")
            for idx, q in enumerate(pack.quiz.questions):
                skill_label = q.skill.replace("_", " ").title()
                with st.container(border=True):
                    render_chips([(f"Q{idx + 1} · {skill_label}", "accent"), (f"Targets: {q.misconception_targeted}", "warn")])
                    st.markdown(f"**{q.question}**")
                    ans_key = f"{pack.request_id}_{idx}"
                    option_labels = [f"{o.label}. {o.text}" for o in q.options]
                    selected_idx = st.radio(
                        f"Answer Q{idx + 1}",
                        options=range(len(q.options)),
                        format_func=lambda i, opts=option_labels: opts[i],
                        index=None,
                        key=f"radio_{ans_key}",
                        label_visibility="collapsed",
                    )
                    if selected_idx is not None:
                        chosen_opt = q.options[selected_idx]
                        st.session_state.quiz_answers[ans_key] = chosen_opt.label
                        if chosen_opt.is_correct:
                            st.markdown(
                                f'<div class="sl-feedback-ok"><strong>✅ Spot on!</strong> {chosen_opt.explanation}</div>',
                                unsafe_allow_html=True,
                            )
                        else:
                            correct_opt = next((o for o in q.options if o.is_correct), None)
                            right_note = (
                                f"<br/><strong>Correct answer ({correct_opt.label}):</strong> {correct_opt.text}"
                                if correct_opt
                                else ""
                            )
                            st.markdown(
                                f'<div class="sl-feedback-err"><strong>⚠️ Misconception spotted:</strong> {chosen_opt.explanation}{right_note}</div>',
                                unsafe_allow_html=True,
                            )
            q1, _ = st.columns([1.4, 3.6])
            if q1.button("↻ New Quiz Questions", key=f"regen_quiz_{pack.request_id}", use_container_width=True):
                _trigger_regen(latest_idx, "quiz")
            _render_feedback_bar("quiz", pack.request_id)

        elif active_sec == "Flashcards":
            if ext.key_terms:
                render_chips([(t, "accent") for t in ext.key_terms])
            fc_cols = st.columns(2)
            for i, fc in enumerate(pack.flashcards):
                with fc_cols[i % 2]:
                    st.markdown(
                        f'<div class="sl-flashcard">'
                        f'<div class="sl-fc-front">{fc.front}</div>'
                        f'<div class="sl-fc-back">{fc.back}</div>'
                        f'</div>',
                        unsafe_allow_html=True,
                    )

        st.write("")
        ex1, ex2 = st.columns([1.5, 3])
        md_sheet = export_study_sheet_md(pack)
        ex1.download_button(
            "⬇ Download Study Sheet (.md)",
            data=md_sheet,
            file_name=f"{ext.topic.lower().replace(' ', '_')[:40]}_study_sheet.md",
            mime="text/markdown",
            use_container_width=True,
        )
        models_str = ", ".join(pack.models_used[:4])
        ex2.caption(
            f"Request ID: `{pack.request_id}` · Time: `{pack.elapsed_seconds}s` · Models: `{models_str}`"
        )

    # =================================================================
    # CHATGPT-STYLE COMPOSER BAR (Text + '+' Attach Image/PDF + Options)
    # =================================================================
    st.markdown("---")
    with st.container(border=True):
        attach_col, text_col, send_col = st.columns([0.65, 4.2, 1.15])

        uploaded_img = None
        uploaded_pdf = None
        with attach_col:
            with st.popover("＋", use_container_width=True, help="Attach a textbook photo or PDF (up to 200 MB)"):
                attach_tab = st.radio(
                    "Attachment type",
                    options=["Image (Photo)", "PDF Document"],
                    key="popover_attach_type",
                )
                if attach_tab == "Image (Photo)":
                    uploaded_img = st.file_uploader(
                        "Upload Image (JPG/PNG/HEIC, up to 200 MB)",
                        type=ALLOWED_IMAGE_TYPES,
                        key="comp_img_upload",
                    )
                else:
                    uploaded_pdf = st.file_uploader(
                        "Upload PDF (up to 200 MB, indexed into RAG)",
                        type=["pdf"],
                        key="comp_pdf_upload",
                    )

        user_text = text_col.text_area(
            "Message Deconstruct AI",
            value=st.session_state.composer_draft,
            height=78,
            placeholder="Ask any study question, paste a textbook passage, or click ＋ to upload a photo/PDF…",
            label_visibility="collapsed",
        )
        st.session_state.composer_draft = user_text

        send_clicked = send_col.button(
            "✦ Send",
            type="primary",
            use_container_width=True,
            key="comp_send_btn",
        )

        # Show attachment preview if chosen
        ingested = None
        user_label = ""
        if uploaded_img is not None:
            raw_img = uploaded_img.getvalue()
            st.image(raw_img, caption=f"Attached Image: {uploaded_img.name}", width=260)
            ingested = process_image_bytes(raw_img, filename=uploaded_img.name)
            user_label = f"📷 {uploaded_img.name}" + (f" — {user_text.strip()[:90]}" if user_text.strip() else "")
        elif uploaded_pdf is not None:
            ingested = process_pdf_bytes(uploaded_pdf.getvalue(), filename=uploaded_pdf.name)
            if not ingested.error:
                st.caption(f"📄 Attached PDF: **{uploaded_pdf.name}** ({ingested.page_count} pages · ready for RAG)")
            user_label = f"📄 {uploaded_pdf.name}" + (f" — {user_text.strip()[:90]}" if user_text.strip() else "")
        elif user_text.strip():
            ingested = validate_text_input(user_text)
            user_label = user_text.strip()[:140]

        if ingested and ingested.warning:
            st.warning(ingested.warning)
        if ingested and ingested.error:
            st.error(ingested.error)

        # Compact Auto-detect Controls
        o1, o2, o3, o4 = st.columns(4)
        st.session_state.language = o1.selectbox(
            "Language", LANGUAGES, index=LANGUAGES.index(st.session_state.language)
        )
        st.session_state.level = o2.selectbox(
            "Study Level", STUDY_LEVELS, index=STUDY_LEVELS.index(st.session_state.level)
        )
        st.session_state.subject = o3.selectbox(
            "Subject", SUBJECTS, index=SUBJECTS.index(st.session_state.subject)
        )
        st.session_state.analogy_style = o4.selectbox(
            "Analogy Style", ANALOGY_STYLES, index=ANALOGY_STYLES.index(st.session_state.analogy_style)
        )

    if send_clicked:
        if ingested is None:
            st.warning("Type a question/passage or click **＋** to attach an image or PDF first.")
        elif ingested.error:
            st.error(ingested.error)
        elif not provider_keys:
            st.warning("No integrated API keys found in Streamlit Secrets. Add `GEMINI_API_KEY` or `GROQ_API_KEY` in Secrets.")
        else:
            progress_bar = st.progress(5, text="Routing to your selected model & retrieving RAG context…")
            try:
                client = MultiModelClient(
                    preferred_model=st.session_state.preferred_model,
                    extra_keys=provider_keys,
                )

                def _cb(msg: str, pct: int) -> None:
                    progress_bar.progress(pct, text=msg)

                new_pack = run_full_pipeline(
                    client=client,
                    ingested=ingested,
                    language=st.session_state.language,
                    level=st.session_state.level,
                    subject=st.session_state.subject,
                    analogy_style=st.session_state.analogy_style,
                    progress_cb=_cb,
                    rag_index=rag_index,
                    user_label=user_label,
                )
                progress_bar.empty()
                st.session_state.composer_draft = ""
                st.session_state.pack_section = "Explanation"
                _save_pack_to_chat(new_pack)
                st.rerun()
            except Exception as exc:
                progress_bar.empty()
                st.error(f"Couldn't complete generation: {exc}")
