"""Visual Concept Deconstructor — ChatGPT/Claude-style Multi-Turn AI Study App with Hybrid RAG."""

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

# Reload any cached module on Streamlit Cloud if signatures/attributes changed
if not hasattr(_schemas, "FollowupReply"):
    _schemas = importlib.reload(_schemas)
if not hasattr(_ingest.IngestedInput, "full_text"):
    _ingest = importlib.reload(_ingest)
if not hasattr(_llm_client, "_call_gemini_native") or "gemini-3.8-flash" not in getattr(_llm_client, "FALLBACK_GEMINI_MODELS", []):
    _llm_client = importlib.reload(_llm_client)
if not hasattr(_rag, "SessionRAGIndex"):
    _rag = importlib.reload(_rag)
if not hasattr(_pipeline, "answer_followup") or "rag_index" not in inspect.signature(_pipeline.run_full_pipeline).parameters:
    _pipeline = importlib.reload(_pipeline)
if not hasattr(_ui, "THEMES"):
    _ui = importlib.reload(_ui)

MultiModelClient = _llm_client.MultiModelClient
get_all_provider_keys = _llm_client.get_all_provider_keys
list_all_selectable_models = _llm_client.list_all_selectable_models

process_image_bytes = _ingest.process_image_bytes
process_pdf_bytes = _ingest.process_pdf_bytes
validate_text_input = _ingest.validate_text_input

render_mermaid_html = _mermaid_utils.render_mermaid_html
sanitize_mermaid = _mermaid_utils.sanitize_mermaid
validate_mermaid = _mermaid_utils.validate_mermaid

answer_followup = _pipeline.answer_followup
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

from src.schemas import ConceptItem, FollowupReply, StudyPack

st.set_page_config(
    page_title="Visual Concept Deconstructor",
    page_icon="assets/logo.svg",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- Session State Initialization ---
if "chats" not in st.session_state:
    st.session_state.chats = {}  # chat_id -> {"title": str, "subject": str, "messages": list[StudyPack | FollowupReply]}
if "current_chat_id" not in st.session_state:
    st.session_state.current_chat_id = None
if "rag_index" not in st.session_state:
    st.session_state.rag_index = SessionRAGIndex()

defaults = {
    "analyzed_count": 0,
    "quiz_answers": {},
    "feedback_log": [],
    "active_view": "chat",
    "preferred_model": "auto",
    "language": AUTO_OPTION,
    "level": AUTO_OPTION,
    "subject": AUTO_OPTION,
    "analogy_style": AUTO_OPTION,
    "theme_id": "emerald",
    "color_mode": "dark",
    "composer_draft": "",
    "show_sidebar_attach": False,
    "show_composer_attach": False,
    "staged_attachment": None,
    "pending_followup": "",
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v

inject_custom_css(theme_id=st.session_state.theme_id, mode=st.session_state.color_mode)
tokens = get_theme_tokens(st.session_state.theme_id, st.session_state.color_mode)

provider_keys = get_all_provider_keys()
model_options = list_all_selectable_models(provider_keys)
model_values = [v for v, _ in model_options]
model_labels = dict(model_options)
if st.session_state.preferred_model not in model_values:
    st.session_state.preferred_model = "auto"

rag_index: SessionRAGIndex = st.session_state.rag_index


def _get_chat_messages(cid: str | None = None) -> list:
    target_id = cid or st.session_state.current_chat_id
    if target_id and target_id in st.session_state.chats:
        chat = st.session_state.chats[target_id]
        if "messages" not in chat and "packs" in chat:
            chat["messages"] = chat.pop("packs")
        return chat["messages"]
    return []


def _append_message(msg: StudyPack | FollowupReply) -> None:
    cid = st.session_state.current_chat_id
    if not cid or cid not in st.session_state.chats:
        cid = uuid.uuid4().hex[:8]
        title = msg.extraction.topic[:42] if isinstance(msg, StudyPack) else msg.user_prompt[:42]
        subj = msg.extraction.detected_subject if isinstance(msg, StudyPack) else "Study"
        st.session_state.chats[cid] = {
            "title": title,
            "subject": subj,
            "messages": [],
        }
        st.session_state.current_chat_id = cid
    st.session_state.chats[cid]["messages"].append(msg)
    st.session_state.analyzed_count += 1


def _build_conversation_context(messages: list) -> tuple[str, str]:
    """Summarize the anchor topic and recent turns for contextual follow-ups."""
    topic_ctx = ""
    turns: list[str] = []
    for m in messages:
        if isinstance(m, StudyPack):
            ext = m.extraction
            concepts_str = ", ".join(c.label for c in ext.concepts[:8])
            topic_ctx = (
                f"Topic: {ext.topic} ({ext.detected_subject}, {ext.detected_level})\n"
                f"Key concepts: {concepts_str}\n"
                f"Summary: {m.explanation.headline}"
            )
            turns.append(f"User: {m.user_prompt or ext.topic}\nAssistant: {m.explanation.headline}")
        elif isinstance(m, FollowupReply):
            turns.append(f"User: {m.user_prompt}\nAssistant: {m.answer_markdown[:400]}")
    return topic_ctx, "\n\n".join(turns[-4:])


def _render_feedback_bar(section: str, item_id: str) -> None:
    c1, c2, _ = st.columns([1, 1.15, 2.85])
    if c1.button("👍 Helpful", key=f"up_{item_id}_{section}", use_container_width=True):
        st.session_state.feedback_log.append({"request_id": item_id, "section": section, "vote": "up"})
        st.toast("Thanks! Marked helpful.")
    if c2.button("👎 Needs work", key=f"dn_{item_id}_{section}", use_container_width=True):
        st.session_state.feedback_log.append({"request_id": item_id, "section": section, "vote": "down"})
        st.toast("Feedback recorded!")


def _trigger_regen(msg_idx: int, component: str, simplify: bool = False) -> None:
    msgs = _get_chat_messages()
    if msg_idx >= len(msgs) or not isinstance(msgs[msg_idx], StudyPack):
        return
    if not provider_keys:
        st.warning("No integrated API keys found in Streamlit Secrets.")
        return
    current: StudyPack = msgs[msg_idx]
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
            msgs[msg_idx] = updated
            if component == "quiz":
                for q_i in range(3):
                    st.session_state.quiz_answers.pop(f"{current.request_id}_{q_i}", None)
            st.rerun()
        except Exception as exc:
            st.error(f"Regeneration failed: {exc}")


def _run_followup_turn(question_text: str, ingested=None) -> None:
    msgs = _get_chat_messages()
    topic_ctx, history_sum = _build_conversation_context(msgs)
    if not provider_keys:
        st.warning("No integrated API keys found in Streamlit Secrets.")
        return
    with st.spinner("Thinking through your follow-up…"):
        try:
            client = MultiModelClient(
                preferred_model=st.session_state.preferred_model,
                extra_keys=provider_keys,
            )
            reply = answer_followup(
                client=client,
                question=question_text,
                topic_context=topic_ctx,
                history_summary=history_sum,
                language=st.session_state.language,
                level=st.session_state.level,
                rag_index=rag_index,
                ingested=ingested,
            )
            st.session_state.composer_draft = ""
            _append_message(reply)
            st.rerun()
        except Exception as exc:
            st.error(f"Couldn't answer follow-up: {exc}")


# =====================================================================
# CHATGPT-STYLE SIDEBAR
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
    if sb2.button("＋ RAG", use_container_width=True, key="sb_toggle_rag", help="Add PDF to Knowledge Base"):
        st.session_state.show_sidebar_attach = not st.session_state.show_sidebar_attach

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
                elif rag_pdf.name not in rag_index.sources:
                    count = rag_index.add_document(res.full_text or res.text, source_name=rag_pdf.name)
                    st.success(f"Indexed {count} chunks from {rag_pdf.name}!")
                else:
                    st.info(f"{rag_pdf.name} is already indexed.")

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
# VIEW B: MULTI-TURN CHATGPT / CLAUDE STUDY WORKSPACE
# =====================================================================
else:
    chat_messages = _get_chat_messages()

    # Handle clicked follow-up pill from previous render
    if st.session_state.pending_followup:
        pending_q = st.session_state.pending_followup
        st.session_state.pending_followup = ""
        _run_followup_turn(pending_q)

    if not chat_messages:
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
            _append_message(demo)
            st.rerun()

    else:
        # Render EVERY turn in chronological order so nothing disappears!
        for msg_idx, item in enumerate(chat_messages):
            is_last_turn = msg_idx == len(chat_messages) - 1

            # --- USER BUBBLE ---
            if item.user_prompt:
                st.markdown(
                    f"""
                    <div class="sl-chat-user">
                        <div class="sl-chat-user-meta">You</div>
                        <div>{item.user_prompt}</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

            # --- FULL STUDY PACK TURN ---
            if isinstance(item, StudyPack):
                pack = item
                ext = pack.extraction
                st.markdown(f"### {ext.topic}")
                chips = [
                    (ext.detected_subject, "accent"),
                    (ext.detected_level, ""),
                    (ext.detected_language, ""),
                    (f"Intent: {ext.user_intent.title()}", "accent"),
                ]
                if pack.rag_citations:
                    chips.append((f"RAG Grounded ({len(pack.rag_citations)})", "accent"))
                if pack.is_demo:
                    chips.append(("Demo Preview", "warn"))
                render_chips(chips)

                if pack.rag_citations:
                    with st.expander(f"📚 RAG Grounded Sources ({len(pack.rag_citations)} passages)"):
                        for c_i, cit in enumerate(pack.rag_citations, start=1):
                            st.markdown(f"**[{c_i}] {cit.source_name}** · `{cit.page_label}` *(score: {cit.score})*")
                            st.caption(cit.snippet)

                sec_key = f"sec_state_{pack.request_id}"
                if sec_key not in st.session_state:
                    st.session_state[sec_key] = "Explanation"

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
                        type="primary" if st.session_state[sec_key] == sec else "secondary",
                        use_container_width=True,
                        key=f"sec_{pack.request_id}_{sec}",
                    ):
                        st.session_state[sec_key] = sec
                        st.rerun()

                active_sec = st.session_state[sec_key]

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
                        _trigger_regen(msg_idx, "explanation", simplify=False)
                    if a2.button("✨ Simplify", key=f"simp_exp_{pack.request_id}", use_container_width=True):
                        _trigger_regen(msg_idx, "explanation", simplify=True)

                elif active_sec == "Diagram":
                    st.caption(f"Diagram type: **{pack.diagram.diagram_type}** · {pack.diagram.caption}")
                    show_editor = st.toggle("Edit Mermaid Code Live", value=False, key=f"edit_toggle_{pack.request_id}")
                    current_code = pack.diagram.mermaid_code
                    if show_editor:
                        edited_code = st.text_area(
                            "Mermaid code", value=current_code, height=165, key=f"m_editor_{pack.request_id}"
                        )
                        ok, err = validate_mermaid(edited_code)
                        if ok:
                            current_code = sanitize_mermaid(edited_code)
                        else:
                            st.warning(f"Syntax issue: {err}")
                    components.html(
                        render_mermaid_html(
                            current_code,
                            height=430,
                            dark_mode=(st.session_state.color_mode == "dark"),
                            accent=tokens["accent_bright"],
                            bg=tokens["mermaid_bg"],
                            node_bg=tokens["mermaid_node"],
                            text_color=tokens["text"],
                        ),
                        height=440,
                        scrolling=False,
                    )
                    d1, _ = st.columns([1.4, 3.6])
                    if d1.button("↻ Regenerate Diagram", key=f"regen_dia_{pack.request_id}", use_container_width=True):
                        _trigger_regen(msg_idx, "diagram")

                elif active_sec == "Analogy":
                    ana = pack.analogy
                    st.markdown(
                        f'<div class="sl-card accent"><div class="sl-card-kicker">Real-World Analogy · {ana.style_used}</div>'
                        f'<div class="sl-card-title">{ana.title}</div>'
                        f'<p class="sl-card-body">{ana.analogy_text}</p></div>',
                        unsafe_allow_html=True,
                    )
                    if ana.mappings:
                        st.table([{"Real-World Element": m.real_world, "Concept": m.concept} for m in ana.mappings])
                    st.markdown(
                        f'<div class="sl-card warn"><div class="sl-card-kicker">Where this analogy breaks down</div>'
                        f'<p class="sl-card-body">{ana.breaks_down}</p></div>',
                        unsafe_allow_html=True,
                    )
                    a1, a2, _ = st.columns([1.15, 1.15, 2.7])
                    if a1.button("↻ New Analogy", key=f"regen_ana_{pack.request_id}", use_container_width=True):
                        _trigger_regen(msg_idx, "analogy", simplify=False)
                    if a2.button("✨ Simplify", key=f"simp_ana_{pack.request_id}", use_container_width=True):
                        _trigger_regen(msg_idx, "analogy", simplify=True)

                elif active_sec == "Quiz":
                    for q_idx, q in enumerate(pack.quiz.questions):
                        skill_label = q.skill.replace("_", " ").title()
                        with st.container(border=True):
                            render_chips([(f"Q{q_idx + 1} · {skill_label}", "accent"), (f"Targets: {q.misconception_targeted}", "warn")])
                            st.markdown(f"**{q.question}**")
                            ans_key = f"{pack.request_id}_{q_idx}"
                            option_labels = [f"{o.label}. {o.text}" for o in q.options]
                            selected_idx = st.radio(
                                f"Answer Q{q_idx + 1}",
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
                                    right_note = f"<br/><strong>Correct ({correct_opt.label}):</strong> {correct_opt.text}" if correct_opt else ""
                                    st.markdown(
                                        f'<div class="sl-feedback-err"><strong>⚠️ Misconception spotted:</strong> {chosen_opt.explanation}{right_note}</div>',
                                        unsafe_allow_html=True,
                                    )
                    q1, _ = st.columns([1.4, 3.6])
                    if q1.button("↻ New Quiz Questions", key=f"regen_quiz_{pack.request_id}", use_container_width=True):
                        _trigger_regen(msg_idx, "quiz")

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

                # Export & AI Tutor Follow-Up Question
                ex1, ex2 = st.columns([1.5, 3])
                ex1.download_button(
                    "⬇ Study Sheet (.md)",
                    data=export_study_sheet_md(pack),
                    file_name=f"{ext.topic.lower().replace(' ', '_')[:35]}_study_sheet.md",
                    mime="text/markdown",
                    use_container_width=True,
                    key=f"dl_{pack.request_id}",
                )
                ex2.caption(f"Time: `{pack.elapsed_seconds}s` · Models: `{', '.join(pack.models_used[:3])}`")

                if pack.tutor_question and is_last_turn:
                    st.markdown(
                        f'<div class="sl-card"><div class="sl-card-kicker">Next Step</div>'
                        f'<p class="sl-card-body">{pack.tutor_question}</p></div>',
                        unsafe_allow_html=True,
                    )
                    if pack.suggested_followups:
                        f_cols = st.columns(len(pack.suggested_followups))
                        for f_i, f_txt in enumerate(pack.suggested_followups):
                            if f_cols[f_i].button(f_txt, key=f"fup_{pack.request_id}_{f_i}", use_container_width=True):
                                st.session_state.pending_followup = f_txt
                                st.rerun()

            # --- SMART CONVERSATIONAL FOLLOW-UP TURN ---
            elif isinstance(item, FollowupReply):
                rep = item
                with st.container(border=True):
                    st.markdown(rep.answer_markdown)

                    if rep.rag_citations:
                        with st.expander(f"📚 Cited Sources ({len(rep.rag_citations)})"):
                            for c_i, cit in enumerate(rep.rag_citations, start=1):
                                st.markdown(f"**[{c_i}] {cit.source_name}** · `{cit.page_label}`")
                                st.caption(cit.snippet)

                    if rep.mermaid_code:
                        components.html(
                            render_mermaid_html(
                                rep.mermaid_code,
                                height=380,
                                dark_mode=(st.session_state.color_mode == "dark"),
                                accent=tokens["accent_bright"],
                                bg=tokens["mermaid_bg"],
                                node_bg=tokens["mermaid_node"],
                                text_color=tokens["text"],
                            ),
                            height=390,
                            scrolling=False,
                        )

                    if rep.quick_quiz is not None:
                        q = rep.quick_quiz
                        st.markdown(f"**Quick Check:** {q.question}")
                        ans_key = f"{rep.reply_id}_q"
                        opt_labels = [f"{o.label}. {o.text}" for o in q.options]
                        sel = st.radio(
                            "Quick check",
                            options=range(len(q.options)),
                            format_func=lambda i, opts=opt_labels: opts[i],
                            index=None,
                            key=f"radio_{ans_key}",
                            label_visibility="collapsed",
                        )
                        if sel is not None:
                            co = q.options[sel]
                            if co.is_correct:
                                st.markdown(f'<div class="sl-feedback-ok"><strong>✅ Correct!</strong> {co.explanation}</div>', unsafe_allow_html=True)
                            else:
                                st.markdown(f'<div class="sl-feedback-err"><strong>⚠️ Not quite:</strong> {co.explanation}</div>', unsafe_allow_html=True)

                    st.caption(f"Model: `{rep.model_used}` · `{rep.elapsed_seconds}s`")

                if rep.tutor_question and is_last_turn:
                    st.markdown(
                        f'<div class="sl-card"><div class="sl-card-kicker">Tutor Follow-Up</div>'
                        f'<p class="sl-card-body">{rep.tutor_question}</p></div>',
                        unsafe_allow_html=True,
                    )
                    if rep.suggested_followups:
                        f_cols = st.columns(len(rep.suggested_followups))
                        for f_i, f_txt in enumerate(rep.suggested_followups):
                            if f_cols[f_i].button(f_txt, key=f"fup_{rep.reply_id}_{f_i}", use_container_width=True):
                                st.session_state.pending_followup = f_txt
                                st.rerun()

            if not is_last_turn:
                st.markdown("---")

    # =================================================================
    # CHATGPT-STYLE COMPOSER BAR (Text + '+' Attach Image/PDF + Options)
    # =================================================================
    st.markdown("---")
    is_followup_mode = len(chat_messages) > 0
    placeholder_txt = (
        "Ask a follow-up question in this chat (or click ＋ New Chat in sidebar for a new topic)…"
        if is_followup_mode
        else "Ask any study question, paste a textbook passage, or click ＋ to upload a photo/PDF…"
    )

    with st.container(border=True):
        attach_col, text_col, send_col = st.columns([0.85, 4.0, 1.15])

        if attach_col.button(
            "＋ Attach" if not st.session_state.show_composer_attach else "✕ Close",
            use_container_width=True,
            key="toggle_composer_attach",
            help="Attach a textbook photo or PDF (up to 200 MB)",
        ):
            st.session_state.show_composer_attach = not st.session_state.show_composer_attach
            st.rerun()

        user_text = text_col.text_area(
            "Message Deconstruct AI",
            value=st.session_state.composer_draft,
            height=78,
            placeholder=placeholder_txt,
            label_visibility="collapsed",
        )
        st.session_state.composer_draft = user_text

        send_clicked = send_col.button(
            "✦ Send",
            type="primary",
            use_container_width=True,
            key="comp_send_btn",
        )

        # Inline native attachment tray (100% reliable on iOS Safari & Android Chrome!)
        if st.session_state.show_composer_attach:
            attach_tab = st.radio(
                "Choose file type",
                options=["📷 Image / Camera Photo", "📄 PDF Document"],
                horizontal=True,
                key="inline_attach_type",
                label_visibility="collapsed",
            )
            if attach_tab.startswith("📷"):
                up_img = st.file_uploader(
                    "Take a photo or choose an image (JPG / PNG / HEIC, up to 200 MB)",
                    type=ALLOWED_IMAGE_TYPES,
                    key="comp_img_upload",
                )
                if up_img is not None:
                    raw_img = up_img.getvalue()
                    processed = process_image_bytes(raw_img, filename=up_img.name)
                    st.session_state.staged_attachment = {
                        "ingested": processed,
                        "preview_bytes": raw_img if not processed.error else None,
                        "name": up_img.name,
                        "kind": "image",
                    }
            else:
                up_pdf = st.file_uploader(
                    "Choose a PDF document (up to 200 MB, indexed into RAG)",
                    type=["pdf"],
                    key="comp_pdf_upload",
                )
                if up_pdf is not None:
                    processed = process_pdf_bytes(up_pdf.getvalue(), filename=up_pdf.name)
                    st.session_state.staged_attachment = {
                        "ingested": processed,
                        "preview_bytes": None,
                        "name": up_pdf.name,
                        "kind": "pdf",
                    }

        staged = st.session_state.staged_attachment
        ingested = None
        user_label = ""
        if staged is not None:
            ingested = staged["ingested"]
            p_col, rm_col = st.columns([4, 1])
            if staged["kind"] == "image":
                if staged.get("preview_bytes"):
                    p_col.image(staged["preview_bytes"], caption=f"Attached Image: {staged['name']}", width=260)
                user_label = f"📷 {staged['name']}" + (f" — {user_text.strip()[:90]}" if user_text.strip() else "")
            else:
                if not ingested.error:
                    p_col.success(f"📄 Attached PDF: **{staged['name']}** ({ingested.page_count} pages · ready for RAG)")
                user_label = f"📄 {staged['name']}" + (f" — {user_text.strip()[:90]}" if user_text.strip() else "")
            if rm_col.button("Remove", key="remove_staged_file", use_container_width=True):
                st.session_state.staged_attachment = None
                st.rerun()
        elif user_text.strip():
            ingested = validate_text_input(user_text)
            user_label = user_text.strip()[:140]

        if ingested and ingested.warning:
            st.warning(ingested.warning)
        if ingested and ingested.error:
            st.error(ingested.error)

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
        has_staged = staged is not None
        if ingested is None:
            st.warning("Type a question/passage or tap **＋ Attach** to upload an image or PDF first.")
        elif ingested.error:
            st.error(ingested.error)
        elif not provider_keys:
            st.warning("No integrated API keys found in Streamlit Secrets.")
        elif is_followup_mode and not has_staged:
            # Smart conversational follow-up in the SAME chat!
            _run_followup_turn(user_text.strip(), ingested=ingested)
        elif is_followup_mode and has_staged and user_text.strip():
            st.session_state.staged_attachment = None
            st.session_state.show_composer_attach = False
            _run_followup_turn(user_text.strip(), ingested=ingested)
        else:
            # New topic or attached image/PDF -> full Study Pack deconstruction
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
                st.session_state.staged_attachment = None
                st.session_state.show_composer_attach = False
                _append_message(new_pack)
                st.rerun()
            except Exception as exc:
                progress_bar.empty()
                st.error(f"Couldn't complete generation: {exc}")
