# Evaluation results

Training examples: **946** sentences for **24** NCERT concepts.  
Test set: **72** unseen in-syllabus questions + **8** out-of-syllabus questions.

| Model | Top-1 accuracy | Top-3 accuracy |
|---|---|---|
| A. Char n-gram TF-IDF + Logistic Regression (used in app) | 86.1% | 97.2% |
| B. Word TF-IDF + Logistic Regression (baseline) | 84.7% | 87.5% |
| C. Char n-gram TF-IDF + Nearest Neighbour (cosine) | 86.1% | 98.6% |
| Version 1 of model A (trained on questions/titles/terms only, 608 examples) | 68.1% | 86.1% |

## Accuracy of the app's model by language

| Language | Questions | Top-1 accuracy |
|---|---|---|
| English | 27 | 92.6% |
| हिन्दी (Hindi) | 15 | 86.7% |
| తెలుగు (Telugu) | 16 | 68.8% |
| اردو (Urdu) | 14 | 92.9% |

## Choosing the confidence threshold

A higher threshold rejects more out-of-syllabus questions but also rejects some correct answers.

| Threshold | In-syllabus answered correctly | Out-of-syllabus rejected |
|---|---|---|
| 0.05 | 86.1% | 0.0% |
| 0.08 | 84.7% | 12.5% |
| 0.10 | 84.7% | 50.0% |
| 0.12 | 80.6% | 62.5% |
| 0.15  ← used in app | 79.2% | 87.5% |
| 0.20 | 73.6% | 87.5% |
| 0.25 | 69.4% | 100.0% |
| 0.30 | 69.4% | 100.0% |

## Mistakes made by the app's model (for error analysis)

| Question | Expected | Predicted |
|---|---|---|
| How do our cells get energy from glucose? | respiration | photosynthesis |
| మనకు శక్తి గ్లూకోజ్ నుండి ఎలా వస్తుంది | respiration | photosynthesis |
| mutra kaise banta hai | excretion_nephron | neutralisation |
| ఆక్సిజన్ పొందడాన్ని ఏమంటారు | redox_corrosion | double_circulation |
| లిట్మస్ కాగితం రంగు ఎందుకు మారుతుంది | ph_scale | redox_corrosion |
| لوہا اور گندھک میں فرق | metals_nonmetals | ohms_law |
| समानांतर क्रम में कुल प्रतिरोध कैसे निकालें | series_parallel | ohms_law |
| मुझे बोर्ड धुंधला दिखता है पर किताब साफ़ | eye_defects | dispersion_scattering |
| దగ్గర చూపు సమస్యకు ఏ కటకం | eye_defects | refraction |
| ఇనుము ఎత్తే క్రేన్ ఎలా పనిచేస్తుంది | magnetic_effect | redox_corrosion |
