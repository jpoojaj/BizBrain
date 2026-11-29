import io
import pandas as pd
import requests
import streamlit as st
from pypdf import PdfReader
from PIL import Image

st.set_page_config(page_title="BizBrain AI", page_icon="🧠", layout="wide")
st.markdown("""<style>.stApp::before{content:"";position:fixed;top:0;left:0;right:0;bottom:0;z-index:999990;pointer-events:none;background-image:url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='520' height='270'><text x='20' y='150' transform='rotate(-24 260 135)' font-family='Arial,sans-serif' font-size='18' font-weight='700' fill='%23333333' fill-opacity='0.38'>ProjectKits %C2%B7 For demo purposes only</text></svg>")}</style>""", unsafe_allow_html=True)

MODELS = ["gemini-2.5-flash", "gemini-2.0-flash", "gemini-1.5-flash"]
PERSONAS = {
    "Friendly": "You are a warm, encouraging assistant.",
    "Professional": "You are a concise, formal business assistant.",
    "Witty": "You are a helpful assistant with light humor.",
}

st.markdown("""<style>
.hero{padding:1.8rem 2rem;border-radius:18px;background:linear-gradient(135deg,#6C5CE7,#00B8D4);color:#fff;margin-bottom:1.2rem}
.hero h1{margin:0;font-size:2.1rem}.hero p{margin:.3rem 0 0;opacity:.95}
.pjwm{position:fixed;bottom:14px;right:16px;z-index:9999;background:rgba(15,20,36,.82);color:#fff;padding:6px 14px;border-radius:999px;font-size:12.5px;font-weight:600;letter-spacing:.03em;border:1px solid rgba(255,255,255,.25);font-family:Inter,system-ui,Segoe UI,Arial,sans-serif}
</style>
<div class="hero"><h1>🧠 BizBrain AI</h1>
<p>One workspace for chat, writing, documents and data, powered by Google Gemini. · Built by Pooja J</p></div><div class="pjwm">ProjectKits · For demo purposes only</div>""",
unsafe_allow_html=True)


def api_key():
    try:
        k = st.secrets.get("GEMINI_API_KEY")
    except Exception:
        k = None
    return k or st.session_state.get("user_key")


def ask(prompt, system=""):
    key = api_key()
    if not key:
        st.info("Add a Gemini key in the sidebar to use the AI features.")
        return ""
    body = {"contents": [{"parts": [{"text": prompt}]}]}
    if system:
        body["systemInstruction"] = {"parts": [{"text": system}]}
    last = None
    for m in MODELS:
        r = requests.post(
            f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent",
            params={"key": key}, json=body, timeout=90)
        if r.status_code == 200:
            try:
                return r.json()["candidates"][0]["content"]["parts"][0]["text"]
            except (KeyError, IndexError):
                return "No response was returned for that request."
        last = r.status_code
        if last in (401, 403):
            break
    st.error(f"The AI service returned status {last}. Check the key and try again.")
    return ""


with st.sidebar:
    st.header("Settings")
    name = st.text_input("Your name")
    try:
        has_secret = bool(st.secrets.get("GEMINI_API_KEY"))
    except Exception:
        has_secret = False
    if not has_secret:
        st.text_input("Gemini API key (kept for this session only)", type="password", key="user_key")
        st.caption("Free key at aistudio.google.com")
    persona = st.selectbox("Chat personality", list(PERSONAS))

if name:
    st.subheader(f"Hi {name} 👋")

tab_chat, tab_write, tab_pdf, tab_csv, tab_img = st.tabs(
    ["💬 Chat", "✍️ Writer", "📄 PDF", "📊 CSV analysis", "🖼️ Image text"])

with tab_chat:
    if "history" not in st.session_state:
        st.session_state.history = []
    for role, text in st.session_state.history:
        st.chat_message(role).write(text)
    msg = st.chat_input("Ask BizBrain anything")
    if msg:
        st.chat_message("user").write(msg)
        convo = "\n".join(f"{r}: {t}" for r, t in st.session_state.history[-8:])
        reply = ask(f"{convo}\nuser: {msg}", PERSONAS[persona])
        if reply:
            st.chat_message("assistant").write(reply)
            st.session_state.history += [("user", msg), ("assistant", reply)]

with tab_write:
    kind = st.selectbox("Write a", ["Formal letter", "Professional email", "Short story", "Blog post", "Social media post"])
    topic = st.text_area("Topic, purpose or keywords", height=120)
    if st.button("Generate", key="gen") and topic.strip():
        with st.spinner("Writing..."):
            out = ask(f"Write a {kind.lower()} about: {topic}")
        if out:
            st.markdown(out)
            st.download_button("Download .txt", out, file_name="bizbrain_draft.txt")

with tab_pdf:
    files = st.file_uploader("Upload PDFs", type="pdf", accept_multiple_files=True)
    for f in files or []:
        text = "\n".join((p.extract_text() or "") for p in PdfReader(f).pages)
        st.success(f"{f.name}: {len(text.split())} words extracted")
        with st.expander("Extracted text"):
            st.text_area(f.name, text, height=260)
        if st.button(f"Summarize {f.name}", key="s" + f.name) and text.strip():
            with st.spinner("Summarizing..."):
                st.markdown(ask("Summarize this document in 6 bullet points:\n\n" + text[:20000]))

with tab_csv:
    up = st.file_uploader("Upload a CSV", type="csv")
    if up:
        df = pd.read_csv(up, encoding_errors="ignore")
        c1, c2, c3 = st.columns(3)
        c1.metric("Rows", f"{len(df):,}"); c2.metric("Columns", len(df.columns)); c3.metric("Missing cells", int(df.isna().sum().sum()))
        st.dataframe(df.head(100), use_container_width=True)
        num = df.select_dtypes("number")
        if not num.empty:
            st.subheader("Summary statistics")
            st.dataframe(num.describe().T, use_container_width=True)
            col = st.selectbox("Chart a numeric column", num.columns)
            st.bar_chart(num[col].dropna().reset_index(drop=True))
        q = st.text_input("Ask a question about this data")
        if st.button("Analyze", key="an") and q.strip():
            ctx = f"Columns: {list(df.columns)}\nSample:\n{df.head(15).to_string()}\nStats:\n{num.describe().to_string() if not num.empty else ''}"
            with st.spinner("Analyzing..."):
                st.markdown(ask(f"Using this dataset summary, answer: {q}\n\n{ctx}"))

with tab_img:
    imgs = st.file_uploader("Upload images", type=["png", "jpg", "jpeg"], accept_multiple_files=True)
    for f in imgs or []:
        im = Image.open(f)
        st.image(im, caption=f.name, width=360)
        try:
            import pytesseract
            st.text_area("Extracted text", pytesseract.image_to_string(im), height=180, key=f.name)
        except Exception:
            st.caption("Text extraction is available on the hosted app.")

st.caption("Built by Pooja J with Streamlit and Google Gemini.")
