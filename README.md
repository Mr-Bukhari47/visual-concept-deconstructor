# Visual Concept Deconstructor

Turn any **question, textbook photo, or PDF** into a complete, visual, mobile-first study pack:

1. **Adaptive Explanation** — Structured dynamically around what you asked (steps, comparison table, summary, formulas, key takeaways).
2. **Interactive Concept Map (Mermaid)** — Auto-chooses `flowchart`, `mindmap`, `graph`, or `sequenceDiagram` with syntax validation, auto-repair, live code editing, zoom/pan, and SVG download.
3. **Real-World Analogy** — Culturally relatable analogy with an element-to-element mapping table and a *"Where this analogy breaks down"* caveat.
4. **Misconception Quiz** — 3 MCQs targeting common student misconceptions with per-option feedback and score tracking.
5. **Quick Revision Flashcards & Markdown Export** — Plus an editable **HITL Checkpoint** to review extracted text/concepts before re-running.

All dropdowns (**Language**, **Study Level**, **Subject**, **Analogy Style**) include an **Auto-detect** option.

## Powered by Free Multi-Models (Qwen-First)

Uses **OpenRouter** (`https://openrouter.ai/api/v1`) with **automatic live discovery of free `:free` text and vision models**, prioritizing **Qwen** (`qwen/*:free`) and gracefully falling back across other free models if one is rate-limited.

- No API key? Click **Try Instant Demo** to preview the entire experience immediately.

## Local Setup

```bash
pip install -r requirements.txt
streamlit run app.py
```

Optional: create `.streamlit/secrets.toml` (copied from `.streamlit/secrets.toml.example`) and add your OpenRouter key:

```toml
OPENROUTER_API_KEY = "sk-or-v1-your-key-here"
```

## Deploy to Streamlit Community Cloud (via GitHub)

1. Push this project folder to a GitHub repository.
2. Go to [share.streamlit.io](https://share.streamlit.io) and sign in with GitHub.
3. Click **New app**, pick your repository, branch `main`, and set **Main file path** to `app.py`.
4. Open **Advanced settings → Secrets** and add:
   ```toml
   OPENROUTER_API_KEY = "sk-or-v1-your-key-here"
   ```
5. Click **Deploy** — your mobile-friendly web app will be live in ~2 minutes.

## Privacy & Guardrails

- Uploaded images and PDFs are processed **strictly in memory** and never written to disk.
- Untrusted-data delimiters protect prompts from injection attacks.
- Mermaid diagrams are sanitized against HTML/scripts and validated with a deterministic fallback so users never see raw syntax errors.
