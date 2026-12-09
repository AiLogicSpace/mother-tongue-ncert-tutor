# Viva questions and answers – Mother-Tongue NCERT Tutor

## About the project
**1. What problem does your project solve?**
First-generation and rural students study from English NCERT books but think in Telugu, Hindi or Urdu. Our tutor lets them ask a Science doubt in their own language and explains the concept in that language, with an example and the English textbook words.

**2. Which SDG does it support?** SDG 4 – Quality Education (inclusive and equitable learning).

**3. Which AI domain is it?** Natural Language Processing (NLP): it understands text questions in four languages.

**4. Who are the users?** Class 9–10 students who are first-generation learners, their parents, and teachers in multilingual classrooms.

## AI project cycle
**5. Explain the stages of your AI project cycle.**
- *Problem scoping:* 4Ws canvas (Who: first-gen students; What: can't understand English textbook; Where: at home/self-study; Why: no one to explain in mother tongue).
- *Data acquisition:* we wrote 24 NCERT Class 10 Science concepts in 4 languages with sample questions (946 training sentences) and 80 separate test questions.
- *Data exploration:* checked that every concept has questions in every language (balanced classes), and found Telugu questions were the hardest.
- *Modelling:* TF-IDF on character n-grams + Logistic Regression.
- *Evaluation:* 86.1% top-1 and 97.2% top-3 accuracy on unseen questions; 87.5% of out-of-syllabus questions rejected.
- *Deployment:* Streamlit web app that runs offline on a school laptop.

**6. Is your model rule-based or learning-based?** Learning-based. It is a supervised classification model trained on labelled example questions. Only language detection is rule-based (Unicode script ranges).

**7. What is TF-IDF?** Term Frequency – Inverse Document Frequency. It gives a high score to a feature that appears often in this question but rarely in others, so common words like "what is" get low weight and words like "chlorophyll" get high weight.

**8. Why character n-grams and not words?** Character groups of 2–4 letters work for every script (Devanagari, Telugu, Urdu, Latin), handle spelling mistakes like "photosynthsis", and partly handle Telugu words that join suffixes. In our tests word TF-IDF gave 84.7% and character n-grams gave 86.1% top-1, with a much better top-3 (97.2% vs 87.5%).

**9. Why Logistic Regression?** It is simple, fast on a school laptop, and it gives a probability for each concept. We use that probability as the AI's confidence.

**10. What is the confidence threshold?** If the highest probability is below 0.15 the tutor says "I am not sure, please ask your teacher". We chose 0.15 from a threshold sweep: it still answers 79% of syllabus questions correctly and rejects 87.5% of off-syllabus questions.

**11. What is top-3 accuracy?** The right concept is among the model's three best guesses. 97.2% means the "Did you mean" suggestions almost always contain the right topic.

**12. How did you improve the model?** Version 1 learned only from questions, titles and key terms: 68.1%. Version 2 also learned from every sentence of the explanations and examples in all four languages: 86.1%. More relevant data gave better accuracy.

**13. What is overfitting? Did you check for it?** Overfitting is when a model remembers training data but fails on new data. We tested only on questions that are not in the training data.

**14. What mistakes does the model make?** It confuses concepts that share words, e.g. respiration vs photosynthesis (both mention glucose and energy), and Ohm's law vs series/parallel (both mention resistance). Telugu accuracy is lower (68.8%) because of joined suffixes.

## Technical
**15. How does language detection work?** Each Unicode script has a fixed code range: Devanagari U+0900–097F (Hindi), Telugu U+0C00–0C7F, Arabic U+0600–06FF (Urdu). We count letters in each range; Latin letters mean English or Hinglish.

**16. Does it work without internet?** Yes. The model, explanations, glossary, quiz and offline voice run on the laptop. Internet only adds Google's natural voice and full paragraph translation.

**17. Which libraries did you use?** Python, scikit-learn (model), Streamlit (web app), gTTS (voice), deep-translator (online translation).

**18. How can a teacher add a new chapter?** Add a block to `data/concepts.json`. The model retrains automatically when the app starts.

## Ethics
**19. What are the ethical concerns?**
- *Accuracy:* wrong explanations can mislead, so a teacher who speaks each language should check the content, and the AI says "I am not sure" instead of guessing.
- *Bias:* fewer Telugu examples gave lower Telugu accuracy; we report this openly and will add more data.
- *Privacy:* no login and no personal data; feedback stays on the local computer.
- *Copyright:* we wrote our own simple explanations, not copied NCERT text.

**20. Future improvements?** Voice questions (speech-to-text), more chapters and Class 9 / Maths, more Telugu data, a multilingual transformer model (e.g. IndicBERT / MuRIL) when a GPU is available, and an Android version.
