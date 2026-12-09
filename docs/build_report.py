import json, os
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = f"{ROOT}/docs/Project_Report_Logbook.docx"
concepts = json.load(open(f"{ROOT}/data/concepts.json", encoding="utf-8"))
FILL = "[Fill in]"

doc = Document()
st = doc.styles["Normal"]; st.font.name = "Calibri"; st.font.size = Pt(11)
for s in doc.sections:
    s.left_margin = s.right_margin = Cm(2); s.top_margin = s.bottom_margin = Cm(2)


def shade(cell, color="DCE6F7"):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd"); shd.set(qn("w:val"), "clear"); shd.set(qn("w:fill"), color)
    tcPr.append(shd)


def table(rows, header=True, widths=None):
    t = doc.add_table(rows=len(rows), cols=len(rows[0])); t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, r in enumerate(rows):
        for j, v in enumerate(r):
            c = t.cell(i, j); c.text = ""
            p = c.paragraphs[0]; run = p.add_run(str(v)); run.font.size = Pt(10)
            if header and i == 0:
                run.bold = True; shade(c)
            if widths: c.width = Cm(widths[j])
    doc.add_paragraph()
    return t


def h(text, lvl=1): doc.add_heading(text, lvl)
def p(text, bold=False, italic=False):
    para = doc.add_paragraph(); r = para.add_run(text); r.bold = bold; r.italic = italic; return para
def bullets(items):
    for i in items: doc.add_paragraph(i, style="List Bullet")
def numbered(items):
    for i in items: doc.add_paragraph(i, style="List Number")
def note(text):
    para = doc.add_paragraph(); r = para.add_run("✎ " + text); r.italic = True
    r.font.color.rgb = RGBColor(0xB0, 0x4A, 0x00); r.font.size = Pt(9.5)
def rate(): p("Rate yourself: ____ / 3", bold=True)
def img(name, w=16):
    path = f"{ROOT}/docs/screenshots/{name}"
    if os.path.exists(path):
        doc.add_picture(path, width=Cm(w)); doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER


# ---------------- cover
t = doc.add_paragraph(); t.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = t.add_run("AI PROJECT LOGBOOK"); r.bold = True; r.font.size = Pt(26)
t = doc.add_paragraph(); t.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = t.add_run("Mother-Tongue NCERT Tutor"); r.bold = True; r.font.size = Pt(20); r.font.color.rgb = RGBColor(0x1F, 0x5F, 0xBF)
t = doc.add_paragraph(); t.alignment = WD_ALIGN_PARAGRAPH.CENTER
t.add_run("An AI tutor that explains NCERT Class 10 Science in Telugu, Hindi, Urdu and English\n"
          "CBSE Class 12 · Artificial Intelligence (843) · Capstone Project\n"
          "Format: IBM-CBSE AI Project Logbook").italic = True
doc.add_paragraph()
table([["PROJECT NAME", "Mother-Tongue NCERT Tutor"], ["SCHOOL NAME", FILL], ["YEAR/CLASS", "2026-27 / Class XII"],
       ["TEACHER NAME", FILL], ["TEACHER EMAIL", FILL], ["AI DOMAIN", "Natural Language Processing (NLP)"],
       ["SDG", "SDG 4 – Quality Education"]], header=False, widths=[5, 11])
p("TEAM MEMBER NAMES AND GRADES:", bold=True)
numbered([f"{FILL} – Class XII" for _ in range(4)])
note("Orange notes like this are instructions for the team. Replace every [Fill in] and delete the notes before submitting. "
     "Sections 4, 9, 10 and 11 must contain your own real interviews, observations and reflections.")
doc.add_page_break()

# ---------------- AI project cycle summary
h("AI Project Cycle at a glance")
table([
    ["Stage", "What we did"],
    ["Problem Scoping", "4Ws canvas (below). First-generation learners cannot understand English NCERT Science text."],
    ["Data Acquisition", "Wrote 24 Class 10 Science concepts from 13 NCERT chapters in English, Hindi, Telugu and Urdu: explanation, example, key terms, sample questions (946 training sentences). Collected 80 separate test questions."],
    ["Data Exploration", "Checked class balance (every concept has 34–46 sentences in all 4 languages). Found that concepts sharing words (respiration/photosynthesis; Ohm's law/series-parallel) are easy to confuse."],
    ["Modelling", "Language detection by Unicode script + TF-IDF character n-grams (2–4) + Logistic Regression classifier (scikit-learn). Compared with word TF-IDF and nearest-neighbour models."],
    ["Evaluation", "86.1% top-1 and 97.2% top-3 accuracy on unseen questions; confidence threshold 0.15 rejects 87.5% of out-of-syllabus questions."],
    ["Deployment", "Streamlit web app that runs offline on a school laptop (one double-click), with read-aloud, quiz and paragraph explainer."],
], widths=[4, 12])
h("4Ws Problem Canvas", 2)
table([
    ["Who?", "First-generation and rural Class 9–10 students who think in Telugu, Hindi or Urdu but study from English NCERT books; their parents; teachers of multilingual classes."],
    ["What?", "They cannot understand scientific explanations in English, so they memorise answers without understanding and lose marks in application questions."],
    ["Where?", "During self-study at home and in tuition-free hours, when no one can explain in their language."],
    ["Why?", "If students understand concepts in their mother tongue and learn the English terms, they can answer board questions with confidence. (NEP 2020 encourages mother-tongue learning.)"],
], header=False, widths=[3, 13])
doc.add_page_break()

# ---------------- 2 Team roles
h("1. Introduction")
p("This logbook records how our team used Artificial Intelligence to solve a local problem: helping students who think in "
  "Telugu, Hindi or Urdu understand English NCERT Science textbooks.")
h("2. Team Roles")
h("2.1 Who is in your team and what are their roles?", 2)
table([["Role", "Role description", "Team Member Name"],
       ["Project Manager", "Plans tasks, runs meetings, keeps this logbook up to date", FILL],
       ["Data Lead (languages)", "Writes and checks concept explanations in Hindi/Telugu/Urdu; collects test questions", FILL],
       ["AI/ML Developer", "Builds language detection, TF-IDF + Logistic Regression model, evaluation script", FILL],
       ["UI & Testing Lead", "Builds the Streamlit app, runs user testing, records feedback", FILL]], widths=[4, 8, 4])
h("2.2 Project plan", 2)
plan = [["Phase", "Task", "Planned start", "Planned end", "Actual end", "Who", "Notes"]]
for ph, task in [("Preparing", "Coursework, readings, shared folder"), ("Defining the problem", "Research local issues, select issue, Section 3"),
                 ("Understanding users", "Interview students, parents, teachers; Section 4"), ("Brainstorming", "Generate 5 AI ideas, priority grid; Section 5"),
                 ("Designing", "Design user steps; Section 6"), ("Collecting data", "Write 24 concepts × 4 languages; test questions; Section 7"),
                 ("Prototyping", "Train model, build Streamlit app; Section 8"), ("Testing", "User testing, feedback, refine; Section 9"),
                 ("Video", "Script, film, edit 3-minute video"), ("Completing logbook", "Reflection, Sections 10–11, submission")]:
    plan.append([ph, task, "", "", "", "", ""])
table(plan, widths=[3, 5, 1.8, 1.8, 1.8, 1.6, 2])
h("2.3 Communications plan", 2)
table([["Question", "Our plan"],
       ["Face-to-face, online or mixed?", "Mixed: in the AI lab during school, WhatsApp group and Google Drive after school."],
       ["How often?", "Twice a week (lab periods) + a 15-minute online check-in on weekends."],
       ["Who sets up online documents?", f"Project Manager ({FILL})"],
       ["Tools", "WhatsApp, Google Drive/Docs, GitHub for code"]], widths=[5, 11])
h("2.4 Team meeting minutes", 2)
table([["Date of meeting", FILL], ["Who attended", FILL], ["Who wasn't able to attend", FILL],
       ["Purpose of meeting", "Select the issue and the project idea"],
       ["Items discussed", "1. Local issues list  2. Which issue matters most  3. Can AI help?"],
       ["Things to do (what, by whom, by when)", "1. Interview 5 students – ____ – __/__  2. Check NCERT chapters list – ____ – __/__  3. Try Streamlit – ____ – __/__"]],
      header=False, widths=[5, 11])
note("Copy this table for every meeting you hold.")
doc.add_page_break()

# ---------------- 3 Problem definition
h("3. Problem Definition")
h("3.1 Important local issues faced by our school or community", 2)
bullets(["Students who think in Telugu, Hindi or Urdu struggle with English-medium textbooks.",
         "Many parents cannot help with homework because the books are in English.",
         "Tuition is expensive for low-income families.",
         "Students memorise answers without understanding, and forget them after exams.",
         "Classrooms have students with different mother tongues, so one explanation does not reach everyone."])
h("3.2 Which issues matter to us and why?", 2)
p("Language should not stop a student from understanding Science. In our multilingual city (Telugu, Urdu and Hindi are all widely "
  "spoken), many of our own classmates and younger siblings understand a concept immediately when it is explained in their home "
  "language, but not from the English textbook.")
note("Add a short real example from your own school or family here.")
h("3.3 Which issue will we focus on?", 2)
p("Helping first-generation learners of Class 9–10 understand NCERT Science concepts in their mother tongue while learning the English terms needed for the board exam.")
h("3.4 Problem statement", 2)
p("How can we help first-generation Class 10 students who think in Telugu, Hindi or Urdu find a way to understand NCERT Science "
  "concepts in their own language so that they can explain the concept and use the correct English term in board-exam answers, "
  "measured by quiz scores before and after using the tutor?", italic=True)
rate()
doc.add_page_break()

# ---------------- 4 Users
h("4. The Users")
h("4.1 Who are the users and how are they affected?", 2)
table([["User", "How the problem affects them"],
       ["First-generation Class 9–10 students", "Cannot understand English explanations; memorise without understanding; lose confidence."],
       ["Parents", "Want to help but cannot read the English textbook."],
       ["Teachers", "Have mixed-language classes and limited time to explain each concept in three languages."]], widths=[5, 11])
h("4.2 What have we actually observed?", 2)
note("Write what YOU saw, e.g. a student translating each word with a dictionary, or a parent unable to help. Do not invent observations.")
p(FILL)
h("4.3 Interview questions and responses", 2)
table([["#", "Question", "Response (user 1)", "Response (user 2)"],
       ["1", "Which language do you think in when you study Science?", "", ""],
       ["2", "Which chapter was hardest to understand from the English book? Why?", "", ""],
       ["3", "Who helps you when you do not understand a concept?", "", ""],
       ["4", "Have you used Google Translate for your textbook? Was it helpful?", "", ""],
       ["5", "Would you rather type or speak your question?", "", ""],
       ["6", "Do you have a phone or computer at home? Is internet always available?", "", ""],
       ["7", "Would you like answers in your language, in English, or both?", "", ""]], widths=[0.8, 7, 4, 4])
note("Interview at least 3–5 real students (and 1 teacher or parent). Get their consent and do not record personal details.")
h("4.4 Empathy Map", 2)
note("Fill in from your real interviews. The hints show the kind of thing to listen for.")
table([["What our users are saying", "What our users are thinking"],
       ["Hint: \"I understand when sir explains in Telugu.\"\n" + FILL, "Hint: \"Everyone else understands English, maybe I am weak.\"\n" + FILL],
       ["What our users are doing", "How our users feel"],
       ["Hint: memorising answers word by word; asking elder siblings.\n" + FILL, "Hint: confused, embarrassed to ask in class.\n" + FILL]], header=False, widths=[8, 8])
h("4.5 Current steps and where the difficulties are", 2)
numbered(["Student reads the English NCERT paragraph. (Difficulty: many unknown words.)",
          "Looks up words in a dictionary or Google Translate. (Difficulty: word-by-word translation loses the meaning.)",
          "Asks a parent or sibling. (Difficulty: they may not know English or Science.)",
          "Waits for the next class to ask the teacher. (Difficulty: hesitates to ask in front of others.)",
          "Memorises the answer from a guide book. (Difficulty: cannot answer application-based questions.)"])
h("4.6 Problem statement", 2)
p("First-generation Class 10 students who think in Telugu, Hindi or Urdu are experiencing issues with understanding NCERT Science "
  "concepts today because the textbook is in English and no one at home can explain it in their language.", italic=True)
rate()
doc.add_page_break()

# ---------------- 5 Brainstorming
h("5. Brainstorming")
h("5.1 Ideas", 2)
table([["#", "AI idea"],
       ["1", "Mother-tongue Q&A tutor: classifies a question in any language to an NCERT concept and explains it in that language (NLP)."],
       ["2", "Full-chapter machine translation of NCERT books into Telugu/Hindi/Urdu."],
       ["3", "Voice chatbot: student speaks the doubt, bot answers by voice (speech-to-text + NLP + TTS)."],
       ["4", "Photo-to-explanation: photograph a textbook page, OCR + translation + explanation (Computer Vision + NLP)."],
       ["5", "Generative AI (large language model) chatbot that answers any question in any language."]], widths=[1, 15])
h("5.2 Priority Grid", 2)
table([["", "Easy to create", "Hard to create"],
       ["High value to users", "Idea 1: Mother-tongue Q&A tutor", "Idea 3: Voice chatbot\nIdea 4: Photo-to-explanation\nIdea 5: LLM chatbot (needs internet, can hallucinate)"],
       ["Low value to users", "Idea 2: Literal chapter translation (often confusing)", ""]], widths=[4, 6, 6])
h("5.3 Selected solution", 2)
p("We chose Idea 1, the Mother-Tongue NCERT Tutor. It gives high value (explains concepts, not just words), is possible to "
  "build in school with Python, scikit-learn and Streamlit, works offline on a school laptop, and can say \"I am not sure\" "
  "instead of making up answers like a generative chatbot might. We added read-aloud (from Idea 3) and a paragraph explainer "
  "(from Idea 2) as extra features.")
rate()
doc.add_page_break()

# ---------------- 6 Design
h("6. Design")
h("6.1 Steps users will now take with our AI solution", 2)
numbered(["Open the tutor on the school or home computer (works without internet).",
          "Choose their mother tongue: Telugu, Hindi, Urdu or English.",
          "Type the doubt in any language or in Hinglish, e.g. \"ఆకాశం నీలంగా ఎందుకు కనిపిస్తుంది?\"",
          "The AI detects the language and finds the matching NCERT concept.",
          "Read the explanation and a daily-life example in their own language; press 🔊 to listen.",
          "Learn the English textbook words from the term-bridge table.",
          "Open the English version to connect it to the textbook.",
          "If the AI is not sure, choose from \"Did you mean…\" or ask the teacher.",
          "Paste a difficult English paragraph to get key words and the concept explained.",
          "Take the quiz to check that they can match the concept to the English term; rate the answer 👍/👎."])
img("01_home.png", 15)
rate()
doc.add_page_break()

# ---------------- 7 Data
h("7. Data")
h("7.1 What data will we need to train our AI solution?", 2)
p(f"Labelled sentences in English, Hindi, Telugu, Urdu and Hinglish, each labelled with the NCERT concept it belongs to. For each of "
  f"{len(concepts)} concepts we wrote: title, simple explanation, daily-life example, key terms, and about 10 sample questions. "
  f"Total: 946 training sentences. A separate test set has 72 unseen questions + 8 out-of-syllabus questions.")
chapters = {}
for c in concepts: chapters.setdefault(c["chapter"], []).append(c["title"]["en"])
table([["NCERT Class 10 Science chapter", "Concepts"]] + [[k, ", ".join(v)] for k, v in chapters.items()], widths=[6, 10])
h("7.2 Where or how will we source our data?", 2)
table([["", "Data needed", "Where from?", "Who owns it?", "Permission?", "Ethical considerations"],
       ["Have", "Concept explanations in 4 languages", "Written by our team, based on NCERT Class 10 Science topics", "Our team", "Yes", "Own words, not copied; checked by native-speaker teachers"],
       ["Have", "Sample + test questions", "Written by team; collected from classmates", "Our team / classmates", "Yes, with consent", "No names or personal data stored"],
       ["Want/Need", "More Telugu questions", "Classmates and juniors", "Contributors", "Ask consent", "Anonymous collection"],
       ["Nice to have", "Voice recordings of questions", "Volunteers", "Volunteers", "Written consent", "Store only on school computer, delete after training"]],
      widths=[1.8, 3, 3.4, 2.4, 2, 3.4])
p("Balance: every concept has 34–46 training sentences, with questions in all four languages, so no concept or language is ignored "
  "by the model. We found Telugu is harder for the model and plan to add more Telugu data.")
rate()
doc.add_page_break()

# ---------------- 8 Prototype
h("8. Prototype")
h("8.1 Which AI tool(s) did we use to build the prototype?", 2)
p("Python with scikit-learn in Jupyter / VS Code: TfidfVectorizer (character 2–4-grams) and LogisticRegression; Unicode-script rules for language detection.")
h("8.2 Which AI tool(s) did we use to build the solution?", 2)
bullets(["scikit-learn – NLP feature extraction and classification model",
         "Streamlit – web app interface that runs on the laptop",
         "gTTS (online) / browser speech (offline) – read aloud",
         "deep-translator (online) – full paragraph translation",
         "GitHub – code sharing"])
h("8.3 What decisions or outputs will our tool generate and what further action is needed?", 2)
table([["AI output", "Action taken"],
       ["Detected language", "Answer is shown in the same language (or always in the chosen mother tongue)."],
       ["Predicted concept + confidence ≥ 0.15", "Show explanation, example, key terms; offer read-aloud and English version."],
       ["Confidence < 0.15", "Say \"I am not sure, please ask your teacher\" and show the top-3 \"Did you mean\" options."],
       ["👍/👎 feedback", "Saved in feedback.csv; 👎 answers are reviewed by the team and the data is improved."]], widths=[6, 10])
h("How the model works", 2)
p("Question → language detection → TF-IDF character n-grams → Logistic Regression → probability for each of 24 concepts → confidence check → answer.")
h("Training and evaluation", 2)
ev = [["Model", "Top-1 accuracy", "Top-3 accuracy"],
      ["Char n-gram TF-IDF + Logistic Regression (chosen)", "86.1%", "97.2%"],
      ["Word TF-IDF + Logistic Regression", "84.7%", "87.5%"],
      ["Char n-gram TF-IDF + nearest neighbour", "86.1%", "98.6%"],
      ["Version 1 (questions/titles/terms only, 608 sentences)", "68.1%", "86.1%"]]
table(ev, widths=[9, 3.5, 3.5])
table([["Language", "Test questions", "Top-1 accuracy"], ["English", "27", "92.6%"], ["Hindi", "15", "86.7%"],
       ["Telugu", "16", "68.8%"], ["Urdu", "14", "92.9%"]], widths=[6, 5, 5])
table([["Confidence threshold", "Syllabus questions answered correctly", "Off-syllabus questions rejected"],
       ["0.10", "84.7%", "50.0%"], ["0.15 (chosen)", "79.2%", "87.5%"], ["0.25", "69.4%", "100%"]], widths=[5, 5.5, 5.5])
p("We improved the model by adding the explanation and example sentences as training data (68.1% → 86.1%). Character n-grams "
  "beat word features because they work for all scripts and handle spelling mistakes. We chose a threshold of 0.15 because a "
  "wrong confident answer is worse for a student than \"ask your teacher\".")
img("02_telugu_answer.png", 15)
img("04_not_sure.png", 15)
rate()
doc.add_page_break()

# ---------------- 9 Testing
h("9. Testing")
note("Fill this section from REAL testing sessions. The app saves every 👍/👎 in data/feedback.csv and shows the total in the "
     "'How the AI Works' tab – use those numbers here.")
h("9.1 Who tested the prototype?", 2)
table([["Tester (no full names needed)", "Class / role", "Mother tongue", "Date"],
       ["", "", "", ""], ["", "", "", ""], ["", "", "", ""], ["", "", "", ""]], widths=[5, 4, 4, 3])
h("9.2 Observations of users as they tested", 2)
p("Suggested test tasks: (1) ask any doubt in your language; (2) ask the same doubt in Hinglish; (3) use the quiz for 5 questions; "
  "(4) paste a paragraph from your textbook; (5) rate each answer.")
p(FILL)
h("9.3 User feedback grid", 2)
table([["What works", "What needs to change"], [FILL, FILL], ["Questions?", "Ideas"], [FILL, FILL]], header=False, widths=[8, 8])
h("9.4 Refining the prototype: what must be acted on now?", 2)
p(FILL)
note("Example of a real refinement you can mention: Telugu questions were misunderstood more often, so we added more Telugu sample questions and re-ran evaluate.py.")
h("9.5 Improvements for later", 2)
bullets(["Ask questions by voice (speech-to-text).", "More chapters: Class 9 Science, Maths, Social Science.",
         "More Telugu and Urdu training questions collected from students.",
         "Multilingual transformer model (IndicBERT / MuRIL) when a GPU is available.",
         "Android app for students without a computer."])
rate()
doc.add_page_break()

# ---------------- 10, 11, 12
h("10. Team collaboration")
h("10.1 How did we actively work with others in our team and with stakeholders?", 2)
p(FILL)
note("Mention: who checked the Hindi/Telugu/Urdu text, which teachers you consulted, how you split coding, data and testing, and any disagreements you solved.")
rate()
h("11. Individual learning reflection")
h("11.1 Team reflections", 2)
for _ in range(4):
    table([[f"Team member name: {FILL}"], ["What surprised me / what I learned:\n\n\n"]], header=False, widths=[16])
note("Ideas: a simple model with good data beat our first version by 18 points; the AI is unsure about some Telugu questions; why the 'I am not sure' answer matters.")
rate()
h("12. Video link")
table([["URL of our team video", FILL], ["Password (if any)", ""]], header=False, widths=[5, 11])
doc.add_page_break()

# ---------------- Appendix
h("Appendix A – How to run the project")
numbered(["Install Python 3.10+ (tick \"Add Python to PATH\").", "Unzip the project folder.",
          "Double-click run_tutor.bat (Windows) or run ./run_tutor.sh (macOS/Linux). First run needs internet to install packages.",
          "The browser opens at http://localhost:8501. After the first run, the tutor works offline.",
          "To re-check accuracy: python evaluate.py"])
h("Appendix B – Ethics, bias and privacy")
bullets(["Accuracy: explanations are in our own simple words based on NCERT topics; native-speaker teachers should verify each language.",
         "Bias: Telugu accuracy (68.8%) is lower than other languages; we report this and are adding more Telugu data.",
         "Responsible AI: below 0.15 confidence the tutor refuses to guess and refers the student to the teacher.",
         "Privacy: no login, no names; feedback stays on the local computer.",
         "Copyright: NCERT owns the textbooks; we do not copy their text."])
h("Appendix C – Viva questions")
p("See docs/VIVA_AND_DEMO.md in the project folder for 20 viva questions with answers.")

doc.save(OUT)
print("saved", OUT)
