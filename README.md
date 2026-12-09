# 📘 Mother-Tongue NCERT Tutor

**An AI tutor that explains NCERT Class 10 Science in Telugu, Hindi, Urdu and English.**
A student asks a doubt in their own language (or in Hinglish), and the tutor answers in that language, gives a daily-life example, reads it aloud, and teaches the English textbook words they need for the board exam.

> CBSE Class 12 Artificial Intelligence (Subject Code 843) · Capstone Project · Domain: **Natural Language Processing** · SDG 4: Quality Education

![Telugu answer](docs/screenshots/02_telugu_answer.png)

---

## The problem

Many first-generation and rural learners study from English-medium NCERT textbooks but think in Telugu, Hindi or Urdu. They memorise answers without understanding them, and there is no one at home to explain the concept in their language. Machine translation of a whole chapter is often literal and confusing.

## What the tutor does

| Feature | Works offline? |
|---|---|
| 💬 **Ask the Tutor** – type a question in English, हिन्दी, తెలుగు, اردو or Hinglish; the AI finds the concept and explains it in your language | ✅ |
| 📖 **Term bridge** – every answer shows the English textbook word next to the mother-tongue word | ✅ |
| 🤔 **“I am not sure”** – out-of-syllabus questions are not guessed; the student is sent to the teacher | ✅ |
| 📄 **Explain a Textbook Paragraph** – paste an English NCERT paragraph; get the difficult words, the concept explained simply, and (online) a full translation | ✅ / 🌐 |
| 🔊 **Read aloud** – natural voice with Google TTS online, or the computer's own voice offline | 🌐 / ✅ |
| 🎯 **Quiz** – read an explanation in your language and pick the English topic name | ✅ |
| 📚 **Browse Chapters** – English and mother tongue side by side | ✅ |
| 🧠 **How the AI Works** – live model predictions, evaluation results and user feedback for the examiner | ✅ |

## How the AI works

```
Question ──► Language detection ──► TF-IDF (character 2–4-grams) ──► Logistic Regression ──► confidence ≥ 0.15 ?
             (Unicode script)         works for every script            24 NCERT concepts        yes → answer in chosen language
                                                                                                  no  → "I am not sure, ask your teacher"
```

* **Data:** 24 Class 10 Science concepts from 13 NCERT chapters, written in 4 languages (`data/concepts.json`): explanation, example, key terms and sample questions. 946 training sentences.
* **Model:** scikit-learn pipeline: `TfidfVectorizer(analyzer="char_wb", ngram_range=(2,4))` + `LogisticRegression`.
* **Evaluation:** 72 unseen questions + 8 out-of-syllabus questions (`data/test_questions.csv`).

| Model | Top-1 accuracy | Top-3 accuracy |
|---|---|---|
| **Char n-gram TF-IDF + Logistic Regression (used)** | **86.1%** | **97.2%** |
| Word TF-IDF + Logistic Regression | 84.7% | 87.5% |
| Char n-gram TF-IDF + nearest neighbour | 86.1% | 98.6% |
| Version 1 (trained on questions only) | 68.1% | 86.1% |

At the chosen threshold of 0.15 the tutor rejects 87.5% of out-of-syllabus questions. Full results and error analysis: [`docs/evaluation_results.md`](docs/evaluation_results.md).

---

## Setup (school laptop)

**You need:** Windows, macOS or Linux, and **Python 3.10 or newer** ([python.org](https://www.python.org/downloads/), tick *“Add Python to PATH”* on Windows). Internet is needed **only once** to install packages.

### Windows: one double-click
1. Download or unzip this folder.
2. Double-click **`run_tutor.bat`**.
3. The first run installs packages (2–5 minutes). The browser then opens at **http://localhost:8501**.

### macOS / Linux
```bash
./run_tutor.sh
```

### Manual (any computer)
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate      macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

### Re-run the evaluation
```bash
python evaluate.py          # prints accuracy and rewrites docs/evaluation_results.md
python tutor_engine.py      # chat with the model in the terminal
```

## Demo script for the examiner (5 minutes)

1. **Ask the Tutor** → click `ఆకాశం నీలంగా ఎందుకు కనిపిస్తుంది?` → Telugu answer, example, term bridge, 🔊 Read aloud.
2. Type a Hindi question in your own words, e.g. `पत्तियाँ धूप में भोजन कैसे बनाती हैं` → Photosynthesis in Hindi.
3. Type Hinglish: `lohe par jung kyon lagta hai` → switch sidebar to *Always my mother tongue* → answer in Urdu or Telugu.
4. Type `What is the capital of France?` → tutor says *“I am not sure… ask your teacher”* (responsible AI).
5. **Explain a Textbook Paragraph** → click *Explain this paragraph* → difficult words + Ohm's law in Telugu.
6. **Quiz** → answer one question.
7. **How the AI Works** → type any question and show the probability bar chart and the evaluation table.

## Add more chapters

Open `data/concepts.json`, copy one block and change the text. Add a few test questions to `data/test_questions.csv`, then run `python evaluate.py` to check the accuracy. No code changes are needed.

## Project structure

```
├── app.py                  Streamlit web app (5 tabs)
├── tutor_engine.py         AI engine: language detection, TF-IDF, Logistic Regression
├── evaluate.py             Evaluation on unseen questions, model comparison
├── data/
│   ├── concepts.json       24 concepts × 4 languages (the dataset)
│   └── test_questions.csv  80 unseen test questions
├── docs/
│   ├── evaluation_results.md
│   ├── Project_Report_Logbook.docx   IBM-CBSE AI Project Logbook
│   ├── VIVA_AND_DEMO.md               Viva questions and answers
│   └── screenshots/
├── run_tutor.bat / run_tutor.sh       One-click start
└── requirements.txt
```

## Ethics and limitations

* **Content:** explanations are written in simple words, based on NCERT Class 10 Science topics; they are not copied from the textbook. Translations should be checked by a teacher who is a native speaker of each language.
* **Privacy:** no login, no personal data. Feedback (question + 👍/👎) is stored only on the local computer in `data/feedback.csv`.
* **Not a replacement for the teacher:** when unsure, the tutor sends the student to the teacher.
* **Known limitation:** Telugu questions are understood less well (68.8%) than other languages because Telugu joins suffixes to words; more Telugu example questions will improve it.
* Online translation and voice use Google's free services and need internet.

## License

Code: MIT (see `LICENSE`). NCERT is the copyright holder of the textbooks; this project only refers to chapter topics.
