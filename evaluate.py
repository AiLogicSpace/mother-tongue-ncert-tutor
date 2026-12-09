"""
evaluate.py - Evaluation stage of the AI Project Cycle.

Tests the tutor on questions it has NEVER seen during training
(data/test_questions.csv) and compares three models:

  A. Char n-gram TF-IDF + Logistic Regression   (the model used in the app)
  B. Word TF-IDF + Logistic Regression          (baseline)
  C. Char n-gram TF-IDF + nearest neighbour     (cosine similarity, no training)

It also checks the "I am not sure" threshold on out-of-syllabus questions.

Run:  python evaluate.py
Writes the results to docs/evaluation_results.md
"""

import csv
import os
from collections import defaultdict

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.pipeline import make_pipeline

from tutor_engine import (CONFIDENCE_THRESHOLD, LANGUAGES, build_training_data,
                          load_concepts, make_vectorizer, normalise)

HERE = os.path.dirname(os.path.abspath(__file__))
TEST_FILE = os.path.join(HERE, "data", "test_questions.csv")
OUT_FILE = os.path.join(HERE, "docs", "evaluation_results.md")


def load_test():
    with open(TEST_FILE, encoding="utf-8") as f:
        return list(csv.DictReader(f))


class NearestNeighbour:
    """Model C: pick the training sentence with the highest cosine similarity."""

    def fit(self, X, y):
        self.vec = make_vectorizer().fit(X)
        self.M, self.y = self.vec.transform(X), list(y)
        self.classes_ = sorted(set(y))
        return self

    def predict_proba(self, X):
        sims = cosine_similarity(self.vec.transform(X), self.M)
        out = []
        for row in sims:
            best = defaultdict(float)
            for s, lab in zip(row, self.y):
                best[lab] = max(best[lab], s)
            out.append([best[c] for c in self.classes_])
        return out


def ranked(model, question):
    probs = list(model.predict_proba([normalise(question)])[0])
    order = sorted(range(len(probs)), key=lambda i: -probs[i])
    return [(model.classes_[i], probs[i]) for i in order[:3]]


def evaluate(model, tests, threshold=None):
    inscope = [t for t in tests if t["expected"] != "none"]
    outscope = [t for t in tests if t["expected"] == "none"]
    top1 = top3 = 0
    per_lang = defaultdict(lambda: [0, 0])
    mistakes = []
    for t in inscope:
        r = ranked(model, t["question"])
        ok = r[0][0] == t["expected"]
        top1 += ok
        top3 += t["expected"] in [c for c, _ in r]
        per_lang[t["language"]][0] += ok
        per_lang[t["language"]][1] += 1
        if not ok:
            mistakes.append((t["question"], t["expected"], r[0][0]))
    res = {
        "top1": top1 / len(inscope),
        "top3": top3 / len(inscope),
        "per_lang": {k: v[0] / v[1] for k, v in per_lang.items()},
        "per_lang_n": {k: v[1] for k, v in per_lang.items()},
        "mistakes": mistakes,
        "n_in": len(inscope),
        "n_out": len(outscope),
    }
    if threshold is not None:
        answered_right = sum(
            1 for t in inscope
            if (r := ranked(model, t["question"]))[0][1] >= threshold
            and r[0][0] == t["expected"])
        rejected = sum(1 for t in outscope
                       if ranked(model, t["question"])[0][1] < threshold)
        res["answered_right"] = answered_right / len(inscope)
        res["rejected_out"] = rejected / max(1, len(outscope))
    return res


def threshold_sweep(model, tests):
    rows = []
    for th in [0.05, 0.08, 0.10, 0.12, 0.15, 0.20, 0.25, 0.30]:
        r = evaluate(model, tests, th)
        rows.append((th, r["answered_right"], r["rejected_out"]))
    return rows


def main():
    concepts = load_concepts()
    X, y = build_training_data(concepts)
    tests = load_test()

    models = {
        "A. Char n-gram TF-IDF + Logistic Regression (used in app)":
            make_pipeline(make_vectorizer(), LogisticRegression(C=20, max_iter=2000)),
        "B. Word TF-IDF + Logistic Regression (baseline)":
            make_pipeline(TfidfVectorizer(), LogisticRegression(C=20, max_iter=2000)),
        "C. Char n-gram TF-IDF + Nearest Neighbour (cosine)":
            NearestNeighbour(),
    }

    lines = ["# Evaluation results", "",
             f"Training examples: **{len(X)}** sentences for **{len(concepts)}** NCERT concepts.  ",
             f"Test set: **{sum(t['expected'] != 'none' for t in tests)}** unseen in-syllabus questions "
             f"+ **{sum(t['expected'] == 'none' for t in tests)}** out-of-syllabus questions.", "",
             "| Model | Top-1 accuracy | Top-3 accuracy |", "|---|---|---|"]
    results = {}
    for name, m in models.items():
        m.fit(X, y)
        r = evaluate(m, tests)
        results[name] = (m, r)
        lines.append(f"| {name} | {r['top1']:.1%} | {r['top3']:.1%} |")
        print(f"{name}\n   top-1 {r['top1']:.1%}   top-3 {r['top3']:.1%}")

    # Iteration history: version 1 learned only from questions, titles and terms.
    X1, y1 = build_training_data(concepts, use_content=False)
    v1 = make_pipeline(make_vectorizer(), LogisticRegression(C=20, max_iter=2000)).fit(X1, y1)
    r1 = evaluate(v1, tests)
    lines.append(f"| Version 1 of model A (trained on questions/titles/terms only, {len(X1)} examples) "
                 f"| {r1['top1']:.1%} | {r1['top3']:.1%} |")
    print(f"Version 1 (questions only): top-1 {r1['top1']:.1%}   top-3 {r1['top3']:.1%}")

    name_a = next(iter(models))
    model_a, res_a = results[name_a]
    lines += ["", "## Accuracy of the app's model by language", "",
              "| Language | Questions | Top-1 accuracy |", "|---|---|---|"]
    for lang in ["en", "hi", "te", "ur"]:
        if lang in res_a["per_lang"]:
            lines.append(f"| {LANGUAGES[lang]} | {res_a['per_lang_n'][lang]} | "
                         f"{res_a['per_lang'][lang]:.1%} |")

    lines += ["", "## Choosing the confidence threshold", "",
              "A higher threshold rejects more out-of-syllabus questions but also "
              "rejects some correct answers.", "",
              "| Threshold | In-syllabus answered correctly | Out-of-syllabus rejected |",
              "|---|---|---|"]
    for th, ans, rej in threshold_sweep(model_a, tests):
        mark = "  ← used in app" if abs(th - CONFIDENCE_THRESHOLD) < 1e-9 else ""
        lines.append(f"| {th:.2f}{mark} | {ans:.1%} | {rej:.1%} |")
        print(f"   threshold {th:.2f}: answered right {ans:.1%}, rejected out-of-scope {rej:.1%}")

    lines += ["", "## Mistakes made by the app's model (for error analysis)", ""]
    if res_a["mistakes"]:
        lines += ["| Question | Expected | Predicted |", "|---|---|---|"]
        lines += [f"| {q} | {e} | {p} |" for q, e, p in res_a["mistakes"]]
    else:
        lines.append("None.")

    os.makedirs(os.path.dirname(OUT_FILE), exist_ok=True)
    with open(OUT_FILE, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print(f"\nSaved {OUT_FILE}")


if __name__ == "__main__":
    main()
