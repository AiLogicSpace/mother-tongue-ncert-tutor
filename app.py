"""
Mother-Tongue NCERT Tutor  -  Streamlit app
CBSE Class 12 Artificial Intelligence (843) capstone project

Run:   streamlit run app.py
"""

from __future__ import annotations

import csv
import html
import io
import os
import random
from datetime import datetime

import streamlit as st
import streamlit.components.v1 as components

from tutor_engine import LANGUAGES, UI_TEXT, Tutor, detect_language

HERE = os.path.dirname(os.path.abspath(__file__))
FEEDBACK_FILE = os.path.join(HERE, "data", "feedback.csv")
EVAL_FILE = os.path.join(HERE, "docs", "evaluation_results.md")

# gTTS / Google language codes and browser voice codes
TTS_CODE = {"en": "en", "hi": "hi", "te": "te", "ur": "ur"}
BROWSER_VOICE = {"en": "en-IN", "hi": "hi-IN", "te": "te-IN", "ur": "ur-PK"}

SAMPLE_QUESTIONS = {
    "en": ["Why is the sky blue?", "What is Ohm's law?", "How do plants make food?"],
    "hi": ["प्रकाश संश्लेषण क्या है?", "लोहे पर जंग क्यों लगती है?", "pH पैमाना क्या है?"],
    "te": ["ఆకాశం నీలంగా ఎందుకు కనిపిస్తుంది?", "నెఫ్రాన్ అంటే ఏమిటి?", "ఓమ్ నియమం అంటే ఏమిటి?"],
    "ur": ["دوہری گردش کیا ہے؟", "قوسِ قزح کیسے بنتی ہے؟", "تیزاب اور اساس میں فرق"],
}

LABELS = {
    "explanation": {"en": "Explanation", "hi": "व्याख्या", "te": "వివరణ", "ur": "وضاحت"},
    "terms": {"en": "Key words for your English textbook", "hi": "अंग्रेज़ी पुस्तक के मुख्य शब्द",
              "te": "ఇంగ్లీష్ పాఠ్యపుస్తకం కోసం ముఖ్య పదాలు", "ur": "انگریزی کتاب کے اہم الفاظ"},
}

st.set_page_config(page_title="Mother-Tongue NCERT Tutor", page_icon="📘", layout="wide")

st.markdown("""
<style>
.card {border-radius: 12px; padding: 18px 22px; margin: 8px 0 14px 0;
       background: #f5f8ff; border: 1px solid #d6e0f5; font-size: 1.15rem; line-height: 1.8;}
.card h3 {margin-top: 0;}
.rtl {direction: rtl; text-align: right; font-size: 1.3rem;}
.example {background: #fff8e6; border-color: #f0dca8;}
.small {color: #667; font-size: 0.9rem;}
</style>
""", unsafe_allow_html=True)


# ------------------------------------------------------------------ helpers
@st.cache_resource(show_spinner="Training the AI model on NCERT concepts…")
def get_tutor() -> Tutor:
    return Tutor()


def card(text: str, lang: str, title: str | None = None, extra_class: str = ""):
    rtl = " rtl" if lang == "ur" else ""
    head = f"<h3>{html.escape(title)}</h3>" if title else ""
    st.markdown(f'<div class="card{rtl} {extra_class}">{head}{html.escape(text)}</div>',
                unsafe_allow_html=True)


@st.cache_data(show_spinner=False)
def gtts_audio(text: str, lang: str) -> bytes | None:
    """Natural voice using Google TTS (needs internet). Returns None offline."""
    try:
        from gtts import gTTS
        buf = io.BytesIO()
        gTTS(text=text, lang=TTS_CODE[lang]).write_to_fp(buf)
        return buf.getvalue()
    except Exception:
        return None


def browser_speak(text: str, lang: str):
    """Offline fallback: the browser's built-in speech voices."""
    safe = text.replace("\\", " ").replace("`", " ").replace("\n", " ")
    components.html(f"""
    <script>
      const u = new SpeechSynthesisUtterance(`{safe}`);
      u.lang = "{BROWSER_VOICE[lang]}"; u.rate = 0.9;
      window.speechSynthesis.cancel(); window.speechSynthesis.speak(u);
    </script>""", height=0)


def read_aloud(text: str, lang: str, key: str):
    if st.button("🔊 Read aloud", key=key):
        audio = gtts_audio(text, lang)
        if audio:
            st.audio(audio, format="audio/mp3", autoplay=True)
        else:
            st.info("Offline: using this computer's own voice (if it has one for this language).")
            browser_speak(text, lang)


def save_feedback(question: str, concept_id: str, lang: str, helpful: bool):
    new = not os.path.exists(FEEDBACK_FILE)
    with open(FEEDBACK_FILE, "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["time", "question", "concept", "language", "helpful"])
        w.writerow([datetime.now().isoformat(timespec="seconds"), question,
                    concept_id, lang, "yes" if helpful else "no"])


def show_concept(c: dict, lang: str, key: str, question: str = ""):
    card(c["explain"][lang], lang, title=c["title"][lang])
    card(c["example"][lang], lang, extra_class="example")
    speak_text = f'{c["title"][lang]}. {c["explain"][lang]} {c["example"][lang]}'
    read_aloud(speak_text, lang, key=f"tts_{key}")

    st.markdown(f"**📖 {LABELS['terms'][lang]}**")
    rows = [{"English (NCERT)": t["en"], LANGUAGES[lang]: t[lang]} for t in c["terms"]]
    st.table(rows)

    if lang != "en":
        with st.expander("📗 Same explanation in English (as in the textbook)"):
            st.write(f"**{c['title']['en']}** — {c['explain']['en']}")
            st.write(c["example"]["en"])
    st.caption(f"NCERT Class 10 Science · Chapter: {c['chapter']}")

    if question:
        col1, col2, _ = st.columns([1, 1, 4])
        if col1.button("👍 Helpful", key=f"up_{key}"):
            save_feedback(question, c["id"], lang, True)
            st.success("Thank you! Feedback saved.")
        if col2.button("👎 Not helpful", key=f"down_{key}"):
            save_feedback(question, c["id"], lang, False)
            st.warning("Thank you! We will improve this answer.")


# ------------------------------------------------------------------ sidebar
tutor = get_tutor()

with st.sidebar:
    st.title("📘 Mother-Tongue NCERT Tutor")
    st.write("Ask any Class 10 Science doubt in **English, हिन्दी, తెలుగు or اردو** "
             "and get the answer in your own language.")
    mother_tongue = st.selectbox("My mother tongue", ["te", "hi", "ur", "en"],
                                 format_func=lambda k: LANGUAGES[k])
    reply_mode = st.radio("Answer language",
                          ["Same as my question", "Always my mother tongue"])
    st.divider()
    st.markdown(f"🧠 Model trained on **{tutor.n_samples}** example sentences  \n"
                f"📚 **{len(tutor.concepts)}** NCERT concepts, "
                f"**{len({c['chapter'] for c in tutor.concepts})}** chapters  \n"
                "✅ Works **offline**  \n🌐 Internet adds natural voice and free translation")

tab_ask, tab_para, tab_quiz, tab_browse, tab_ai = st.tabs(
    ["💬 Ask the Tutor", "📄 Explain a Textbook Paragraph", "🎯 Quiz",
     "📚 Browse Chapters", "🧠 How the AI Works"])

# ------------------------------------------------------------------ 1. Ask
with tab_ask:
    st.subheader("Ask your doubt in any language")

    def set_question(q):
        st.session_state["question"] = q

    cols = st.columns(4)
    for col, lang in zip(cols, ["en", "hi", "te", "ur"]):
        with col:
            st.caption(LANGUAGES[lang])
            for i, q in enumerate(SAMPLE_QUESTIONS[lang]):
                st.button(q, key=f"sample_{lang}_{i}", on_click=set_question, args=(q,),
                          use_container_width=True)

    question = st.text_input("Type your question here 👇", key="question",
                             placeholder="e.g. ఆకాశం నీలంగా ఎందుకు కనిపిస్తుంది?")
    if question.strip():
        detected = detect_language(question)
        lang = mother_tongue if reply_mode == "Always my mother tongue" else detected
        ans = tutor.ask(question, reply_language=lang)
        st.markdown(f'<span class="small">Detected language: <b>{LANGUAGES[detected]}</b> · '
                    f'Answering in: <b>{LANGUAGES[lang]}</b> · '
                    f'AI confidence: <b>{ans.confidence:.0%}</b></span>', unsafe_allow_html=True)

        if ans.found:
            show_concept(ans.concept, lang, key="ask", question=question)
            if ans.alternatives:
                st.markdown("**Related topics:** " + " · ".join(
                    c["title"][lang] for c, _ in ans.alternatives))
        else:
            card(UI_TEXT["not_sure"][lang], lang)
            st.write("Did you mean one of these?")
            choice = st.radio("Pick a topic", [c["id"] for c, _ in ans.alternatives],
                              format_func=lambda cid: tutor.by_id[cid]["title"][lang],
                              index=None, label_visibility="collapsed")
            if choice:
                show_concept(tutor.by_id[choice], lang, key="alt", question=question)

# ------------------------------------------------------------------ 2. Paragraph
with tab_para:
    st.subheader("Paste a paragraph from your English NCERT book")
    para = st.text_area("English paragraph", height=150,
                        value="Ohm's law states that the electric current flowing through a "
                              "metallic wire is directly proportional to the potential difference "
                              "across its ends, provided its temperature remains the same.")
    target = st.selectbox("Explain in", ["te", "hi", "ur"], format_func=lambda k: LANGUAGES[k],
                          index=["te", "hi", "ur"].index(mother_tongue)
                          if mother_tongue != "en" else 0)
    if st.button("Explain this paragraph", type="primary") and para.strip():
        c, score = tutor.related_concept(para)
        st.markdown("#### 1️⃣ Difficult words in this paragraph (works offline)")
        terms = tutor.glossary_matches(para)
        if terms:
            st.table([{"English": t["en"], LANGUAGES[target]: t[target]} for t in terms])
        else:
            st.write("No glossary words found.")

        st.markdown("#### 2️⃣ Full translation (needs internet)")
        try:
            from deep_translator import GoogleTranslator
            translated = GoogleTranslator(source="en", target=target).translate(para)
            card(translated, target)
            read_aloud(translated, target, key="tts_para")
        except Exception:
            st.info("No internet connection, so full translation is skipped. "
                    "The offline explanation below still works.")

        st.markdown(f"#### 3️⃣ The concept behind it, explained simply "
                    f"(AI match score {score:.0%})")
        show_concept(c, target, key="para")

# ------------------------------------------------------------------ 3. Quiz
with tab_quiz:
    qlang = mother_tongue if mother_tongue != "en" else "hi"
    st.subheader("Read in your language, answer with the English textbook word")
    st.caption("This builds the bridge between your mother tongue and the English board exam.")
    ss = st.session_state
    if "quiz" not in ss:
        ss.quiz, ss.score, ss.total, ss.answered = None, 0, 0, False

    def new_question():
        c = random.choice(tutor.concepts)
        options = random.sample([x for x in tutor.concepts if x["id"] != c["id"]], 3) + [c]
        random.shuffle(options)
        ss.quiz = {"answer": c["id"], "options": [o["id"] for o in options]}
        ss.answered = False

    if ss.quiz is None:
        new_question()
    c = tutor.by_id[ss.quiz["answer"]]
    card(c["explain"][qlang], qlang, title="❓")
    pick = st.radio("Which NCERT topic is this?", ss.quiz["options"],
                    format_func=lambda cid: tutor.by_id[cid]["title"]["en"],
                    index=None, key=f"pick_{ss.total}_{ss.quiz['answer']}")
    col1, col2 = st.columns([1, 5])
    if col1.button("Check", disabled=pick is None or ss.answered):
        ss.answered = True
        ss.total += 1
        if pick == ss.quiz["answer"]:
            ss.score += 1
            st.success(f"✅ Correct! {c['title']['en']} = {c['title'][qlang]}")
        else:
            st.error(f"❌ The answer is **{c['title']['en']}** ({c['title'][qlang]})")
    col2.button("Next question ➡️", on_click=new_question)
    st.metric("Score", f"{ss.score} / {ss.total}")

# ------------------------------------------------------------------ 4. Browse
with tab_browse:
    chapters = sorted({c["chapter"] for c in tutor.concepts})
    ch = st.selectbox("Chapter", chapters)
    items = [c for c in tutor.concepts if c["chapter"] == ch]
    cid = st.radio("Concept", [c["id"] for c in items],
                   format_func=lambda i: tutor.by_id[i]["title"]["en"], horizontal=True)
    left, right = st.columns(2)
    with left:
        st.markdown("**English**")
        card(tutor.by_id[cid]["explain"]["en"], "en", title=tutor.by_id[cid]["title"]["en"])
    with right:
        bl = mother_tongue if mother_tongue != "en" else "hi"
        st.markdown(f"**{LANGUAGES[bl]}**")
        show_concept(tutor.by_id[cid], bl, key="browse")

# ------------------------------------------------------------------ 5. AI
with tab_ai:
    st.subheader("How the AI works (for the examiner)")
    st.markdown("""
1. **Language detection** – finds the script of each letter (Devanagari → Hindi, Telugu script → Telugu, Arabic script → Urdu, Latin → English or Hinglish).
2. **Feature extraction (NLP)** – converts the question into numbers using **TF-IDF of character n-grams** (groups of 2–4 letters). This works for every script and tolerates spelling mistakes.
3. **Classification (Machine Learning)** – a **Logistic Regression** model, trained on example questions, key words and explanation sentences in 4 languages, predicts which NCERT concept the question is about.
4. **Confidence check (Responsible AI)** – if the top probability is below the threshold, the tutor says *“I am not sure, ask your teacher”* instead of guessing.
5. **Answer** – shows the explanation, a daily-life example, the English ↔ mother-tongue key words, and can read it aloud.
""")
    st.markdown("#### 🔬 Try the model live")
    probe = st.text_input("Type any question to see the model's top predictions",
                          value="ఆకాశం ఎందుకు నీలం?")
    if probe.strip():
        ranked = tutor.rank(probe, top_k=5)
        st.bar_chart({tutor.by_id[cid]["title"]["en"]: p for cid, p in ranked},
                     horizontal=True)
        st.caption(f"Confidence threshold = {tutor.threshold:.2f}")

    st.markdown("#### 📊 Evaluation on unseen test questions")
    if os.path.exists(EVAL_FILE):
        with open(EVAL_FILE, encoding="utf-8") as f:
            st.markdown(f.read().replace("# Evaluation results", ""))
    else:
        st.info("Run `python evaluate.py` to create the evaluation report.")

    st.markdown("#### 🗳️ User feedback collected so far")
    if os.path.exists(FEEDBACK_FILE):
        with open(FEEDBACK_FILE, encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        yes = sum(r["helpful"] == "yes" for r in rows)
        st.metric("Answers rated helpful", f"{yes} / {len(rows)}")
    else:
        st.write("No feedback yet.")
