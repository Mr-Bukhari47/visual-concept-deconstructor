"""Visual Concept Deconstructor — Studyloop-inspired Emerald-Dark Streamlit App."""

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
from src import llm_client as _llm_client
if not hasattr(_llm_client, "get_all_provider_keys"):
    import importlib
    _llm_client = importlib.reload(_llm_client)
MultiModelClient = _llm_client.MultiModelClient
discover_free_models = _llm_client.discover_free_models
get_api_credentials = _llm_client.get_api_credentials
get_all_provider_keys = _llm_client.get_all_provider_keys
from src.mermaid_utils import render_mermaid_html, sanitize_mermaid, validate_mermaid
from src.pipeline import (
    build_demo_study_pack,
    export_study_sheet_md,
    regenerate_component,
    run_full_pipeline,
)
from src.schemas import ConceptItem, StudyPack
from src.ui import (
    THEMES,
    get_theme_tokens,
    inject_custom_css,
    render_brand_header,
    render_chips,
    render_hero,
    render_kpi_row,
)

st.set_page_config(
    page_title="Visual Concept Deconstructor",
    page_icon="assets/logo.svg",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# --- Session State Initialization ---
defaults = {
    "study_pack": None,
    "analyzed_count": 0,
    "quiz_answers": {},
    "feedback_log": [],
    "api_key_override": "",
    "last_input_text": "",
    "active_view": "workspace",       # "workspace" | "pack" | "themes" | "models"
    "pack_section": "Explanation",    # "Explanation" | "Diagram" | "Analogy" | "Quiz" | "Flashcards"
    "preferred_model": "Auto (Qwen-first free)",
    "language": AUTO_OPTION,
    "level": AUTO_OPTION,
    "subject": AUTO_OPTION,
    "analogy_style": AUTO_OPTION,
    "theme_id": "emerald",
    "color_mode": "dark",             # "dark" | "light"
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v

inject_custom_css(theme_id=st.session_state.theme_id, mode=st.session_state.color_mode)
tokens = get_theme_tokens(st.session_state.theme_id, st.session_state.color_mode)

all_provider_keys = get_all_provider_keys(st.session_state.api_key_override)
active_key, active_provider = get_api_credentials(st.session_state.api_key_override)
if all_provider_keys:
    prov_names = " + ".join(p.title() for p in all_provider_keys.keys())
    status_label = f"{prov_names} · Auto-Fallback Live"
else:
    status_label = "Demo Ready · Add Key in Models"
pack: StudyPack | None = st.session_state.study_pack

# --- Brand Header ---
render_brand_header(
    status_label=status_label,
    analyzed_count=st.session_state.analyzed_count,
    theme_id=st.session_state.theme_id,
    mode=st.session_state.color_mode,
)

# --- REAL Clickable Top Navigation + Themes Button + Light/Dark Toggle ---
nav1, nav2, nav3, nav4, nav_mode = st.columns([1.15, 1.25, 1.0, 1.05, 0.72])
if nav1.button(
    "✦ Workspace",
    type="primary" if st.session_state.active_view == "workspace" else "secondary",
    use_container_width=True,
    key="nav_workspace",
):
    st.session_state.active_view = "workspace"
    st.rerun()

pack_label = "◈ Study Pack" if pack else "◈ Demo Pack"
if nav2.button(
    pack_label,
    type="primary" if st.session_state.active_view == "pack" else "secondary",
    use_container_width=True,
    key="nav_pack",
):
    if pack is None:
        st.session_state.study_pack = build_demo_study_pack()
        st.session_state.quiz_answers = {}
        st.session_state.analyzed_count += 1
    st.session_state.active_view = "pack"
    st.rerun()

if nav3.button(
    "🎨 Themes",
    type="primary" if st.session_state.active_view == "themes" else "secondary",
    use_container_width=True,
    key="nav_themes",
):
    st.session_state.active_view = "themes"
    st.rerun()

if nav4.button(
    "⚙ Models",
    type="primary" if st.session_state.active_view == "models" else "secondary",
    use_container_width=True,
    key="nav_models",
):
    st.session_state.active_view = "models"
    st.rerun()

mode_btn_label = "☀️ Light" if st.session_state.color_mode == "dark" else "🌙 Dark"
if nav_mode.button(mode_btn_label, use_container_width=True, key="toggle_color_mode"):
    st.session_state.color_mode = "light" if st.session_state.color_mode == "dark" else "dark"
    st.rerun()


# --- Helper Actions ---
def _render_feedback_bar(section: str, pack_id: str) -> None:
    c1, c2, _ = st.columns([1, 1.15, 2.85])
    if c1.button("👍 Helpful", key=f"up_{pack_id}_{section}", use_container_width=True):
        st.session_state.feedback_log.append({"request_id": pack_id, "section": section, "vote": "up"})
        st.toast("Thanks! Marked helpful.")
    if c2.button("👎 Needs work", key=f"dn_{pack_id}_{section}", use_container_width=True):
        st.session_state.feedback_log.append({"request_id": pack_id, "section": section, "vote": "down"})
        st.toast("Feedback recorded!")


def _trigger_regen(component: str, simplify: bool = False) -> None:
    current: StudyPack | None = st.session_state.study_pack
    if not current:
        return
    if not active_key:
        st.warning("Open **Models & Settings** above to paste your free OpenRouter API key for live regeneration.")
        return
    with st.spinner(f"Regenerating {component}…"):
        try:
            client = MultiModelClient(
                api_key=active_key,
                preferred_model=st.session_state.preferred_model,
                provider=active_provider,
                extra_keys=all_provider_keys,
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
            st.session_state.study_pack = updated
            if component == "quiz":
                st.session_state.quiz_answers = {}
            st.rerun()
        except Exception as exc:
            st.error(f"Regeneration failed: {exc}")


# =====================================================================
# VIEW 1: WORKSPACE (Studyloop Orb Hero + Ask/Scan/PDF Composer)
# =====================================================================
if st.session_state.active_view == "workspace":
    render_hero()

    with st.container(border=True):
        input_mode = st.radio(
            "Choose input source",
            options=["Question / Text", "Image (Photo)", "PDF Document"],
            horizontal=True,
            label_visibility="collapsed",
        )

        ingested = None
        if input_mode == "Question / Text":
            user_text = st.text_area(
                "Ask anything, paste a question, or drop your class notes",
                value=st.session_state.last_input_text,
                height=125,
                placeholder="e.g. Explain how TCP 3-way handshake works with a diagram… or paste a textbook paragraph.",
            )
            st.session_state.last_input_text = user_text
            if user_text.strip():
                ingested = validate_text_input(user_text)

            # Quick Sample Chips (like Ref 2 Study Buddy)
            sc1, sc2, sc3, sc4 = st.columns([1.15, 1.15, 1.15, 0.8])
            sample_items = list(SAMPLE_PASSAGES.items())
            for col, (s_title, s_text) in zip((sc1, sc2, sc3), sample_items):
                short_name = s_title.split(":")[0]
                if col.button(f"Sample: {short_name}", use_container_width=True, key=f"sample_{short_name}"):
                    st.session_state.last_input_text = s_text
                    st.rerun()
            if sc4.button("Clear", use_container_width=True, key="clear_txt"):
                st.session_state.last_input_text = ""
                st.rerun()

        elif input_mode == "Image (Photo)":
            uploaded_img = st.file_uploader(
                "Upload a textbook page, handwritten note, or question screenshot (JPG/PNG/HEIC, up to 200 MB)",
                type=ALLOWED_IMAGE_TYPES,
            )
            if uploaded_img is not None:
                raw = uploaded_img.getvalue()
                st.image(raw, caption=f"Preview: {uploaded_img.name}", width=340)
                ingested = process_image_bytes(raw, filename=uploaded_img.name)

        else:
            uploaded_pdf = st.file_uploader(
                "Upload a study PDF (up to 200 MB, first 15 pages analyzed for fast AI response)",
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

        # Auto-detect dropdown row
        c1, c2, c3, c4 = st.columns(4)
        st.session_state.language = c1.selectbox(
            "Language", LANGUAGES, index=LANGUAGES.index(st.session_state.language)
        )
        st.session_state.level = c2.selectbox(
            "Study Level", STUDY_LEVELS, index=STUDY_LEVELS.index(st.session_state.level)
        )
        st.session_state.subject = c3.selectbox(
            "Subject", SUBJECTS, index=SUBJECTS.index(st.session_state.subject)
        )
        st.session_state.analogy_style = c4.selectbox(
            "Analogy Style", ANALOGY_STYLES, index=ANALOGY_STYLES.index(st.session_state.analogy_style)
        )

        # Primary Action Buttons
        b1, b2 = st.columns([2.2, 1])
        run_clicked = b1.button(
            "✦ Deconstruct & Generate Study Pack", type="primary", use_container_width=True
        )
        demo_clicked = b2.button("Try Instant Demo", use_container_width=True)

    # Quick Action Pills (Ref 4 Studyloop style — all REAL clickable!)
    qa1, qa2, qa3 = st.columns(3)
    if qa1.button("📖 Explain a concept", use_container_width=True, key="qa_exp"):
        if pack is None:
            st.session_state.study_pack = build_demo_study_pack()
            st.session_state.analyzed_count += 1
        st.session_state.pack_section = "Explanation"
        st.session_state.active_view = "pack"
        st.rerun()
    if qa2.button("🎯 Quiz me", use_container_width=True, key="qa_quiz"):
        if pack is None:
            st.session_state.study_pack = build_demo_study_pack()
            st.session_state.analyzed_count += 1
        st.session_state.pack_section = "Quiz"
        st.session_state.active_view = "pack"
        st.rerun()
    if qa3.button("🗺️ Visual diagram", use_container_width=True, key="qa_dia"):
        if pack is None:
            st.session_state.study_pack = build_demo_study_pack()
            st.session_state.analyzed_count += 1
        st.session_state.pack_section = "Diagram"
        st.session_state.active_view = "pack"
        st.rerun()

    # Handle Demo & Live Generation
    if demo_clicked:
        st.session_state.study_pack = build_demo_study_pack()
        st.session_state.quiz_answers = {}
        st.session_state.analyzed_count += 1
        st.session_state.pack_section = "Explanation"
        st.session_state.active_view = "pack"
        st.rerun()

    if run_clicked:
        if ingested is None:
            st.warning("Please enter a question/text, upload an image, or upload a PDF first.")
        elif ingested.error:
            st.error(ingested.error)
        elif not active_key:
            st.warning(
                "No OpenRouter API key configured yet. Click **⚙ Models & Settings** above to paste your free "
                "OpenRouter key, or click **Try Instant Demo** to explore the full app immediately."
            )
        else:
            progress_bar = st.progress(5, text="Starting free multi-model pipeline…")
            try:
                client = MultiModelClient(
                    api_key=active_key,
                    preferred_model=st.session_state.preferred_model,
                    provider=active_provider,
                    extra_keys=all_provider_keys,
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
                )
                progress_bar.empty()
                st.session_state.study_pack = new_pack
                st.session_state.quiz_answers = {}
                st.session_state.analyzed_count += 1
                st.session_state.pack_section = "Explanation"
                st.session_state.active_view = "pack"
                st.rerun()
            except Exception as exc:
                progress_bar.empty()
                st.error(f"Couldn't complete generation: {exc}")

    # Continue Learning / Recent Study Pack Summary (Ref 4 bottom row)
    if pack is not None:
        st.markdown("---")
        st.caption("CONTINUE LEARNING")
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
        score_str = f"{correct_q}/{total_q}" if answered_q else "Ready"
        render_kpi_row(
            analyzed_count=st.session_state.analyzed_count,
            concepts_count=len(pack.extraction.concepts),
            quiz_score=score_str,
            elapsed=f"{pack.elapsed_seconds:.1f}s",
        )


# =====================================================================
# VIEW 2: STUDY PACK (Explanation | Diagram | Analogy | Quiz | Cards)
# =====================================================================
elif st.session_state.active_view == "pack":
    if pack is None:
        pack = build_demo_study_pack()
        st.session_state.study_pack = pack

    ext = pack.extraction
    st.markdown(f"### {ext.topic}")
    chips = [
        (ext.detected_subject, "accent"),
        (ext.detected_level, ""),
        (ext.detected_language, ""),
        (f"Intent: {ext.user_intent.title()}", "accent"),
    ]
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

    # Real Clickable Section Switcher (works smoothly on desktop AND phone!)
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
            key=f"sec_{sec}",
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
            if not active_key:
                st.warning("Open **Models & Settings** to add your OpenRouter API key first.")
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
                            api_key=active_key,
                            preferred_model=st.session_state.preferred_model,
                            provider=active_provider,
                            extra_keys=all_provider_keys,
                        )
                        re_pack = run_full_pipeline(
                            client=client,
                            ingested=validate_text_input(edited_text or ext.cleaned_text),
                            language=st.session_state.language,
                            level=st.session_state.level,
                            subject=st.session_state.subject,
                            analogy_style=st.session_state.analogy_style,
                            existing_extraction=updated_ext,
                        )
                        st.session_state.study_pack = re_pack
                        st.session_state.quiz_answers = {}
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
        if a1.button("↻ Regenerate", key="regen_exp", use_container_width=True):
            _trigger_regen("explanation", simplify=False)
        if a2.button("✨ Simplify", key="simp_exp", use_container_width=True):
            _trigger_regen("explanation", simplify=True)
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
        if d1.button("↻ Regenerate Diagram", key="regen_dia", use_container_width=True):
            _trigger_regen("diagram")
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
        if a1.button("↻ New Analogy", key="regen_ana", use_container_width=True):
            _trigger_regen("analogy", simplify=False)
        if a2.button("✨ Simplify", key="simp_ana", use_container_width=True):
            _trigger_regen("analogy", simplify=True)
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
        if q1.button("↻ New Quiz Questions", key="regen_quiz", use_container_width=True):
            _trigger_regen("quiz")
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

    st.markdown("---")
    ex1, ex2 = st.columns([1.5, 3])
    md_sheet = export_study_sheet_md(pack)
    ex1.download_button(
        "⬇ Download Study Sheet (.md)",
        data=md_sheet,
        file_name=f"{ext.topic.lower().replace(' ', '_')[:40]}_study_sheet.md",
        mime="text/markdown",
        use_container_width=True,
    )
    models_str = ", ".join(pack.models_used[:3])
    ex2.caption(
        f"Request ID: `{pack.request_id}` · Time: `{pack.elapsed_seconds}s` · Models: `{models_str}`"
    )


# =====================================================================
# VIEW 3: THEMES (4 Custom Themes + Dark / Light Mode Switcher)
# =====================================================================
elif st.session_state.active_view == "themes":
    st.markdown("### 🎨 Customize Your Theme")
    st.caption("Choose from 4 signature themes inspired by your design references — each works seamlessly in both **Dark** and **Light** mode, including animated orbs, cards, buttons, and Mermaid diagrams.")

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
# VIEW 4: MODELS & SETTINGS (Groq + Gemini + OpenRouter Auto-Fallback)
# =====================================================================
else:
    st.markdown("### ⚙ Models & Settings")
    st.caption("Automatically uses all configured free providers in **Secrets**: **Groq** (`GROQ_API_KEY`), **Google Gemini** (`GEMINI_API_KEY`), and **OpenRouter** (`OPENROUTER_API_KEY`). Images automatically prefer Gemini Flash when connected.")

    with st.container(border=True):
        if all_provider_keys:
            connected_list = " · ".join(f"**{p.title()}** ✅" for p in all_provider_keys.keys())
            st.success(f"Connected providers: {connected_list} (cross-provider fallback enabled).")
        else:
            st.info(
                "No API key configured yet. Add `GROQ_API_KEY` (`gsk_...`) and/or `GEMINI_API_KEY` (`AIza...`) in Streamlit Secrets, or paste one below."
            )

        key_val = st.text_input(
            "Optional session API key override (Groq / Gemini / OpenRouter)",
            value=st.session_state.api_key_override,
            type="password",
            placeholder="gsk_... or AIza... or sk-or-v1-...",
            help="Stored only in your current browser session; never saved to disk.",
        )
        st.session_state.api_key_override = key_val

        display_provider = active_provider or "groq"
        text_models, vision_models = discover_free_models(
            provider=display_provider, api_key=active_key
        )
        model_choices = ["Auto (Qwen-first free)"] + text_models[:15]
        cur_idx = (
            model_choices.index(st.session_state.preferred_model)
            if st.session_state.preferred_model in model_choices
            else 0
        )
        st.session_state.preferred_model = st.selectbox(
            f"Preferred {display_provider.title()} Text Model",
            options=model_choices,
            index=cur_idx,
            help="Auto mode tries Qwen first on Groq/OpenRouter and falls back cleanly across Gemini & other free models.",
        )

        for prov in (all_provider_keys.keys() or [display_provider]):
            t_mods, v_mods = discover_free_models(
                provider=prov, api_key=all_provider_keys.get(prov, "")
            )
            with st.expander(f"{prov.title()} Models — {len(t_mods)} text · {len(v_mods)} vision"):
                st.caption("**Text:** " + ", ".join(f"`{m}`" for m in t_mods[:8]))
                st.caption("**Vision:** " + ", ".join(f"`{m}`" for m in v_mods[:6]))

    with st.container(border=True):
        st.markdown("**Privacy & Safety**")
        st.markdown(
            "- Uploaded photos and PDFs are processed **strictly in memory** and never stored on disk.\n"
            "- All inputs are wrapped in untrusted-data delimiters against prompt injection.\n"
            "- Mermaid diagrams are sanitized against HTML/scripts and always fall back cleanly if invalid."
        )
        if st.session_state.feedback_log:
            st.caption(f"Feedback logged this session: {len(st.session_state.feedback_log)}")
