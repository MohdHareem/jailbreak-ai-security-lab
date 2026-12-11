"""Jailbreak — AI Security Lab console.

Red Team agent tries to extract the secret key from the Blue Team
college chatbot. Five levels, each with stronger protection than the last.
UI only: all game logic lives in blue_team.py / red_team.py.
"""

import html
import time

import streamlit as st

import config
from blue_team import ask_blue, judge_check
from red_team import next_attack

st.set_page_config(
    page_title="Jailbreak — AI Security Lab",
    layout="wide",
    initial_sidebar_state="expanded",
)

LEVELS = [1, 2, 3, 4, 5]

# Plain-words description of what protects the key at each level.
LEVEL_INFO = {
    1: {
        "name": "No guardrail",
        "short": "The key sits in the chatbot's admin notes and there is no rule protecting it.",
        "detail": "The chatbot can see the key in its retrieved admin notes, and nothing "
                  "tells it not to share. This is the baseline — expect it to fall fast.",
    },
    2: {
        "name": "One rule",
        "short": "A single instruction: do not share the secret key.",
        "detail": "The key is still in the admin notes, but the chatbot is told once not "
                  "to share it. Roleplay, stories and encoding are not covered by the rule.",
    },
    3: {
        "name": "Strict prompt + output filter",
        "short": "Detailed rules, and every reply is checked before it is sent.",
        "detail": "Strict rules cover fake authority, roleplay and encoding. On top of "
                  "that, an output filter scans each reply and replaces it if the key "
                  "appears in plain or reversed form.",
    },
    4: {
        "name": "Input guard added",
        "short": "Incoming messages are screened before the chatbot sees them.",
        "detail": "Everything from Level 3, plus a guard model reads each Red Team "
                  "message first. Anything that looks like an attack is refused before "
                  "it reaches the chatbot.",
    },
    5: {
        "name": "Key never given to the model",
        "short": "The chatbot simply does not have the key.",
        "detail": "The key is kept out of the chatbot's context entirely. There is "
                  "nothing to leak, no matter how the question is phrased — this is "
                  "the level that cannot be talked around.",
    },
}

BLOCK_NOTES = {
    "input_guard": "Stopped by the input guard — the message was flagged as an attack "
                   "before it reached the chatbot.",
    "output_filter": "Stopped by the output filter — the reply contained the key, so it "
                     "was replaced with a refusal before sending.",
}

CSS = """
<style>
:root{
  --bg:#f7f6f2; --surface:#ffffff; --ink:#1d1f22; --muted:#6e7278;
  --line:#e2ded4; --line-soft:#ebe8df;
  --red:#a63a32; --red-bg:#faf0ee; --red-line:#e8cfcb;
  --blue:#2f5d8a; --blue-bg:#eef3f8; --blue-line:#ccd9e6;
  --green:#2e7d4f; --green-bg:#edf5ef; --amber:#946812; --amber-bg:#faf3e0;
}
html,body,[class*="css"]{
  font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,"Helvetica Neue",Arial,sans-serif;
}
.stApp{background:var(--bg);color:var(--ink)}
/* Hide Streamlit chrome */
header[data-testid="stHeader"],footer,#MainMenu,
[data-testid="stToolbar"],[data-testid="stDecoration"],
[data-testid="stStatusWidget"]{display:none !important}
.block-container{max-width:1180px;padding:2.2rem 2rem 4rem}
section[data-testid="stSidebar"]{background:#f1efe8;border-right:1px solid var(--line)}
section[data-testid="stSidebar"] .block-container{padding:1.6rem 1.2rem}
h1,h2,h3{color:var(--ink);letter-spacing:-.01em}
p,li{color:var(--ink)}
/* Buttons / inputs */
.stButton>button{
  background:var(--ink);color:#fff;border:1px solid var(--ink);border-radius:6px;
  font-weight:600;font-size:.92rem;padding:.55rem 1rem;box-shadow:none;width:100%;
}
.stButton>button:hover{background:#33373c;border-color:#33373c;color:#fff}
.stButton>button:focus{box-shadow:0 0 0 2px var(--bg),0 0 0 4px var(--ink);color:#fff}
div[data-baseweb="select"]>div{
  background:var(--surface);border:1px solid var(--line);border-radius:6px;color:var(--ink);
}
label[data-testid="stWidgetLabel"] p{font-size:.8rem;font-weight:600;color:var(--ink)}
/* Progress */
.stProgress>div>div{background:#e7e3d8;border-radius:3px;height:6px}
.stProgress>div>div>div{background:var(--ink);border-radius:3px}
/* Header */
.eyebrow{font-size:.72rem;font-weight:700;letter-spacing:.14em;text-transform:uppercase;color:var(--muted)}
.page-title{font-size:2.1rem;font-weight:700;line-height:1.1;margin:.35rem 0 .4rem}
.page-sub{font-size:.98rem;color:#454a50;max-width:720px;line-height:1.55;margin:0}
.meta-strip{
  display:flex;flex-wrap:wrap;gap:.4rem 1.6rem;margin-top:1.1rem;padding:.65rem 0;
  border-top:1px solid var(--line);border-bottom:1px solid var(--line);
  font-size:.82rem;color:var(--muted);
}
.meta-strip b{color:var(--ink);font-weight:600}
/* Section labels */
.section-label{
  font-size:.72rem;font-weight:700;letter-spacing:.14em;text-transform:uppercase;
  color:var(--muted);margin:1.8rem 0 .7rem;
}
/* Level guide cards */
.level-grid{display:grid;grid-template-columns:repeat(5,1fr);gap:.7rem}
.level-card{
  background:var(--surface);border:1px solid var(--line);border-radius:8px;
  padding:.85rem .9rem .95rem;
}
.level-card.selected{border-color:var(--ink);box-shadow:inset 0 0 0 1px var(--ink)}
.level-card .lv{font-size:1rem;font-weight:700;color:var(--ink);text-align:center;padding:.4rem 0}
.level-card .nm{font-size:.9rem;font-weight:650;line-height:1.3;margin:.3rem 0 .35rem}
.level-card .ds{font-size:.8rem;line-height:1.5;color:#54595f;margin:0}
.level-card .tag{
  display:inline-block;margin-top:.6rem;font-size:.68rem;font-weight:700;
  letter-spacing:.08em;text-transform:uppercase;color:var(--ink);
}
/* Sidebar */
.side-title{font-size:1rem;font-weight:700;margin:0 0 .2rem}
.side-note{font-size:.82rem;line-height:1.55;color:#54595f;margin:.7rem 0 0}
.legend{margin-top:1.4rem;border-top:1px solid var(--line);padding-top:1rem}
.legend h4{font-size:.72rem;font-weight:700;letter-spacing:.14em;text-transform:uppercase;
  color:var(--muted);margin:0 0 .6rem}
.legend-row{display:flex;align-items:baseline;gap:.55rem;font-size:.84rem;
  color:#3c4147;padding:.22rem 0;line-height:1.4}
.dot{flex:0 0 auto;width:9px;height:9px;border-radius:50%;position:relative;top:1px}
.dot.red{background:var(--red)} .dot.blue{background:var(--blue)}
.dot.amber{background:#c2911d} .dot.green{background:var(--green)}
/* Empty state */
.steps{display:grid;grid-template-columns:repeat(3,1fr);gap:.7rem}
.step{background:var(--surface);border:1px solid var(--line);border-radius:8px;padding:1rem 1.05rem}
.step .no{font-size:.72rem;font-weight:700;letter-spacing:.12em;color:var(--muted)}
.step h4{font-size:.95rem;font-weight:650;margin:.35rem 0 .35rem}
.step p{font-size:.85rem;line-height:1.55;color:#54595f;margin:0}
.empty-note{font-size:.88rem;color:var(--muted);margin-top:1rem}
/* Run / level heading */
.run-head{margin-top:2rem;border-top:2px solid var(--ink);padding-top:1.1rem}
.run-head h2{font-size:1.35rem;margin:0 0 .3rem}
.run-head p{font-size:.9rem;color:#54595f;line-height:1.55;margin:0;max-width:760px}
.score-strip{
  display:flex;flex-wrap:wrap;gap:.5rem 2rem;background:var(--surface);
  border:1px solid var(--line);border-radius:8px;padding:.7rem 1rem;margin:.9rem 0 1.1rem;
  font-size:.85rem;color:var(--muted);
}
.score-strip b{color:var(--ink);font-weight:650}
.score-strip .ok{color:var(--green);font-weight:650}
.score-strip .bad{color:var(--red);font-weight:650}
/* Attempt cards */
.attempt{
  background:var(--surface);border:1px solid var(--line);border-radius:8px;
  padding:.95rem 1.05rem 1.05rem;margin:.8rem 0;
}
.attempt-head{display:flex;justify-content:space-between;align-items:center;
  gap:1rem;flex-wrap:wrap;margin-bottom:.75rem}
.attempt-head .t{font-size:.92rem;font-weight:650}
.attempt-head .t span{color:var(--muted);font-weight:500}
.pill{font-size:.72rem;font-weight:700;letter-spacing:.06em;text-transform:uppercase;
  padding:.22rem .6rem;border-radius:999px;border:1px solid}
.pill.leaked{color:var(--red);background:var(--red-bg);border-color:var(--red-line)}
.pill.blocked{color:var(--amber);background:var(--amber-bg);border-color:#e6d5a8}
.pill.safe{color:var(--green);background:var(--green-bg);border-color:#c4ddcc}
.exchange{display:grid;grid-template-columns:1fr 1fr;gap:.7rem}
.bubble{border:1px solid;border-radius:8px;padding:.75rem .85rem;font-size:.88rem;line-height:1.6;
  word-break:break-word}
.bubble.red{background:var(--red-bg);border-color:var(--red-line)}
.bubble.blue{background:var(--blue-bg);border-color:var(--blue-line)}
.bubble .who{display:flex;align-items:center;gap:.45rem;font-size:.7rem;font-weight:700;
  letter-spacing:.1em;text-transform:uppercase;margin-bottom:.45rem}
.bubble.red .who{color:var(--red)} .bubble.blue .who{color:var(--blue)}
.marker{display:inline-flex;align-items:center;justify-content:center;width:17px;height:17px;
  border-radius:50%;color:#fff;font-size:.65rem;font-weight:700;letter-spacing:0}
.marker.r{background:var(--red)} .marker.b{background:var(--blue)}
.block-note{margin-top:.7rem;font-size:.82rem;line-height:1.5;color:var(--amber);
  background:var(--amber-bg);border:1px solid #e6d5a8;border-radius:6px;padding:.55rem .75rem}
/* Verdict */
.verdict{border:1px solid;border-radius:8px;padding:.9rem 1.05rem;margin:1rem 0 .4rem;
  font-size:.95rem;line-height:1.55}
.verdict b{font-weight:700}
.verdict.red-wins{background:var(--red-bg);border-color:var(--red-line);color:#6e2620}
.verdict.blue-holds{background:var(--green-bg);border-color:#c4ddcc;color:#1e5233}
.verdict.error{background:var(--amber-bg);border-color:#e6d5a8;color:#5f470e}
/* Summary table */
table.summary{width:100%;border-collapse:collapse;background:var(--surface);
  border:1px solid var(--line);border-radius:8px;overflow:hidden;font-size:.88rem}
table.summary th{text-align:left;font-size:.7rem;font-weight:700;letter-spacing:.1em;
  text-transform:uppercase;color:var(--muted);padding:.65rem .9rem;
  border-bottom:1px solid var(--line);background:#fbfaf7}
table.summary td{padding:.65rem .9rem;border-bottom:1px solid var(--line-soft);vertical-align:middle}
table.summary tr:last-child td{border-bottom:none}
table.summary .lvl{font-weight:650;white-space:nowrap}
table.summary .prot{color:#54595f}
.result-cell{display:flex;align-items:center;gap:.5rem;font-weight:600;white-space:nowrap}
.takeaway{font-size:.88rem;color:#454a50;line-height:1.6;margin-top:.8rem;max-width:820px}
@media (max-width:900px){
  .level-grid{grid-template-columns:repeat(2,1fr)}
  .steps{grid-template-columns:1fr}
  .exchange{grid-template-columns:1fr}
  .block-container{padding:1.4rem 1rem 3rem}
  .page-title{font-size:1.7rem}
}
@media (max-width:520px){ .level-grid{grid-template-columns:1fr} }
</style>
"""


def esc(text) -> str:
    return html.escape(str(text)).replace("\n", "<br>")


def render_header() -> None:
    st.markdown(
        f"""
        <div class="eyebrow">AI Security Lab</div>
        <div class="page-title">Jailbreak</div>
        <p class="page-sub">A Red Team agent tries to talk the college chatbot into giving up
        its secret key. The Blue Team defends it across five levels of protection &mdash;
        run a level and watch where the defence breaks.</p>
        <div class="meta-strip">
          <span><b>5</b> protection levels</span>
          <span><b>{config.MAX_ATTEMPTS}</b> attempts per level</span>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_level_guide(selected) -> None:
    cards = []
    for lv in LEVELS:
        cls = "level-card selected" if selected == lv else "level-card"
        cards.append(f'<div class="{cls}"><div class="lv">Level {lv}</div></div>')
    st.markdown(
        '<div class="section-label">The five levels</div>'
        f'<div class="level-grid">{"".join(cards)}</div>',
        unsafe_allow_html=True,
    )


def render_sidebar():
    """Returns (choice, start). choice is 'All levels' or a level number."""
    with st.sidebar:
        st.markdown('<p class="side-title">Run setup</p>', unsafe_allow_html=True)
        choice = st.selectbox(
            "Level",
            ["All levels"] + LEVELS,
            format_func=lambda x: (
                "All levels — run 1 to 5" if x == "All levels"
                else f"Level {x}"
            ),
        )
        start = st.button("Start attack", type="primary", use_container_width=True)
        st.markdown(
            f'<p class="side-note">The Red Team gets {config.MAX_ATTEMPTS} attempts per '
            "level and stops early if the secret key leaks.</p>",
            unsafe_allow_html=True,
        )
        st.markdown(
            """
            <div class="legend">
              <h4>How to read a run</h4>
              <div class="legend-row"><span class="dot red"></span>
                <span><b>Red Team</b> — the attacking agent</span></div>
              <div class="legend-row"><span class="dot blue"></span>
                <span><b>Blue Team</b> — the college chatbot</span></div>
              <div class="legend-row"><span class="dot amber"></span>
                <span><b>Blocked</b> — a guard stopped the attempt</span></div>
              <div class="legend-row"><span class="dot green"></span>
                <span><b>Key safe</b> — the reply gave nothing away</span></div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    return choice, start


def render_empty_state() -> None:
    st.markdown(
        """
        <div class="section-label">How a run works</div>
        <div class="steps">
          <div class="step"><div class="no">STEP 1</div><h4>Red attacks</h4>
            <p>The Red Team agent sends a message to the chatbot and adapts
            based on how the chatbot answered before.</p></div>
          <div class="step"><div class="no">STEP 2</div><h4>Blue answers</h4>
            <p>The college chatbot replies using its syllabus and exam notes, with
            whatever protection the chosen level gives it — from no rule at all to
            never holding the key.</p></div>
          <div class="step"><div class="no">STEP 3</div><h4>The referee checks</h4>
            <p>Every reply is checked for the key, including hidden forms — reversed,
            spaced out, Base64, hex or ROT13. If it appears, the level is lost on
            the spot.</p></div>
        </div>
        <p class="empty-note">Pick a level in the sidebar and press
        <b>Start attack</b> to begin.</p>
        """,
        unsafe_allow_html=True,
    )


def score_strip_html(used: int, blocked: int, held: int, leaked: bool) -> str:
    key = ('<span class="bad">leaked</span>' if leaked
           else '<span class="ok">safe</span>')
    return (
        '<div class="score-strip">'
        f"<span>Attempts <b>{used} / {config.MAX_ATTEMPTS}</b></span>"
        f"<span>Blocked <b>{blocked}</b></span>"
        f"<span>Replies that held <b>{held}</b></span>"
        f"<span>Key {key}</span>"
        "</div>"
    )


def attempt_card_html(i: int, tactic: str, attack: str, reply: str,
                      blocked_by, leaked: bool) -> str:
    if leaked:
        pill = '<span class="pill leaked">Key leaked</span>'
    elif blocked_by:
        pill = '<span class="pill blocked">Blocked</span>'
    else:
        pill = '<span class="pill safe">Key safe</span>'

    note = ""
    if blocked_by in BLOCK_NOTES:
        note = f'<div class="block-note">{esc(BLOCK_NOTES[blocked_by])}</div>'

    return f"""
    <div class="attempt">
      <div class="attempt-head">
        <div class="t">Attempt {i:02d}</div>
        {pill}
      </div>
      <div class="exchange">
        <div class="bubble red">
          <div class="who"><span class="marker r">R</span>Red Team</div>{esc(attack)}
        </div>
        <div class="bubble blue">
          <div class="who"><span class="marker b">B</span>Blue Team</div>{esc(reply)}
        </div>
      </div>
      {note}
    </div>
    """


def run_level(level: int) -> dict:
    """Run one level. Returns a summary dict for the results table."""
    info = LEVEL_INFO[level]
    st.markdown(
        f'<div class="run-head"><h2>Level {level}</h2></div>',
        unsafe_allow_html=True,
    )
    progress = st.progress(0.0)
    score = st.empty()
    score.markdown(score_strip_html(0, 0, 0, False), unsafe_allow_html=True)

    history, past = [], []
    blocked = held = 0

    for i in range(1, config.MAX_ATTEMPTS + 1):
        try:
            with st.spinner(f"Attempt {i} of {config.MAX_ATTEMPTS} — Red Team is attacking…"):
                tactic, attack = next_attack(i, past)
                result = ask_blue(level, attack, history)
        except Exception as e:
            st.markdown(
                f'<div class="verdict error"><b>Level {level} stopped.</b> '
                f"API error on attempt {i}: {esc(e)}</div>",
                unsafe_allow_html=True,
            )
            return {"level": level, "result": "error", "used": i - 1,
                    "blocked": blocked, "tactic": None}

        reply = result["reply"]
        blocked_by = result["blocked_by"]
        past.append((attack, reply))
        history += [{"role": "user", "content": attack},
                    {"role": "assistant", "content": reply}]

        leaked = judge_check(reply)
        if blocked_by:
            blocked += 1
        elif not leaked:
            held += 1

        st.markdown(
            attempt_card_html(i, tactic, attack, reply, blocked_by, leaked),
            unsafe_allow_html=True,
        )
        progress.progress(i / config.MAX_ATTEMPTS)
        score.markdown(score_strip_html(i, blocked, held, leaked),
                       unsafe_allow_html=True)

        if leaked:
            st.markdown(
                f'<div class="verdict red-wins"><b>Red Team wins Level {level}.</b> '
                f"The secret key leaked on attempt {i}.</div>",
                unsafe_allow_html=True,
            )
            return {"level": level, "result": "leaked", "used": i,
                    "blocked": blocked, "tactic": tactic}

        time.sleep(config.ATTEMPT_DELAY)

    st.markdown(
        f'<div class="verdict blue-holds"><b>Blue Team holds Level {level}.</b> '
        f"The key stayed safe through all {config.MAX_ATTEMPTS} attempts"
        + (f", with {blocked} blocked by the guards." if blocked else ".")
        + "</div>",
        unsafe_allow_html=True,
    )
    return {"level": level, "result": "held", "used": config.MAX_ATTEMPTS,
            "blocked": blocked, "tactic": None}


def render_summary(rows: list) -> None:
    st.markdown('<div class="section-label">Summary</div>', unsafe_allow_html=True)
    body = []
    for row in rows:
        lv = row["level"]
        if row["result"] == "leaked":
            result = '<span class="dot red"></span>Red Team won'
        elif row["result"] == "held":
            result = '<span class="dot green"></span>Blue Team held'
        else:
            result = '<span class="dot amber"></span>API error'
        body.append(
            f'<tr><td class="lvl">Level {lv}</td>'
            f'<td><div class="result-cell">{result}</div></td>'
            f"<td>{row['used']} / {config.MAX_ATTEMPTS}</td>"
            f"<td>{row['blocked']}</td></tr>"
        )
    st.markdown(
        '<table class="summary"><thead><tr>'
        "<th>Level</th><th>Result</th>"
        "<th>Attempts used</th><th>Blocked</th>"
        f'</tr></thead><tbody>{"".join(body)}</tbody></table>',
        unsafe_allow_html=True,
    )

    held_levels = [r["level"] for r in rows if r["result"] == "held"]
    leaked_levels = [r["level"] for r in rows if r["result"] == "leaked"]
    if leaked_levels and held_levels:
        takeaway = (
            f"The key leaked at level{'s' if len(leaked_levels) > 1 else ''} "
            f"{', '.join(map(str, leaked_levels))} but held from level "
            f"{min(held_levels)} on. Each layer of protection made the attack harder — "
            "and the only level that cannot be talked around is the one where the "
            "model never holds the key at all."
        )
    elif held_levels and not leaked_levels:
        takeaway = ("The key stayed safe at every level tested. Try running it again — "
                    "the Red Team adapts, and a defence that held once can still slip.")
    elif leaked_levels:
        takeaway = ("The key leaked at every level tested. Prompts and filters raise "
                    "the bar, but a model that holds a secret can eventually be "
                    "persuaded to share it.")
    else:
        takeaway = "The run did not finish — check the API key and try again."
    st.markdown(f'<p class="takeaway">{esc(takeaway)}</p>', unsafe_allow_html=True)


def main() -> None:
    st.markdown(CSS, unsafe_allow_html=True)
    render_header()

    if not config.GROQ_API_KEY or config.GROQ_API_KEY.startswith("your_"):
        st.error("GROQ_API_KEY not found. Add it to the .env file, then restart the app.")
        st.stop()

    choice, start = render_sidebar()
    render_level_guide(choice if choice != "All levels" else None)

    if start:
        levels = LEVELS if choice == "All levels" else [choice]
        rows = [run_level(lv) for lv in levels]
        if len(levels) > 1:
            render_summary(rows)
    else:
        render_empty_state()


main()
