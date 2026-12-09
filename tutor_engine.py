"""
tutor_engine.py - the AI "brain" of the Mother-Tongue NCERT Tutor.

How it works (NLP pipeline):
  1. Language detection  - looks at the Unicode script of the question
                           (Devanagari = Hindi, Telugu script = Telugu,
                            Arabic/Nastaliq script = Urdu, Latin = English/Hinglish).
  2. Feature extraction  - TF-IDF on character n-grams (2 to 4 letters).
                           Character n-grams work for ALL scripts and also
                           handle spelling mistakes ("photosynthsis").
  3. Classification      - Logistic Regression model trained on example
                           questions, titles and key terms written in
                           English, Hindi, Telugu, Urdu and Hinglish.
                           It predicts WHICH NCERT concept the student is asking about.
  4. Confidence check    - if the model is not confident enough, the tutor says
                           "I am not sure" instead of guessing (responsible AI).
  5. Answer generation   - returns the explanation, a daily-life example and a
                           term bridge (English term <-> mother-tongue term).

Everything above runs OFFLINE. Online extras (Google translation of any
paragraph, natural voice) are optional and handled in app.py.
"""

from __future__ import annotations

import json
import os
import re
from dataclasses import dataclass, field

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.pipeline import make_pipeline

HERE = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(HERE, "data", "concepts.json")

LANGUAGES = {
    "en": "English",
    "hi": "हिन्दी (Hindi)",
    "te": "తెలుగు (Telugu)",
    "ur": "اردو (Urdu)",
}

# Below this probability the tutor refuses to guess.
# Chosen from evaluate.py results (see docs/REPORT): it keeps almost all
# correct answers while rejecting most out-of-syllabus questions.
CONFIDENCE_THRESHOLD = 0.15

UI_TEXT = {
    "not_sure": {
        "en": "I am not sure about this question. It may be outside the Class 10 Science chapters I know. Please ask your teacher, or try asking in a different way.",
        "hi": "मुझे इस प्रश्न के बारे में पक्का नहीं पता। यह शायद उन कक्षा 10 विज्ञान के अध्यायों से बाहर है जो मैं जानता हूँ। कृपया अपने शिक्षक से पूछें या प्रश्न दूसरे तरीके से पूछें।",
        "te": "ఈ ప్రశ్న గురించి నాకు ఖచ్చితంగా తెలియదు. ఇది నాకు తెలిసిన 10వ తరగతి సైన్స్ పాఠాలకు బయట ఉండవచ్చు. దయచేసి మీ ఉపాధ్యాయుడిని అడగండి లేదా ప్రశ్నను వేరే విధంగా అడగండి.",
        "ur": "مجھے اس سوال کے بارے میں یقین نہیں ہے۔ شاید یہ جماعت دہم سائنس کے ان اسباق سے باہر ہے جو میں جانتا ہوں۔ براہِ کرم اپنے استاد سے پوچھیں یا سوال کسی اور طریقے سے پوچھیں۔",
    },
}


# ---------------------------------------------------------------- language
_SCRIPT_RANGES = {
    "hi": [(0x0900, 0x097F)],                                   # Devanagari
    "te": [(0x0C00, 0x0C7F)],                                   # Telugu
    "ur": [(0x0600, 0x06FF), (0x0750, 0x077F),
           (0xFB50, 0xFDFF), (0xFE70, 0xFEFF)],                 # Arabic script
}


def detect_language(text: str) -> str:
    """Return 'hi', 'te', 'ur' or 'en' by counting letters of each script."""
    counts = {lang: 0 for lang in _SCRIPT_RANGES}
    latin = 0
    for ch in text:
        cp = ord(ch)
        if ch.isascii() and ch.isalpha():
            latin += 1
            continue
        for lang, ranges in _SCRIPT_RANGES.items():
            if any(lo <= cp <= hi for lo, hi in ranges):
                counts[lang] += 1
                break
    best = max(counts, key=counts.get)
    if counts[best] > 0 and counts[best] >= latin:
        return best
    return "en"


def normalise(text: str) -> str:
    """Lower-case, unify punctuation and spaces (keeps all Indian scripts)."""
    text = text.lower()
    text = re.sub(r"[?؟।.,!;:\"'()\[\]{}]", " ", text)
    return re.sub(r"\s+", " ", text).strip()


# ---------------------------------------------------------------- data
def load_concepts(path: str = DATA_FILE) -> list[dict]:
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def build_training_data(concepts: list[dict],
                        use_content: bool = True) -> tuple[list[str], list[str]]:
    """Every question, title, key term (and, in version 2, every sentence of
    the explanation and example) becomes one labelled training example."""
    texts, labels = [], []
    for c in concepts:
        samples = list(c["questions"])
        samples += list(c["title"].values())
        for term in c.get("terms", []):
            samples += list(term.values())
        if use_content:
            # Version 2: also learn from every sentence of the explanation
            # and example, in all four languages (more data = better model).
            for field_name in ("explain", "example"):
                for text in c[field_name].values():
                    samples += [p for p in re.split(r"(?<=[.!?।۔])\s+", text) if p]
        for s in samples:
            texts.append(normalise(s))
            labels.append(c["id"])
    return texts, labels


# ---------------------------------------------------------------- model
def make_vectorizer() -> TfidfVectorizer:
    return TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 4),
                           sublinear_tf=True, min_df=1)


@dataclass
class Answer:
    found: bool
    language: str
    concept: dict | None = None
    confidence: float = 0.0
    alternatives: list[tuple[dict, float]] = field(default_factory=list)


class Tutor:
    """Trains on concepts.json and answers questions in 4 languages."""

    def __init__(self, data_path: str = DATA_FILE,
                 threshold: float = CONFIDENCE_THRESHOLD):
        self.concepts = load_concepts(data_path)
        self.by_id = {c["id"]: c for c in self.concepts}
        self.threshold = threshold
        texts, labels = build_training_data(self.concepts)
        self.n_samples = len(texts)
        self.model = make_pipeline(
            make_vectorizer(),
            LogisticRegression(C=20, max_iter=2000),
        )
        self.model.fit(texts, labels)

    # -- prediction --------------------------------------------------------
    def rank(self, question: str, top_k: int = 3) -> list[tuple[str, float]]:
        probs = self.model.predict_proba([normalise(question)])[0]
        classes = self.model.classes_
        order = probs.argsort()[::-1][:top_k]
        return [(classes[i], float(probs[i])) for i in order]

    def ask(self, question: str, reply_language: str | None = None) -> Answer:
        lang = reply_language or detect_language(question)
        if not question.strip():
            return Answer(found=False, language=lang)
        ranked = self.rank(question)
        best_id, best_p = ranked[0]
        alts = [(self.by_id[cid], p) for cid, p in ranked[1:]]
        if best_p < self.threshold:
            return Answer(found=False, language=lang, confidence=best_p,
                          alternatives=[(self.by_id[best_id], best_p)] + alts)
        return Answer(found=True, language=lang, concept=self.by_id[best_id],
                      confidence=best_p, alternatives=alts)

    # -- helpers for the app ----------------------------------------------
    def glossary_matches(self, paragraph: str) -> list[dict]:
        """Find NCERT key terms that appear in an English paragraph."""
        para = paragraph.lower()
        found, seen = [], set()
        for c in self.concepts:
            for term in c.get("terms", []):
                en = term["en"].lower()
                if en not in seen and re.search(r"\b" + re.escape(en), para):
                    seen.add(en)
                    found.append(term)
        return found

    def related_concept(self, paragraph: str) -> tuple[dict, float]:
        """Which concept is a whole textbook paragraph about? (cosine similarity)"""
        vec = self.model.named_steps["tfidfvectorizer"]
        docs = [normalise(" ".join([c["title"]["en"], c["explain"]["en"],
                                    " ".join(c["questions"])]))
                for c in self.concepts]
        sims = cosine_similarity(vec.transform([normalise(paragraph)]),
                                 vec.transform(docs))[0]
        i = int(sims.argmax())
        return self.concepts[i], float(sims[i])


if __name__ == "__main__":      # quick command-line demo
    t = Tutor()
    print(f"Trained on {t.n_samples} examples, {len(t.concepts)} concepts.")
    while True:
        q = input("\nAsk a question (blank to quit): ").strip()
        if not q:
            break
        a = t.ask(q)
        if a.found:
            c = a.concept
            print(f"[{LANGUAGES[a.language]}] {c['title'][a.language]}  "
                  f"(confidence {a.confidence:.0%})")
            print(c["explain"][a.language])
            print(c["example"][a.language])
        else:
            print(UI_TEXT["not_sure"][a.language])
