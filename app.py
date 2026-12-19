"""Visual Concept Deconstructor — Streamlit web application."""

from __future__ import annotations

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
from src.ingest import process_image_bytes, process_pdf_bytes, validate_text_input
from src.llm_client import MultiModelClient, discover_free_models, get_api_key
from src.mermaid_utils import render_mermaid_html, sanitize_mermaid, validate_mermaid
from src.pipeline import (
    build_demo_study_pack,
    export_study_sheet_md,
    regenerate_component,
    run_full_pipeline,
)
from src.schemas import ConceptItem, StudyPack
from src.ui import (
    inject_custom_css,
    render_chips,
    render_hero,
    render_kpi_row,
    render_mobile_dock,
    render_topbar,
)

st.set_page_config(
    page_title="Visual Concept Deconstructor",
    page_icon="assets/logo.svg",
    layout="wide",
    initial_sidebar_state="collapsed",
)

inject_custom_css()

# --- Session State Init ---
if "study_pack" not in st.session_state:
    st.session_state.study_pack = None
if "analyzed_count" not in st.session_state:
    st.session_state.analyzed_count = 0
if "quiz_answers" not in st.session_state:
    st.session_state.quiz_answers = {}
if "feedback_log" not in st.session_state:
    st.session_state.feedback_log = []
if "api_key_override" not in st.session_state:
    st.session_state.api_key_override = ""
if "last_input_text" not in st.session_state:
    st.session_state.last_input_text = ""


# --- Sidebar Settings (Free Multi-Model + API Key) ---
with st.sidebar:
    st.markdown("### ⚙️ AI Model Settings")
    st.caption("Uses **free OpenRouter models** (Qwen-first) with automatic fallback if a model is busy.")

    env_key_present = bool(get_api_key())
    if env_key_present:
        st.success("API key configured securely via Secrets / Env.")
    else:
        st.info("No key configured yet. Paste a free OpenRouter key below, or click **Try Instant Demo**.")

    api_key_input = st.text_input(
        "OpenRouter API Key (optional override)",
        value=st.session_state.api_key_override,
        type="password",
        placeholder="sk-or-v1-...",
        help="Get a free key at https://openrouter.ai/keys — stored only in your current browser session.",
    )
    st.session_state.api_key_override = api_key_input

    text_models, vision_models = discover_free_models()
    model_choices = ["Auto (Qwen-first free)"] + text_models[:12]
    selected_model = st.selectbox(
        "Preferred Model",
        options=model_choices,
        index=0,
        help="Auto mode picks the best live free Qwen model and falls back across other free models if needed.",
    )
    with st.expander(f"Live Free Vision Models ({len(vision_models)})"):
        for m in vision_models[:8]:
            st.caption(f"• `{m}`")

    st.markdown("---")
    st.caption("Privacy: Uploaded photos and PDFs are processed strictly in memory for your session and never saved to disk.")
    if st.session_state.feedback_log:
        st.caption(f"Feedback logged this session: {len(st.session_state.feedback_log)}")


active_key = get_api_key(st.session_state.api_key_override)

# --- Top Brand Bar, Hero & KPI Summary (Stitch DESIGN.md) ---
st.markdown('<div id="top"></div>', unsafe_allow_html=True)
status_label = "Qwen-First · Free" if active_key else "Demo Ready · Free"
render_topbar(status_label)
pack: StudyPack | None = st.session_state.study_pack
render_hero(st.session_state.analyzed_count)

if pack:
    total_q = len(pack.quiz.questions)
    correct_q = 0
    answered_q = 0
    for idx, q in enumerate(pack.quiz.questions):
        chosen = st.session_state.quiz_answers.get(f"{pack.request_id}_{idx}")
        if chosen is not None:
            answered_q += 1
            for opt in q.options:
                if opt.label == chosen and opt.is_correct:
                    correct_q += 1
    score_str = f"{correct_q}/{total_q}" if answered_q else "—"
    render_kpi_row(
        analyzed_count=st.session_state.analyzed_count,
        concepts_count=len(pack.extraction.concepts),
        quiz_score=score_str,
        elapsed=f"{pack.elapsed_seconds:.1f}s",
    )


# --- Input Panel ---
with st.container(border=True):
    st.markdown("#### 1. Ask a Question, Paste Notes, Upload a Photo or PDF")
    input_mode = st.radio(
        "Input type",
        options=["Question / Text", "Image (Photo)", "PDF Document"],
        horizontal=True,
        label_visibility="collapsed",
    )

    ingested = None
    if input_mode == "Question / Text":
        sample_cols = st.columns([1, 1, 1, 1.1])
        for i, (s_title, s_text) in enumerate(SAMPLE_PASSAGES.items()):
            short_label = s_title.split(":")[0]
            if sample_cols[i].button(f"Sample: {short_label}", use_container_width=True, key=f"sample_{i}"):
                st.session_state.last_input_text = s_text
        if sample_cols[3].button("Clear", use_container_width=True, key="clear_text"):
            st.session_state.last_input_text = ""

        user_text = st.text_area(
            "Enter your question or paste a textbook passage",
            value=st.session_state.last_input_text,
            height=130,
            placeholder="e.g. Explain how TCP 3-way handshake works with a diagram… or paste a textbook paragraph.",
            label_visibility="collapsed",
        )
        st.session_state.last_input_text = user_text
        if user_text.strip():
            ingested = validate_text_input(user_text)

    elif input_mode == "Image (Photo)":
        uploaded_img = st.file_uploader(
            "Upload textbook page, handwritten note, or question screenshot (JPG/PNG/HEIC, up to 8 MB)",
            type=ALLOWED_IMAGE_TYPES,
        )
        if uploaded_img is not None:
            raw = uploaded_img.getvalue()
            st.image(raw, caption=f"Preview: {uploaded_img.name}", width=340)
            ingested = process_image_bytes(raw, filename=uploaded_img.name)

    else:
        uploaded_pdf = st.file_uploader(
            "Upload a study PDF (up to 10 MB, first 15 pages analyzed)",
            type=["pdf"],
        )
        if uploaded_pdf is not None:
            raw = uploaded_pdf.getvalue()
            ingested = process_pdf_bytes(raw, filename=uploaded_pdf.name)
            if ingested.text and not ingested.error:
                st.caption(f"Extracted {len(ingested.text):,} characters from {ingested.page_count} page(s).")

    if ingested and ingested.warning:
        st.warning(ingested.warning)
    if ingested and ingested.error:
        st.error(ingested.error)

    # Auto-select options for Language, Study Level, Subject & Analogy Style
    c1, c2, c3, c4 = st.columns(4)
    language = c1.selectbox("Language", LANGUAGES, index=0)
    level = c2.selectbox("Study Level", STUDY_LEVELS, index=0)
    subject = c3.selectbox("Subject", SUBJECTS, index=0)
    analogy_style = c4.selectbox("Analogy Style", ANALOGY_STYLES, index=0)

    btn_col1, btn_col2 = st.columns([2.2, 1])
    run_clicked = btn_col1.button("✦ Deconstruct & Generate Study Pack", type="primary", use_container_width=True)
    demo_clicked = btn_col2.button("Try Instant Demo", use_container_width=True)


# --- Execute Generation ---
if demo_clicked:
    st.session_state.study_pack = build_demo_study_pack()
    st.session_state.quiz_answers = {}
    st.session_state.analyzed_count += 1
    st.rerun()

if run_clicked:
    if ingested is None:
        st.warning("Please enter a question/text, upload an image, or upload a PDF first.")
    elif ingested.error:
        st.error(ingested.error)
    elif not active_key:
        st.warning(
            "No OpenRouter API key found yet. Open the **Settings sidebar** (top-left arrow) to paste your free "
            "OpenRouter key, or click **Try Instant Demo** to preview the full app right now."
        )
    else:
        progress_bar = st.progress(5, text="Starting free multi-model pipeline…")
        try:
            client = MultiModelClient(api_key=active_key, preferred_model=selected_model)

            def _cb(msg: str, pct: int) -> None:
                progress_bar.progress(pct, text=msg)

            new_pack = run_full_pipeline(
                client=client,
                ingested=ingested,
                language=language,
                level=level,
                subject=subject,
                analogy_style=analogy_style,
                progress_cb=_cb,
            )
            progress_bar.progress(100, text="Ready!")
            progress_bar.empty()
            st.session_state.study_pack = new_pack
            st.session_state.quiz_answers = {}
            st.session_state.analyzed_count += 1
            st.rerun()
        except Exception as exc:
            progress_bar.empty()
            st.error(f"Couldn't complete generation: {exc}")


# --- Render Study Pack ---
def _render_feedback_bar(section: str, pack_id: str) -> None:
    cols = st.columns([0.9, 0.9, 2.2, 1.5])
    if cols[0].button("👍 Helpful", key=f"up_{pack_id}_{section}", use_container_width=True):
        st.session_state.feedback_log.append({"request_id": pack_id, "section": section, "vote": "up"})
        st.toast("Thanks! Marked helpful.")
    if cols[1].button("👎 Needs work", key=f"dn_{pack_id}_{section}", use_container_width=True):
        st.session_state.feedback_log.append({"request_id": pack_id, "section": section, "vote": "down"})
        st.toast("Feedback noted!")


def _trigger_regen(component: str, simplify: bool = False) -> None:
    current: StudyPack | None = st.session_state.study_pack
    if not current:
        return
    if not active_key:
        st.warning("Add your free OpenRouter API key in the sidebar to regenerate sections live.")
        return
    with st.spinner(f"Regenerating {component}…"):
        try:
            client = MultiModelClient(api_key=active_key, preferred_model=selected_model)
            updated = regenerate_component(
                client=client,
                pack=current,
                component=component,
                language=language,
                level=level,
                analogy_style=analogy_style,
                simplify=simplify,
            )
            st.session_state.study_pack = updated
            if component == "quiz":
                st.session_state.quiz_answers = {}
            st.rerun()
        except Exception as exc:
            st.error(f"Regeneration failed: {exc}")


pack = st.session_state.study_pack
if pack is not None:
    ext = pack.extraction
    st.markdown('<div id="study-pack"></div>', unsafe_allow_html=True)
    st.markdown("---")

    # Topic Header & Auto-Detected Chips
    st.markdown(f"### {ext.topic}")
    chips = [
        (ext.detected_subject, "lilac"),
        (ext.detected_level, "dark"),
        (ext.detected_language, "coral"),
        (f"Intent: {ext.user_intent.title()}", ""),
    ]
    if pack.is_demo:
        chips.append(("Demo Preview", "coral"))
    render_chips(chips)

    # HITL Checkpoint: Edit extracted text & concepts before re-running downstream
    with st.expander("✏️ Review & Edit Extracted Text / Concepts (HITL Check)"):
        edited_text = st.text_area(
            "Extracted / cleaned source text",
            value=ext.cleaned_text,
            height=110,
            key=f"hitl_txt_{pack.request_id}",
        )
        concept_lines = "\n".join(f"{c.label}: {c.definition}" for c in ext.concepts)
        edited_concepts = st.text_area(
            "Key concepts (one per line: Label: Definition)",
            value=concept_lines,
            height=120,
            key=f"hitl_con_{pack.request_id}",
        )
        if st.button("Re-run all outputs from edited concepts", key=f"hitl_btn_{pack.request_id}"):
            if not active_key:
                st.warning("Add your free OpenRouter API key in the sidebar to re-run with edited concepts.")
            else:
                new_concepts: list[ConceptItem] = []
                for idx, line in enumerate(edited_concepts.splitlines(), start=1):
                    if ":" in line:
                        lbl, dfn = line.split(":", 1)
                        new_concepts.append(ConceptItem(id=f"c_{idx}", label=lbl.strip(), definition=dfn.strip()))
                    elif line.strip():
                        new_concepts.append(ConceptItem(id=f"c_{idx}", label=line.strip(), definition="User-edited concept"))
                updated_ext = ext.model_copy(update={"cleaned_text": edited_text, "concepts": new_concepts or ext.concepts})
                with st.spinner("Regenerating all sections from your edits…"):
                    try:
                        client = MultiModelClient(api_key=active_key, preferred_model=selected_model)
                        re_pack = run_full_pipeline(
                            client=client,
                            ingested=validate_text_input(edited_text or ext.cleaned_text),
                            language=language,
                            level=level,
                            subject=subject,
                            analogy_style=analogy_style,
                            existing_extraction=updated_ext,
                        )
                        st.session_state.study_pack = re_pack
                        st.session_state.quiz_answers = {}
                        st.rerun()
                    except Exception as exc:
                        st.error(f"Couldn't re-run: {exc}")

    # Main Output Tabs (pill-styled from Screenshot 1 & 2)
    tab_exp, tab_dia, tab_ana, tab_quiz, tab_fc = st.tabs(
        ["📖 Explanation", "🗺️ Diagram", "💡 Analogy", "🎯 Quiz", "🗂️ Flashcards"]
    )

    # TAB 1: Adaptive Explanation
    with tab_exp:
        st.markdown(
            f'<div class="vcd-card lavender"><div class="vcd-card-kicker">Direct Answer</div>'
            f'<p class="vcd-card-headline">{pack.explanation.headline}</p></div>',
            unsafe_allow_html=True,
        )
        for sec in pack.explanation.sections:
            with st.container(border=True):
                st.markdown(f"**{sec.heading}**")
                st.markdown(sec.content)
        if pack.explanation.key_takeaways:
            st.markdown(
                '<div class="vcd-card mint"><div class="vcd-card-title">Key Takeaways</div>'
                + "".join(f"<div style='margin:4px 0;font-size:0.9rem;'>• {t}</div>" for t in pack.explanation.key_takeaways)
                + "</div>",
                unsafe_allow_html=True,
            )
        act1, act2, _ = st.columns([1.2, 1.2, 2.5])
        if act1.button("↻ Regenerate", key="regen_exp", use_container_width=True):
            _trigger_regen("explanation", simplify=False)
        if act2.button("✨ Simplify", key="simp_exp", use_container_width=True):
            _trigger_regen("explanation", simplify=True)
        _render_feedback_bar("explanation", pack.request_id)

    # TAB 2: Interactive Diagram
    with tab_dia:
        st.caption(f"Diagram type: **{pack.diagram.diagram_type}** · {pack.diagram.caption}")
        if pack.diagram.used_fallback:
            st.info("Showing the verified auto-structured fallback concept map so you always get a clean diagram.")

        show_editor = st.toggle("Edit Mermaid Code Live", value=False, key=f"edit_toggle_{pack.request_id}")
        current_code = pack.diagram.mermaid_code
        if show_editor:
            edited_code = st.text_area(
                "Mermaid code",
                value=current_code,
                height=180,
                key=f"m_editor_{pack.request_id}",
            )
            ok, err = validate_mermaid(edited_code)
            if ok:
                current_code = sanitize_mermaid(edited_code)
            else:
                st.warning(f"Syntax issue: {err} (showing last valid diagram below)")

        components.html(render_mermaid_html(current_code, height=430), height=440, scrolling=False)

        with st.expander("View / Copy Mermaid Code"):
            st.code(current_code, language="mermaid")

        d_act1, _ = st.columns([1.4, 3.6])
        if d_act1.button("↻ Regenerate Diagram", key="regen_dia", use_container_width=True):
            _trigger_regen("diagram")
        _render_feedback_bar("diagram", pack.request_id)

    # TAB 3: Real-World Analogy
    with tab_ana:
        ana = pack.analogy
        st.markdown(
            f'<div class="vcd-card coral"><div class="vcd-card-title">💡 {ana.title}</div>'
            f'<p style="font-size:0.96rem;line-height:1.58;margin:0.35rem 0 0 0;">{ana.analogy_text}</p></div>',
            unsafe_allow_html=True,
        )
        if ana.mappings:
            st.markdown("#### Element Mapping")
            st.table(
                [{"Real-World Element": m.real_world, "Concept": m.concept} for m in ana.mappings]
            )
        st.markdown(
            f'<div class="vcd-caveat"><strong>Where this analogy breaks down:</strong> {ana.breaks_down}</div>',
            unsafe_allow_html=True,
        )
        st.write("")
        a_act1, a_act2, _ = st.columns([1.2, 1.2, 2.5])
        if a_act1.button("↻ New Analogy", key="regen_ana", use_container_width=True):
            _trigger_regen("analogy", simplify=False)
        if a_act2.button("✨ Simplify", key="simp_ana", use_container_width=True):
            _trigger_regen("analogy", simplify=True)
        _render_feedback_bar("analogy", pack.request_id)

    # TAB 4: Misconception Quiz
    with tab_quiz:
        st.caption("Three targeted questions designed to catch common misconceptions — not rote memorization.")
        for idx, q in enumerate(pack.quiz.questions):
            skill_label = q.skill.replace("_", " ").title()
            with st.container(border=True):
                render_chips([(f"Q{idx + 1} · {skill_label}", "dark"), (f"Targets: {q.misconception_targeted}", "coral")])
                st.markdown(f"**{q.question}**")
                ans_key = f"{pack.request_id}_{idx}"
                option_labels = [f"{o.label}. {o.text}" for o in q.options]
                selected_idx = st.radio(
                    f"Select an answer for Q{idx + 1}",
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
                            f'<div class="vcd-feedback-ok"><strong>✅ Spot on!</strong> {chosen_opt.explanation}</div>',
                            unsafe_allow_html=True,
                        )
                    else:
                        correct_opt = next((o for o in q.options if o.is_correct), None)
                        right_note = f"<br/><strong>Correct answer ({correct_opt.label}):</strong> {correct_opt.text}" if correct_opt else ""
                        st.markdown(
                            f'<div class="vcd-feedback-err"><strong>⚠️ Misconception spotted:</strong> {chosen_opt.explanation}{right_note}</div>',
                            unsafe_allow_html=True,
                        )
        q_act1, _ = st.columns([1.4, 3.6])
        if q_act1.button("↻ New Quiz Questions", key="regen_quiz", use_container_width=True):
            _trigger_regen("quiz")
        _render_feedback_bar("quiz", pack.request_id)

    # TAB 5: Flashcards & Key Terms
    with tab_fc:
        if ext.key_terms:
            render_chips([(t, "lilac") for t in ext.key_terms])
        fc_cols = st.columns(2)
        for i, fc in enumerate(pack.flashcards):
            with fc_cols[i % 2]:
                st.markdown(
                    f'<div class="vcd-flashcard" style="margin-bottom:0.65rem;">'
                    f'<div class="vcd-fc-front">{fc.front}</div>'
                    f'<div class="vcd-fc-back">{fc.back}</div>'
                    f'</div>',
                    unsafe_allow_html=True,
                )

    # Export & Transparency Footer
    st.write("")
    exp_col1, exp_col2 = st.columns([1.5, 3])
    md_sheet = export_study_sheet_md(pack)
    exp_col1.download_button(
        "⬇ Download Study Sheet (.md)",
        data=md_sheet,
        file_name=f"{ext.topic.lower().replace(' ', '_')[:40]}_study_sheet.md",
        mime="text/markdown",
        use_container_width=True,
    )
    models_str = ", ".join(pack.models_used[:3])
    exp_col2.caption(f"Request ID: `{pack.request_id}` · Generated in `{pack.elapsed_seconds}s` · Models: `{models_str}` · Verify important facts against your textbook.")
else:
    st.markdown(
        """
        <div class="vcd-card cream" style="text-align:center; padding: 2.2rem 1.25rem; margin-top: 0.5rem;">
            <div style="font-size:1.5rem; margin-bottom:0.35rem; color:#E85D3F;">◈</div>
            <div class="vcd-card-title">Ready to deconstruct your next topic</div>
            <p class="vcd-hero-sub" style="max-width:500px; margin:0.25rem auto 0 auto;">
                Pick a sample topic above, enter any question/image/PDF, or click <strong>Try Instant Demo</strong> to explore the full study pack right away.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

# Floating Mobile Navigation Dock (hidden on desktop)
render_mobile_dock()
