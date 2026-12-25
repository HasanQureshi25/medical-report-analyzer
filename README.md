<p align="center">
  <img src="assets/banner.svg" alt="Medical Report Analyzer banner" width="100%">
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white" alt="Python 3.10+">
  <img src="https://img.shields.io/badge/OS-Windows%20%7C%20macOS%20%7C%20Linux-475569" alt="Windows, macOS, and Linux">
  <img src="https://img.shields.io/badge/Streamlit-1.69%2B-FF4B4B?logo=streamlit&logoColor=white" alt="Streamlit">
  <img src="https://img.shields.io/badge/LangChain-Core%20%2B%20Ollama-1C3C3C" alt="LangChain">
  <img src="https://img.shields.io/badge/Model-Ollama%20qwen3.5%3A4b-0D9488" alt="Ollama qwen3.5:4b">
  <img src="https://img.shields.io/badge/Pydantic-v2-E92063?logo=pydantic&logoColor=white" alt="Pydantic v2">
  <img src="https://img.shields.io/badge/Tests-7%20passed-22C55E?logo=pytest&logoColor=white" alt="Tests passing">
  <img src="https://img.shields.io/badge/Privacy-100%25%20Local-0F172A" alt="100% Local">
</p>

> **Educational project only — not a diagnostic tool.** Always review lab results with a qualified doctor.

Upload a blood test report (**text PDF, scanned PDF, TXT, PNG, or JPG**). The app extracts every value into a strict schema, checks the numbers **deterministically in Python** (`LOW`, `HIGH`, `normal`, `no range`, `check manually`), explains the results in calm **doctor-style plain English**, and lets you ask follow-up questions or challenge any point — **entirely on your own computer**.

---

## Preview

<p align="center">
  <img src="assets/app-preview.png" alt="Medical Report Analyzer Streamlit UI preview using fake demo data" width="92%">
</p>

*Illustrative UI preview populated with fake demo data (`Hemoglobin`, `RBC Count`, `Platelet Count`, `Fasting Glucose`, `Total Cholesterol`, `HDL Cholesterol`, and `Vitamin D`).*

---

## Key Features

- **Multi-format report input:** Supports text PDFs (`pypdf`), plain `.txt` files, photos (`.png`, `.jpg`, `.jpeg`), and **scanned PDFs** (`pypdfium2` + local vision OCR via `qwen3.5:4b`, capped at 5 pages per PDF).
- **Structured LLM extraction:** Uses LangChain's `ChatPromptTemplate` piped into `ChatOllama.with_structured_output(Report, method="json_schema")` with Pydantic v2 schemas (`LabResult`, `Report`).
- **Deterministic Python flagging:** Compares numeric values, inclusive bounds, `<`/`<=`/`>`/`>=` limits, and Indian/Western comma formats (`1,50,000`) inside [flags.py](flags.py) — never letting the LLM do the math.
- **Calm, doctor-style explanation:** Generates one plain-language summary paragraph (normal vs. flagged values, what they generally measure, and everyday habits to discuss with a doctor) followed by 3 practical questions to ask a doctor — with **no confirmed diagnosis or medicine advice**.
- **Interactive follow-up chat:** Ask questions, clarify terms, or push back on a result using in-memory `st.session_state` chat history (`SystemMessage`, `HumanMessage`, `AIMessage`). Switching or clearing the uploaded file resets the chat immediately.
- **Clean, distraction-free UI:** Raw extracted report text and raw JSON stay hidden from the screen — used internally by the pipeline only.

---

## How It Works

<p align="center">
  <img src="assets/architecture.svg" alt="Local in-memory pipeline architecture diagram" width="100%">
</p>

**In one line:** *the local LLM reads and explains the report, while Python checks the numbers.*

---

## Quickstart

### 1. Prerequisites
Works on **Windows, macOS, and Linux**. You need:
- Python **3.10+** (on macOS/Linux, use `python3` if `python` isn't aliased)
- [Ollama](https://ollama.com/) installed locally:
  - **Windows:** Download the installer from [ollama.com](https://ollama.com/)
  - **macOS:** Download from [ollama.com](https://ollama.com/) or run `brew install ollama`
  - **Linux:** Run `curl -fsSL https://ollama.com/install.sh | sh`

### 2. Start Ollama & pull the local model
```bash
# On Linux/macOS if Ollama isn't already running as a background app:
# ollama serve

# Recommended for laptops / 6 GB VRAM GPUs or Apple Silicon (built-in vision support)
ollama pull qwen3.5:4b

# Optional: larger model if you have more VRAM/unified memory
# ollama pull qwen3.5:9b
```

### 3. Install dependencies
```bash
git clone https://github.com/HasanQureshi25/medical-report-analyzer.git
cd medical-report-analyzer
```

**Windows (PowerShell):**
```powershell
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

**macOS / Linux (Terminal):**
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 4. Run tests & launch the app
```bash
pytest -v
streamlit run app.py
```

The app opens locally at **`http://localhost:8501`**. Upload [`sample_reports/sample_blood_report.txt`](sample_reports/sample_blood_report.txt) (100% synthetic demo data) to try the full pipeline right away.

> **Tip for 6 GB GPUs & Apple Silicon:** [analyzer.py](analyzer.py) defaults to `MODEL = "qwen3.5:4b"`, `num_ctx=8192`, `reasoning=False`, `temperature=0`, and `keep_alive="30m"` so the model stays fast and warm in memory. On Linux, if `localhost` resolves oddly in a container, you can use `address = "127.0.0.1"` in `.streamlit/config.toml`.

---

## Project Structure

```text
medical-report-analyzer/
├── app.py                   # Streamlit UI (upload, table, summary, follow-up chat)
├── analyzer.py              # Report reading, vision OCR, Pydantic schemas, LLM chains
├── flags.py                 # Deterministic Python range-checking logic
├── test_flags.py            # pytest unit tests for flags.py
├── requirements.txt         # Python dependencies
├── .streamlit/config.toml   # Localhost-only, no telemetry, 5 MB upload cap
├── sample_reports/
│   └── sample_blood_report.txt  # Synthetic demo blood test report for quick testing
├── assets/
│   ├── banner.svg           # README hero banner
│   ├── architecture.svg     # Local pipeline diagram
│   └── app-preview.png      # UI preview with fake demo data
└── .gitignore               # Excludes venv/, reports/, *.pdf, .env, caches
```

The codebase intentionally stays small and readable: plain functions under 30 lines each, no agents, no LangGraph, no async, and no databases.

---

## Testing

Run the deterministic flagging unit tests with:

```bash
pytest -v
```

Tests in [test_flags.py](test_flags.py) cover:
- Simple hyphenated ranges (`LOW`, `normal`, `HIGH`) and inclusive boundaries
- Range format variants (decimals, spaces, en-dash, `"to"`)
- One-sided limits (`<`, `<=`, `>`, `>=`)
- Indian comma-formatted counts (`1,50,000` in `1,50,000-4,10,000`)
- Missing/blank reference ranges (`no range`)
- Non-numeric results (`"Positive"`), sex-split ranges, and invalid reversed bounds (`check manually`)

---

## Privacy & Security

- **100% local inference:** Runs through Ollama on your own machine — no cloud AI APIs.
- **No disk writes or logging:** Uploaded files are processed in memory (`io.BytesIO`), and chat history lives only in Streamlit's `st.session_state`.
- **Safe Streamlit defaults:** [.streamlit/config.toml](.streamlit/config.toml) sets `gatherUsageStats = false`, `address = "localhost"`, and `maxUploadSize = 5` (MB).
- **No tracing:** LangSmith tracing is kept off (`LANGSMITH_TRACING` is never set).
- **XSS-safe output:** Model text is always rendered with `st.text(...)` — never `unsafe_allow_html`.
- **Prompt-injection boundary:** Report text is wrapped in clear data tags and the model has zero tools.
- **Git hygiene:** `venv/`, `reports/`, `*.pdf`, `.env`, and caches are gitignored. Use only fake or anonymised reports for demos.

---

## Limitations

- **Educational only** — not clinically validated, and not a substitute for professional medical advice.
- Small local models (`qwen3.5:4b`) can occasionally skip a non-numeric row or phrase a category loosely; always cross-check against the original report.
- Scanned PDF vision OCR is capped at **5 pages** per upload to keep VRAM usage and latency reasonable.
- Complex reference ranges (e.g., split by age, sex, or pregnancy stage) are intentionally flagged `check manually`.

---

*Built as a clean, privacy-first project with Python, Streamlit, LangChain, Pydantic, and Ollama.*
