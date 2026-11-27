# 🧠 BizBrain AI

**Live demo:** https://pooja-bizbrain-ai.streamlit.app/

An AI workspace for students and small teams: chat, writing, document and data tools in one Streamlit app, powered by Google Gemini.

## Features

- **Chat** with three personalities (friendly, professional, witty) and conversation memory
- **Writer** for letters, emails, stories, blog posts and social posts, with one-click download
- **PDF tools**: multi-file text extraction and AI summaries
- **CSV analysis**: instant row, column and missing-value metrics, summary statistics, charts, and natural-language questions about your data
- **Image text extraction** (OCR) for screenshots and scanned notes

## Run locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

Add your key in the sidebar, or set it once in `.streamlit/secrets.toml`:

```toml
GEMINI_API_KEY = "your-key"
```

Free keys: aistudio.google.com

## Stack

Python · Streamlit · Google Gemini API · pandas · pypdf · Pillow · Tesseract

Author: Pooja J
