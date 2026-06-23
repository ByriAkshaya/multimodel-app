import html
import streamlit as st
from llm import ask, MODELS

st.set_page_config(
    page_title="Multi-Model Comparison",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ── Styles + cursor-driven particle background ──────────────────────────────
st.markdown("""
<style>
/* background */
[data-testid="stAppViewContainer"] > .main {
    background: linear-gradient(135deg, #07071a 0%, #110828 55%, #070d1c 100%);
    min-height: 100vh;
}
[data-testid="stHeader"]          { background: transparent !important; }
#MainMenu, footer, [data-testid="stToolbar"] { visibility: hidden; }
[data-testid="stMain"]            { position: relative; z-index: 1; }

/* floating particles */
#particles {
    position: fixed;
    inset: 0;
    pointer-events: none;
    z-index: 0;
    overflow: hidden;
}
.p {
    position: absolute;
    color: #7c3aed;
    pointer-events: none;
    user-select: none;
    transition: transform 0.14s ease-out;
    will-change: transform;
}

/* animated gradient title */
.title {
    text-align: center;
    font-size: 2.8rem;
    font-weight: 900;
    background: linear-gradient(90deg, #a78bfa, #60a5fa, #34d399, #f472b6, #a78bfa);
    background-size: 300% auto;
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    animation: shimmer 6s linear infinite;
    margin: 1.5rem 0 0.3rem;
    letter-spacing: -0.02em;
}
.subtitle {
    text-align: center;
    color: #4b5563;
    font-size: 0.95rem;
    margin-bottom: 2.2rem;
    letter-spacing: 0.04em;
}
@keyframes shimmer { to { background-position: 300% center; } }

/* input labels */
[data-testid="stTextArea"] label,
[data-testid="stMultiSelect"] label { color: #a78bfa !important; font-weight: 600 !important; }

/* textarea */
[data-testid="stTextArea"] textarea {
    background: rgba(255,255,255,0.04) !important;
    border: 1px solid rgba(167,139,250,0.2) !important;
    border-radius: 12px !important;
    color: #e5e7eb !important;
    caret-color: #a78bfa;
    font-size: 0.95rem !important;
}
[data-testid="stTextArea"] textarea:focus {
    border-color: rgba(167,139,250,0.6) !important;
    box-shadow: 0 0 0 3px rgba(167,139,250,0.12) !important;
}

/* button */
[data-testid="stButton"] > button {
    width: 100%;
    background: linear-gradient(135deg, #7c3aed 0%, #2563eb 100%) !important;
    color: #fff !important;
    border: none !important;
    border-radius: 12px !important;
    padding: 0.7rem 2rem !important;
    font-size: 1rem !important;
    font-weight: 700 !important;
    letter-spacing: 0.05em;
    box-shadow: 0 0 24px rgba(124,58,237,0.45);
    transition: box-shadow 0.2s, transform 0.15s !important;
}
[data-testid="stButton"] > button:hover:not(:disabled) {
    box-shadow: 0 0 40px rgba(124,58,237,0.75) !important;
    transform: translateY(-2px);
}
[data-testid="stButton"] > button:disabled { opacity: 0.45 !important; }

/* result cards */
.card {
    background: rgba(255,255,255,0.04);
    backdrop-filter: blur(14px);
    -webkit-backdrop-filter: blur(14px);
    border: 1px solid rgba(167,139,250,0.13);
    border-radius: 18px;
    padding: 1.4rem 1.3rem 1.2rem;
    position: relative;
    overflow: hidden;
    transition: border-color 0.25s, box-shadow 0.25s;
    min-height: 260px;
}
.card:hover {
    border-color: rgba(167,139,250,0.38);
    box-shadow: 0 0 32px rgba(124,58,237,0.12);
}
.card::before {                         /* glow orb in corner */
    content: '';
    position: absolute;
    top: -50px; right: -50px;
    width: 140px; height: 140px;
    background: radial-gradient(circle, rgba(124,58,237,0.18) 0%, transparent 70%);
    border-radius: 50%;
    pointer-events: none;
}
.card-provider {
    font-size: 0.68rem;
    font-weight: 800;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    color: #7c3aed;
    margin-bottom: 0.15rem;
}
.card-model {
    font-size: 0.98rem;
    font-weight: 700;
    color: #c4b5fd;
    margin-bottom: 1rem;
    display: flex;
    align-items: center;
    gap: 0.4rem;
}
.card-answer {
    font-size: 0.88rem;
    line-height: 1.75;
    color: #d1d5db;
    margin-bottom: 1.3rem;
    white-space: pre-wrap;
}
.card-error {
    font-size: 0.82rem;
    color: #fca5a5;
    background: rgba(248,113,113,0.07);
    border: 1px solid rgba(248,113,113,0.18);
    border-radius: 10px;
    padding: 0.75rem 0.9rem;
    margin-bottom: 1.2rem;
    line-height: 1.5;
}
.chips {
    display: flex;
    gap: 0.55rem;
    flex-wrap: wrap;
}
.chip {
    display: inline-flex;
    align-items: center;
    gap: 0.3rem;
    border-radius: 999px;
    padding: 0.28rem 0.75rem;
    font-size: 0.78rem;
    font-weight: 600;
}
.chip-purple {
    background: rgba(167,139,250,0.1);
    border: 1px solid rgba(167,139,250,0.28);
    color: #a78bfa;
}
.chip-green {
    background: rgba(52,211,153,0.08);
    border: 1px solid rgba(52,211,153,0.22);
    color: #34d399;
}
.chip-red {
    background: rgba(248,113,113,0.08);
    border: 1px solid rgba(248,113,113,0.22);
    color: #f87171;
}
hr.styled { border: none; border-top: 1px solid rgba(167,139,250,0.1); margin: 1.8rem 0; }
.note { text-align:center; color:#374151; font-size:0.76rem; margin-top:1.5rem; }
</style>

<div id="particles"></div>
<script>
(function () {
    var symbols = ['⚡','◆','✦','◇','△','○','⬡','✧','⊹','★','⬢','∞','⊕','◉','⟡','⬙','❋','⋄'];
    var container = document.getElementById('particles');
    var items = [];
    for (var i = 0; i < 35; i++) {
        var el = document.createElement('span');
        el.className = 'p';
        el.textContent = symbols[i % symbols.length];
        el.style.left   = (Math.random() * 100) + 'vw';
        el.style.top    = (Math.random() * 100) + 'vh';
        el.style.fontSize = (9 + Math.random() * 16) + 'px';
        el.style.opacity  = (0.04 + Math.random() * 0.13).toFixed(2);
        el.dataset.s = (0.012 + Math.random() * 0.055).toFixed(3);
        container.appendChild(el);
        items.push(el);
    }
    document.addEventListener('mousemove', function (e) {
        var cx = window.innerWidth  / 2;
        var cy = window.innerHeight / 2;
        var dx = e.clientX - cx;
        var dy = e.clientY - cy;
        for (var i = 0; i < items.length; i++) {
            var s = parseFloat(items[i].dataset.s);
            items[i].style.transform = 'translate(' + (dx * s) + 'px,' + (dy * s) + 'px)';
        }
    });
})();
</script>
""", unsafe_allow_html=True)

# ── Header ──────────────────────────────────────────────────────────────────
st.markdown('<div class="title">⚡ Multi-Model Comparison</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="subtitle">✦ Ask one question &nbsp;·&nbsp; compare four open-source LLMs &nbsp;·&nbsp; see speed & cost ✦</div>',
    unsafe_allow_html=True,
)

# ── Inputs ──────────────────────────────────────────────────────────────────
question = st.text_area(
    "Your question",
    placeholder="e.g. What is the biggest risk in large-scale software projects?",
    height=110,
)
selected_models = st.multiselect("Models to compare", options=MODELS, default=MODELS)
compare = st.button("⚡ Compare Models", disabled=not selected_models)

# ── Run ─────────────────────────────────────────────────────────────────────
if compare:
    if not question.strip():
        st.warning("✦ Please enter a question before comparing.")
        st.stop()

    results = {}
    with st.spinner("◆ Querying models — this may take a moment…"):
        for model in selected_models:
            try:
                answer, latency, in_tok, out_tok, cost = ask(question, model)
                results[model] = {"answer": answer, "latency": latency, "cost": cost, "error": None}
            except Exception as e:
                results[model] = {"answer": None, "latency": None, "cost": None, "error": str(e)}

    st.markdown('<hr class="styled">', unsafe_allow_html=True)

    cols = st.columns(len(selected_models), gap="medium")
    for col, model in zip(cols, selected_models):
        r = results[model]
        provider, name = model.split("/", 1)
        with col:
            if r["error"]:
                err = html.escape(r["error"][:220])
                st.markdown(f"""
                <div class="card">
                    <div class="card-provider">{html.escape(provider)}</div>
                    <div class="card-model">🤖 {html.escape(name)}</div>
                    <div class="card-error">⚠ {err}</div>
                    <div class="chips">
                        <span class="chip chip-red">⚡ —</span>
                        <span class="chip chip-red">💎 —</span>
                    </div>
                </div>""", unsafe_allow_html=True)
            else:
                ans = html.escape(r["answer"])
                st.markdown(f"""
                <div class="card">
                    <div class="card-provider">{html.escape(provider)}</div>
                    <div class="card-model">🤖 {html.escape(name)}</div>
                    <div class="card-answer">{ans}</div>
                    <div class="chips">
                        <span class="chip chip-purple">⚡ {r['latency']:.2f}s</span>
                        <span class="chip chip-green">💎 ${r['cost']:.6f}</span>
                    </div>
                </div>""", unsafe_allow_html=True)

    st.markdown(
        '<div class="note">✦ Prices are illustrative estimates — verify current rates at openrouter.ai/models</div>',
        unsafe_allow_html=True,
    )
