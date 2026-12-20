# Visual Concept Deconstructor (Deconstruct AI) — Complete Project Context & PPT Blueprint

> **Purpose of this document:** A complete, single-source-of-truth project dossier covering **why we built Visual Concept Deconstructor, every version and iteration, architecture, AI/RAG pipelines, design system & 4 themes, bug fixes, user instructions, and a ready-to-use 12-slide presentation blueprint** for generating a pitch deck / PPT in Claude.

---

## 1. Executive Summary & Elevator Pitch

- **Product Name:** Visual Concept Deconstructor (**Deconstruct AI**)
- **Hackathon Context:** Aspire Pakistan Mid Hackathon Project (December 2026)
- **Live Web App:** https://visual-concept-deconstructor-new.streamlit.app/
- **GitHub Repository:** https://github.com/Mr-Bukhari47/visual-concept-deconstructor
- **Tech Stack:** Python 3.11+ · Streamlit · Pydantic v2 · Pure-Python Hybrid BM25 RAG · Mermaid.js v11 · Google Gemini (Native REST) + Groq + OpenRouter Multi-Model Engine
- **Elevator Pitch:**
  > *"Paste a paragraph, type a question, snap a textbook page, or upload a PDF (up to 200 MB). In seconds, Deconstruct AI transforms dense study material into an adaptive explanation, an interactive concept map, a culturally relatable analogy, a 3-question misconception quiz, flashcards, and cited RAG follow-up chat."*

---

## 2. Why We Built It (Problem, Vision & Personas)

### The Problem
Students across schools, colleges, and universities (especially exam-prep students in Pakistan and globally) face dense textbook chapters, abstract theories, and long PDFs—often cramming late at night with no tutor. Existing AI tools either dump generic text summaries or encourage passive copy-pasting without verifying whether the student truly understands the relationships between ideas.

### Our Vision & Differentiator
Most study tools **summarize or memorize**. **Visual Concept Deconstructor restructures content into visual, relatable, and testable knowledge**, combining **five linked learning modalities** from a single grounded extraction:
1. **Adaptive Explanation** — Tailored dynamically to the student's intent (`explain`, `solve`, `compare`, `summarize`, `derive`, `analyze`) rather than a rigid template.
2. **Interactive Concept Map (Mermaid)** — Shows *structure* (processes, hierarchies, cause-and-effect) with zoom, pan, live code editing, and SVG download.
3. **Real-World Analogy** — Gives *intuition* via culturally familiar examples (kitchen, cricket match, factory, solar bakery) with an element-to-element mapping table AND a **"Where this analogy breaks down"** caveat so analogies never create new misconceptions.
4. **3-Question Misconception Quiz** — Checks *understanding* by targeting realistic student misconceptions (identify incorrect statement, distinguish similar concepts, apply to a scenario) with immediate per-option feedback—not rote recall.
5. **Flashcards + Conversational Follow-Up + Hybrid RAG** — Students can ask unlimited follow-up questions in the same ChatGPT/Claude-style thread, upload multi-page PDFs (up to 200 MB) into the session Knowledge Base, and get page-cited answers.

### Target Personas (from PRD)
| Persona | Profile | Core Pain Point | How Deconstruct AI Helps |
| :--- | :--- | :--- | :--- |
| **Ayesha** | 16–18, Secondary / Inter Science | Dense Biology/Physics paragraphs, night-before cramming, no tutor | Snaps a textbook photo → gets flowchart + analogy + misconception quiz in < 30s |
| **Hamza** | 19–23, CS / Engineering University | Abstract theory (OS scheduling, pointers, thermodynamics), long lecture PDFs | Uploads 200 MB lecture PDF → RAG-grounded explanation, diagrams & follow-up Q&A |
| **Sana** | 15–20, History / Social Studies | Complex cause-and-effect chains & timelines hard to retain | Turns dense history chapters into visual cause-effect flowcharts & revision cards |
| **Mr. Tariq** | Secondary / Academy Tutor | Explaining the same tricky concepts repeatedly | Generates instant visual diagrams, analogies, and downloadable `.md` study sheets |

---

## 3. Complete Version-by-Version Evolution History

Every iteration was built iteratively, tested, and shipped continuously to GitHub → Streamlit Community Cloud:

| Version | Commit / Milestone | Key Changes & Why |
| :--- | :--- | :--- |
| **v0.1** | PRD Analysis | Analyzed the 17-page *Product Requirements Document (v1.0)* defining P0/P1/P2 scope, guardrails, unit economics (< \$0.03/run), and AI quality targets. |
| **v1.0** | `f42a42c` — Initial MVP | Built modular Streamlit app (`app.py`, `src/config.py`, `src/schemas.py`, `src/ingest.py`, `src/llm_client.py`, `src/mermaid_utils.py`, `src/pipeline.py`, `src/ui.py`) with text/image/PDF input, `Auto-detect` dropdowns, parallel generation, Mermaid validator/repair/fallback, HITL editor, `.md` export, and zero-key Instant Demo. |
| **v1.1** | `d2518ad` — GitHub & Streamlit Cloud | Connected `origin` (`Mr-Bukhari47/visual-concept-deconstructor`), resolved initial README merge, and deployed live on Streamlit Community Cloud. |
| **v1.2** | `7783aeb` — Google Stitch Redesign | Created Google Stitch project (`9529468018878812779`) generating `DESIGN.md`, Desktop (`1440×900`) & Mobile (`390×884`) screens, and our custom **neural-prism SVG logo** (`assets/logo.svg`). |
| **v1.3** | `58465c5` — Studyloop Emerald-Dark Overhaul | Synthesized 4 AI Study Assistant Dribbble references (Studyloop AI Tutor, Ask-Scan-Solve, Virtual Study Buddy, Authly). Replaced static HTML nav pills with real interactive Streamlit controls and resolved dark/light text collisions. |
| **v1.4** | `e322e02` — 4 Custom Themes + 200 MB Uploads | Added dedicated **`🎨 Themes`** customizer with **4 signature Dark/Light themes**, smooth GPU-accelerated CSS animations (floating glowing orb, orbital ring, hover lift, `prefers-reduced-motion`), and upgraded Image/PDF upload limits from 8–10 MB to **200 MB**. |
| **v1.5** | `4e4495c` → `c20ff7f` — Groq + Gemini + OpenRouter Multi-Model | Added automatic provider detection (`GROQ_API_KEY`, `GEMINI_API_KEY`, `OPENROUTER_API_KEY`), live model discovery, cross-provider fallback, and hot-reload module guards (`f010a5c`). |
| **v1.6** | `ba2fcc3` — ChatGPT-Style UI & Hybrid BM25 RAG | Rebuilt layout into a ChatGPT/Claude-style sidebar (Recent Chats, `＋ New Chat`, `＋ RAG`, Model Selector, integrated server keys with NO user API-key bar). Implemented pure-Python **Hybrid BM25 + Exact-Phrase RAG** (`src/rag.py`) indexing up to 120 pages/PDF with `[Page N]` citations. |
| **v1.7** | `7de6b29` → `c6bc7f4` → `f2d97ca` — API & CSS Hardening | Fixed stale signature reloads (`inspect.signature`), fixed f-string CSS brace `NameError`, switched Google Gemini to its **native `v1beta/models/{model}:generateContent` REST API** (fixing 404s), and enabled Groq JSON mode + repair. |
| **v1.8** | `272e1b3` — Multi-Turn Follow-Up Intelligence | Upgraded from single-turn replacement to full **multi-turn ChatGPT/Claude threads**: preserves all earlier messages, runs smart selective `answer_followup()` (only adds a diagram or quick quiz when relevant), and appends proactive AI tutor follow-up questions + clickable chips. |
| **v1.9** | `9944042` → `4b2808e` — Gemini 3.x/4.x & Mobile Upload Fix | Filtered deprecated Gemini 1.x/2.0/2.5 models in favor of active **Gemini 3.x / 4.x** models; replaced `st.popover` with an inline persistent **`＋ Attach`** tray (`st.session_state.staged_attachment`) so iOS Safari & Android Chrome uploads never vanish. |
| **v2.0** | `caee9f6` → `0cdcef0` → `aaf3da5` — Final Browser-Verified Production Release | Audited live app in real browser across Dark & Light modes (`visual-concept-deconstructor-new.streamlit.app`). Fixed every Light-mode BaseWeb contrast issue (textarea, placeholder, secondary buttons, inline code pills, BaseWeb selectboxes/dropdown portals, unselected radio circles, off-state toggle, sidebar `<<`/`>>` arrows, GitHub icon filter), built a dedicated non-overlapping top header bar (`3.5rem` fixed header + offset `stMain`), aligned Dark & Light Mermaid diagrams via `theme: 'base'`, added multi-language Unicode/RTL Mermaid support (Urdu, Arabic, Hindi, Chinese, Roman Urdu + Noto fonts), upgraded deterministic script language detection, and balanced 2-column CSS Grid flashcards. |

---

## 4. Technical Architecture

```mermaid
flowchart TD
    UI["ChatGPT-Style Streamlit UI (app.py + src/ui.py)"] --> IN["In-Memory Ingestion (src/ingest.py): Text, 200MB Photo, 200MB PDF"]
    IN --> RAG["Hybrid BM25 + Phrase RAG Index (src/rag.py): 120 pages, Page Citations"]
    IN --> PIPE["AI Orchestration Pipeline (src/pipeline.py)"]
    RAG --> PIPE
    PIPE --> LLM["Multi-Model Router (src/llm_client.py): Gemini 3.x/4.x Native REST · Groq Qwen/Llama · OpenRouter"]
    PIPE --> EX["1. Concept & Language Extraction (JSON)"]
    EX --> PAR["Parallel Generation (ThreadPoolExecutor)"]
    PAR --> EXP["Adaptive Explanation"]
    PAR --> DIA["Multi-Language Mermaid Validator + Repair + Fallback (src/mermaid_utils.py)"]
    PAR --> ANA["Real-World Analogy + Mapping + Caveat"]
    PAR --> QZ["3-Question Misconception Quiz"]
    PIPE --> FUP["Multi-Turn Smart Follow-Up Tutor (answer_followup)"]
```

### File-by-File Map
| File | Role |
| :--- | :--- |
| `app.py` | Main Streamlit entry point: ChatGPT-style sidebar, chat history, multi-turn thread renderer, inline `＋ Attach` tray, Themes customizer, HITL concept editor, `.md` export |
| `src/ui.py` | 4-theme × Dark/Light design system, custom SVG logo generator, BaseWeb contrast overrides, non-floating top header CSS, animated orb, responsive mobile CSS, 2-col flashcard grid |
| `src/llm_client.py` | Unified 3-provider router (Gemini native REST, Groq OpenAI-compat JSON mode, OpenRouter `:free`), thread-safe live model discovery, exact-model-first routing, smart task auto-switching |
| `src/pipeline.py` | Safety delimiters, deterministic language/script detection (`Urdu`, `Roman Urdu`, `Arabic`, `Hindi`, `Chinese`, `English`), concept extraction, 4-way parallel generation, `answer_followup()`, per-component regeneration, Markdown study sheet export, Instant Demo |
| `src/rag.py` | Zero-bloat pure-Python `SessionRAGIndex`: overlapping chunker preserving `[Page N]`, BM25 + exact-phrase hybrid scorer, instant top-K retrieval |
| `src/mermaid_utils.py` | Multi-language Mermaid sanitizer (forces ASCII node IDs & double-quoted Unicode labels), structural validator, deterministic JSON fallback, themed interactive HTML/SVG viewer with Noto Arabic/Devanagari fonts & zoom/pan/download |
| `src/ingest.py` | Strict in-memory validation & processing: text (up to 12,000 chars), images (up to 200 MB, HEIC/PNG/JPG/WEBP downscaled to 1,600px), PDFs (up to 200 MB, up to 120 pages extracted for RAG) |
| `src/schemas.py` | Pydantic v2 contracts (`ExtractionResult`, `ExplanationResult`, `DiagramResult`, `AnalogyResult`, `QuizResult`, `FollowupReply`, `RagCitation`, `StudyPack`) |
| `src/config.py` | Dropdown options (`Auto-detect` + 9 languages, 3 study levels, 9 subjects, 6 analogy styles), upload limits (200 MB), 3 built-in sample passages |
| `assets/logo.svg` | Custom geometric neural-prism app icon & browser favicon |
| `.streamlit/config.toml` | Streamlit theme base & `maxUploadSize = 200` |
| `requirements.txt` | Clean dependency pins (`streamlit`, `openai`, `pydantic`, `Pillow`, `pypdf`, `httpx`, `pillow-heif`) |

---

## 5. Multi-Model AI & RAG System Deep Dive

### Smart Model Selection & Auto-Switch
- **Integrated Server-Side Keys:** API keys live strictly in Streamlit Cloud Secrets (`GEMINI_API_KEY`, `GROQ_API_KEY`, `OPENROUTER_API_KEY`). End-users never see an API key input bar—only clean `Integrated: Gemini ✓ · Groq ✓` status badges.
- **Exact Selection Honored:** Users can pick any live model across all connected providers (`Gemini · gemini-3.8-flash`, `Groq · llama-3.3-70b-versatile`, `Groq · qwen/qwen3-32b`, etc.) and that exact model is executed first.
- **`Auto (Smart Switch · Best per task)` Mode:**
  - **Image / Vision OCR:** Prioritizes **Gemini 3.x/4.x Flash** (strongest free multimodal vision) → Groq Vision → OpenRouter Vision.
  - **Fast Diagrams / Explanations / Analogies:** Prioritizes **Groq (Llama 3.3 / Qwen)** → Gemini → OpenRouter.
  - **Concept Extraction / Quiz Reasoning:** Prioritizes **Gemini** → Groq → OpenRouter.
  - Up to 12 fallback attempts across providers so temporary `429` rate limits never break the student's session.

### Hybrid BM25 + Phrase RAG Engine
- Designed specifically for fast, zero-crash cloud hosting (no PyTorch / FAISS cold-start bloat).
- Uploading any PDF (via sidebar `＋ RAG` or main composer `＋ Attach`) splits up to 120 pages into 750-char overlapping chunks (`140`-char overlap) tagged with exact `[Page N]` labels.
- At query time, BM25 IDF/TF scoring + exact multi-word phrase boost retrieves the top 4 passages, passes them as grounded context, and displays expandable **📚 RAG Grounded Sources** with page numbers and relevance scores.

---

## 6. Design System, Themes & UX Engineering

### Inspiration Synthesis
Synthesized from 6 Dribbble EdTech references + Google Stitch (`DESIGN.md`):
- **Studyloop AI Tutor Dashboard:** Deep obsidian-forest focus canvas, glowing emerald orb centerpiece, centered prompt composer, dark KPI progress cards.
- **Ask-Scan-Solve & Virtual Study Buddy:** Electric lime Q&A chips, glowing study buddy orb, clean step-by-step answer cards.
- **Authly / Nixtio & Anastasia EdTech:** Warm editorial cream & coral energy, soft lavender/mint pastel geometry, clean pill controls.

### 4 Customizable Themes — Complete Color Structure (Dark & Light Token Matrix)

Every theme defines 22 semantic tokens in `src/ui.py` (`THEMES[theme_id][mode]`), mapped to CSS custom properties (`--bg-canvas`, `--surface-1..3`, `--border-subtle`, `--border-accent`, `--accent`, `--accent-bright`, `--accent-soft`, `--accent-ink`, `--warn*`, `--ok*`, `--text*`, plus Mermaid diagram tokens `mermaid_bg`, `mermaid_node`, `mermaid_edge_bg`):

#### 1. Studyloop Emerald *(Default — Obsidian & Luminous Mint)*
| Token | Dark Mode | Light Mode | Role |
| :--- | :--- | :--- | :--- |
| `bg` | `#090E0C` | `#F4FAF7` | Main canvas background |
| `surface_1` / `surface_2` / `surface_3` | `#101714` / `#151F1B` / `#1C2A24` | `#FFFFFF` / `#EDF6F1` / `#DFF0E7` | Cards, inputs/buttons, hover elevation |
| `accent` / `accent_bright` | `#10B981` / `#34D399` | `#059669` / `#047857` | Primary buttons, active pills, diagram arrows |
| `accent_soft` / `accent_ink` | `rgba(16,185,129,0.15)` / `#042819` | `#E4F7EE` / `#FFFFFF` | Accent card wash / primary button text |
| `text` / `text_sec` / `text_muted` | `#F3FAF6` / `#A9C2B6` / `#7C968A` | `#0E1F18` / `#314C40` / `#587367` | Primary, secondary, and caption text |
| `warn` / `ok_text` | `#FB7185` / `#D1FAE5` | `#DC2626` / `#065F46` | Misconception / caveat & correct quiz badges |
| `mermaid_bg` / `mermaid_node` | `#0B120F` / `#13231C` | `#F7FCF9` / `#E5F6ED` | Diagram dotted viewport & concept node fill |

#### 2. Editorial Coral *(Warm Cream, Coral & Amber — Anastasia & Stitch `DESIGN.md`)*
| Token | Dark Mode | Light Mode |
| :--- | :--- | :--- |
| `bg` | `#12100E` | `#FCF9F4` |
| `surface_1` / `surface_2` / `surface_3` | `#1A1714` / `#231F1B` / `#2E2823` | `#FFFFFF` / `#F4EFE7` / `#EAE2D7` |
| `accent` / `accent_bright` | `#E85D3F` / `#FB8467` | `#E85D3F` / `#C84327` |
| `text` / `text_sec` / `text_muted` | `#FAF5EF` / `#D1C5B9` / `#9A8E83` | `#18181B` / `#47433E` / `#6E6862` |
| `mermaid_bg` / `mermaid_node` | `#151210` / `#261E19` | `#FFFDF9` / `#FFEDE9` |

#### 3. Lime Ask & Solve *(Crisp Electric Lime — Ask-Scan-Solve & Study Buddy)*
| Token | Dark Mode | Light Mode |
| :--- | :--- | :--- |
| `bg` | `#0D110C` | `#F7FBF3` |
| `surface_1` / `surface_2` / `surface_3` | `#141A13` / `#1B231A` / `#242E22` | `#FFFFFF` / `#EEF5E8` / `#E1ECD8` |
| `accent` / `accent_bright` | `#84CC16` / `#A3E635` | `#65A30D` / `#4D7C0F` |
| `text` / `text_sec` / `text_muted` | `#F5FAF0` / `#BAC9B0` / `#87987E` | `#1A2412` / `#3E5030` / `#607353` |
| `mermaid_bg` / `mermaid_node` | `#0F140E` / `#1C2717` | `#FAFDF7` / `#ECFCCB` |

#### 4. Aura Mint & Lilac *(Twilight Aqua & Lavender — Authly & Nixtio)*
| Token | Dark Mode | Light Mode |
| :--- | :--- | :--- |
| `bg` | `#0E0D17` | `#F5F3FA` |
| `surface_1` / `surface_2` / `surface_3` | `#151423` / `#1D1B2E` / `#27243D` | `#FFFFFF` / `#EDE9F7` / `#E1DAF0` |
| `accent` / `accent_bright` | `#2DD4BF` / `#5EEAD4` | `#0D9488` / `#7C3AED` |
| `text` / `text_sec` / `text_muted` | `#F5F3FF` / `#C4BEDB` / `#8F88AD` | `#1A152E` / `#443B63` / `#6B618C` |
| `mermaid_bg` / `mermaid_node` | `#11101C` / `#1F1B36` | `#FAF9FD` / `#EDE9FE` |

---

## 6B. Complete Data Schemas (`src/schemas.py`)

Every LLM response is validated strictly against Pydantic v2 schemas before reaching the UI:

```python
ConceptItem        # id (ASCII snake_case), label (<6 words), definition, evidence_span
RelationshipItem   # source (concept id), relation (verb phrase), target (concept id)
ExtractionResult   # is_educational, refusal_reason, detected_language, detected_subject,
                   # detected_level, topic, user_intent, cleaned_text, concepts[], relationships[], key_terms[]

ExplanationSection # heading, content (Markdown), style (summary|steps|comparison|formula|takeaway|detail)
ExplanationResult  # headline (one-line direct answer), sections[], key_takeaways[]

DiagramResult      # diagram_type (flowchart|mindmap|graph|sequenceDiagram), mermaid_code,
                   # caption, used_fallback, model_used

AnalogyMapping     # real_world, concept
AnalogyResult      # title, analogy_text (60-120 words), style_used, mappings[], breaks_down (caveat)

QuizOption         # label (A-D), text, is_correct, explanation
QuizQuestion       # skill (identify_incorrect|distinguish_concepts|apply_scenario),
                   # misconception_targeted, question, options[4], related_concept_id
QuizResult         # questions[3]

FlashcardItem      # front, back
RagCitation        # source_name, page_label, snippet, score

FollowupReply      # reply_id, user_prompt, answer_markdown, mermaid_code (optional),
                   # quick_quiz (optional QuizQuestion), tutor_question, suggested_followups[],
                   # rag_citations[], model_used, elapsed_seconds

StudyPack          # request_id, user_prompt, extraction, explanation, diagram, analogy,
                   # quiz, flashcards[], tutor_question, suggested_followups[],
                   # rag_citations[], models_used[], elapsed_seconds, is_demo
```

---

## 6C. UI Component & HTML/SVG Markup Structure (`src/ui.py`, `src/mermaid_utils.py`, `assets/logo.svg`)

### Custom Neural-Prism SVG Logo (`assets/logo.svg` & `build_logo_svg()`)
- `40×40` rounded obsidian badge (`rx="12"`, dynamic theme border stroke) containing a soft glowing circle, geometric triangle prism, diagonal accent beam, and 3 interconnected concept nodes (`accent_bright`, `#F8FAFC`, `accent`). Used in browser favicon, sidebar header, and top brand bar.

### Semantic HTML/CSS Markup Classes
| Component | Markup Classes | Purpose & Behavior |
| :--- | :--- | :--- |
| **Dedicated Top Bar** | `header[data-testid="stHeader"]` + `section[data-testid="stMain"]` | Fixed `3.5rem` solid-background header bar; `stMain` offset `margin-top: 3.5rem` so scrolled content never collides with `Fork`/GitHub/`>>`. |
| **Brand Strip** | `.sl-brand-row`, `.sl-brand-left`, `.sl-wordmark`, `.sl-subword`, `.sl-dot`, `.sl-streak-pill` | Dynamic SVG logo, live integrated provider + active theme badge, pulsing dot, and session counter pill. |
| **Animated Orb Hero** | `.sl-hero`, `.sl-orb-wrap`, `.sl-orb` (`::after` dashed ring), `.sl-eyebrow`, `.sl-hero-title` | Floating 3D-lit radial orb (`vcdOrbFloat 4.8s`), spinning orbital ring (`vcdRingSpin 22s`), responsive `clamp()` display heading. |
| **ChatGPT-Style Thread** | `.sl-chat-user`, `.sl-chat-user-meta` | Right-aligned rounded prompt bubble (`18px 18px 4px 18px`) preserving full multi-turn history above every Study Pack & Follow-up card. |
| **Bento KPI & Cards** | `.sl-kpi-grid`, `.sl-kpi`, `.sl-card`, `.sl-card.accent`, `.sl-card.warn`, `.sl-chips`, `.sl-chip` | 4-col desktop / 2-col mobile KPI grid (`tabular-nums`), gradient accent Direct Answer / Analogy cards, warning Caveat cards, pill metadata tags. |
| **Quiz & Flashcards** | `.sl-feedback-ok`, `.sl-feedback-err`, `.sl-fc-grid`, `.sl-flashcard`, `.sl-fc-front`, `.sl-fc-back` | Semantic green/coral instant quiz feedback banners and balanced 2-column CSS Grid flashcards (1-col on mobile `<= 768px`). |
| **Theme Customizer** | `.sl-theme-card`, `.sl-theme-card.active`, `.sl-swatches`, `.sl-swatch` | 4 visual palette preview cards with 4 circular color swatches and one-click live apply. |
| **Interactive Mermaid Frame** | `.frame`, `.toolbar`, `.viewport`, `#diagram-wrap`, `.fallback-flow`, `.fallback-node` | Sandboxed `components.html` iframe with dotted canvas, zoom `−`/`100%`/`+`, **Download SVG**, `theme: 'base'` synced tokens, Noto Arabic/Devanagari fonts, RTL `unicode-bidi: plaintext`, and client-side structured fallback. |

### Typography, Motion & Accessibility
- **Fonts:** `Plus Jakarta Sans` (UI & headings) + `Noto Sans Arabic` & `Noto Sans Devanagari` (multi-language/RTL) + `Source Code Pro` (code/equations).
- **Motion:** GPU-accelerated orb float (`4.8s`), slow dashed orbital ring (`22s`), pulsing live status dot, subtle `vcdFadeUp` card entrances, and full `@media (prefers-reduced-motion: reduce)` support.
- **Responsive Mobile-First:** Collapses cleanly on phones (`<= 768px`), uses a native inline `＋ Attach` tray (fixing mobile browser popover closures), balanced 2-col/1-col flashcard CSS grid, and non-floating top header (`position: absolute`) so GitHub/Fork buttons stay anchored at the top corner and never cover content while scrolling.

---

## 7. Multi-Language & Guardrails

### Language Support (`Auto-detect` + 9 Explicit Languages)
- Supports **English, Urdu, Roman Urdu, Arabic, Hindi, Spanish, French, German, Chinese**.
- Deterministic script detection identifies Urdu (`ٹ ڈ ڑ ے ہ ں پ چ ژ گ`), Arabic, Devanagari (Hindi), Chinese (CJK), and Roman Urdu (`kya`, `hai`, `kaise`, `samjhao`, `batao`, etc.) instantly before calling the LLM, then enforces the resolved language across Concept Extraction, Explanation, Diagram, Analogy, Quiz, and Follow-Ups.
- Mermaid diagrams enforce pure ASCII node IDs (`N1`, `N2`...) + double-quoted Unicode labels + RTL-safe `unicode-bidi: plaintext` + client-side visual fallback so non-English diagrams never crash.

### Privacy, Safety & Reliability Guardrails
- **Zero Disk Persistence:** Uploaded photos and PDFs are processed strictly in RAM and discarded when the session ends (protects student PII & textbook copyright).
- **Prompt Injection Defense:** All untrusted user text/OCR is wrapped inside `<<<USER_SOURCE_DATA>>> ... <<<END_USER_SOURCE_DATA>>>` delimiters with explicit anti-injection system instructions.
- **Mermaid XSS Sanitization:** Strips `<script>`, HTML tags, `javascript:`, and `click` directives; runs `securityLevel: 'strict'`.
- **Human-in-the-Loop (HITL):** Students can inspect & edit extracted text/concepts and re-run outputs; thumbs up/down feedback logs per section.

---

## 8. User Guide & Deployment Instructions

### How to Use the App
1. **Start a Topic:** Type any study question, paste a passage, pick a sample (`Biology`, `CS`, `History`), or tap **`＋ Attach`** to upload a textbook photo or PDF (up to **200 MB**).
2. **Optional Settings:** Leave `Language`, `Study Level`, `Subject`, and `Analogy Style` on **`Auto-detect`**, or override any of them manually.
3. **Explore Your Study Pack:** Switch between **📖 Explanation**, **🗺️ Diagram** (zoom, live-edit Mermaid, Download SVG), **💡 Analogy**, **🎯 Quiz** (instant misconception feedback), and **🗂️ Cards**, or click **⬇ Study Sheet (.md)** to export everything.
4. **Ask Follow-Up Questions:** Type follow-up questions in the same chat—or tap one of the AI's **suggested follow-up buttons**—to get focused, ChatGPT/Claude-style answers below without regenerating the whole Study Pack.
5. **Use RAG & History (Sidebar):** Click **`＋ RAG`** to index textbook PDFs into your Knowledge Base, switch between **Recent Chats**, pick any **AI Model** (or `Auto`), and customize **🎨 Themes** + **☀️ Light / 🌙 Dark** mode.

### Deploying Your Own Copy (Streamlit Community Cloud)
1. Fork or clone `https://github.com/Mr-Bukhari47/visual-concept-deconstructor`.
2. Open [share.streamlit.io](https://share.streamlit.io) → **New app** → select repository, branch `main`, main file `app.py`.
3. Under **Settings → Secrets**, add at least one free API key:
   ```toml
   GEMINI_API_KEY = "AIza..."
   GROQ_API_KEY = "gsk_..."
   ```
4. Click **Deploy** — live in ~60 seconds.

---

## 9. Ready-to-Use 12-Slide PPT Blueprint (Feed Directly to Claude!)

> **Prompt tip for Claude:** *"Using `context.md`, create a visually compelling 12-slide hackathon presentation deck for Visual Concept Deconstructor (Deconstruct AI) using a clean Studyloop Emerald-Dark aesthetic (`#090E0C`, `#10B981`, `#34D399`, `#F3FAF6`)."*

1. **Slide 1 — Title Slide:** *Visual Concept Deconstructor (Deconstruct AI)* — "From Dense Textbooks to Visual Mastery in Under 30 Seconds." Team / Aspire Pakistan Hackathon 2026 + custom neural-prism logo visual.
2. **Slide 2 — The Problem:** Students drown in dense textbooks, long PDFs, and late-night exam cramming without tutors; generic AI tools summarize passively without testing real understanding.
3. **Slide 3 — Target Users & Jobs-to-be-Done:** Introduce **Ayesha** (Inter Biology), **Hamza** (CS University), **Sana** (History), and **Mr. Tariq** (Tutor) + JTBD quote.
4. **Slide 4 — The Solution (5-in-1 Visual Study Pack):** Showcase how one input (Text / Photo / 200 MB PDF) produces Adaptive Explanation + Interactive Mermaid Diagram + Relatable Analogy (with Caveat) + 3-Question Misconception Quiz + Flashcards.
5. **Slide 5 — Live Product Walkthrough (ChatGPT-Style Multi-Turn UX):** Highlight the sidebar chat history, `＋ Attach` mobile-friendly uploader, smart selective follow-up questions (no redundant regeneration), and proactive tutor follow-up chips.
6. **Slide 6 — Under the Hood: System Architecture:** Visual diagram of In-Memory Ingestion → Hybrid BM25 RAG → Parallel 4-Way Generation → Multi-Model Router → Multi-Language Mermaid Validator.
7. **Slide 7 — Smart Multi-Model Engine (Free & Resilient):** Explain how Gemini 3.x/4.x (native REST for Vision & reasoning) + Groq (Qwen/Llama ultra-fast JSON) + OpenRouter auto-switch per task with cross-provider fallback, keeping cost under **\$0.03/run** (and **\$0** on free tiers!).
8. **Slide 8 — Hybrid BM25 RAG for 200 MB Textbooks:** Explain pure-Python BM25 + exact-phrase chunking (up to 120 pages/PDF), `[Page N]` citations, and zero heavy-ML server crashes on Streamlit Cloud.
9. **Slide 9 — Built for Global & Pakistani Students (Multi-Language + Mobile-First):** Highlight `Auto-detect` + 9 languages (including **Urdu & Roman Urdu**), RTL-safe Mermaid diagrams with Noto fonts, and mobile camera upload reliability.
10. **Slide 10 — Personalized Design System (4 Themes × Dark/Light):** Visual palette showcase of **Studyloop Emerald**, **Editorial Coral**, **Lime Ask & Solve**, and **Aura Mint & Lilac** + smooth accessible animations.
11. **Slide 11 — Safety, Privacy & Engineering Rigor:** Transient in-memory processing (zero disk storage of copyrighted photos/PII), prompt-injection delimiters, Mermaid XSS sanitization + deterministic fallback, HITL editing, and live browser QA verification.
12. **Slide 12 — Impact, Roadmap & Live Demo QR:** Recap KPI targets (median < 30s, ≥ 70% helpfulness, 99%+ valid diagrams), v2 roadmap (spaced repetition, curriculum packs, saved accounts), and link/QR to **https://visual-concept-deconstructor-new.streamlit.app/**.
