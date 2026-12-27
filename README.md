# LLM Evaluation & Hallucination Benchmark

How much does the way you prompt a model change whether it makes things up? I built this to find out. It runs 298 questions through 7 prompt and retrieval strategies on local Ollama models and shows the results in a Streamlit dashboard.

## What I found

I used `llama3.2` to answer and `llama3.1:8b` as a judge, in a single run.

| Strategy | Accuracy | 95% interval | Flagged as unsupported |
|---|---|---|---|
| RAG + retrieval | 98.7% | 97.3–99.7 | 3.0% |
| RAG | 97.3% | 95.3–99.0 | 14.4% |
| RAG + abstain | 97.0% | 95.0–98.7 | 2.0% |
| Chain-of-thought | 76.5% | 71.8–80.9 | 19.8% |
| RAG + structured | 74.5% | 69.1–79.5 | 0.3% |
| Few-shot | 29.9% | 24.8–35.2 | not judged |
| Zero-shot | 28.9% | 23.8–34.2 | not judged |

- **Telling the model it can say "I don't know" helped a lot.** Flagged answers in RAG fell from 14.4% to 2.0%, with about the same accuracy.
- **It has a cost.** When the context contradicted common knowledge, accuracy dropped from 85% to 70% (20 questions).
- **More structure wasn't better.** The structured prompt refused too often and got only 30% of two-step questions right.

Zero-shot and few-shot never see the context, so don't read the gap between them and RAG as a fair contest.

I re-scored the saved answers after finding that the first scorer missed some refusals. I haven't fully checked the scores or the judge's verdicts by hand.

## The strategies

| Strategy | What the model gets |
|---|---|
| Zero-shot | Just the question |
| Few-shot | Two example answers, then the question |
| RAG | The correct passage |
| RAG + abstain | The correct passage, and permission to say it isn't there |
| Chain-of-thought | The correct passage, plus "think step by step" |
| RAG + structured | The correct passage with four-step instructions |
| RAG + retrieval | The top 3 passages found by BM25, with the abstain instruction |

## The questions

There are 38 hand-written questions and 260 generated from templates. They cover simple lookups, similar-looking distractors, two-step questions, contradictions and questions the context can't answer. Generation is seeded, so you get the same set every time.

## How answers are scored

An answer is accurate if it contains the key facts, or if it admits the answer isn't there when it really isn't. The optional judge checks whether context-based answers claim anything the context doesn't support. The dashboard also shows confidence intervals, latency, retrieval hit rate and the failures.

## Try it

You need Python 3.9+ and [Ollama](https://ollama.com).

```bash
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
ollama pull llama3.2
ollama pull llama3.1:8b          # only needed for the judge
python -m pytest
```

Then run it:

```bash
python main.py --limit 20            # quick trial
python main.py --judge llama3.1:8b   # full run (overwrites results_v1.json)
streamlit run dashboard.py
```

To check the scorer yourself, run `python spotcheck.py export`, fill in `human_correct` in `spotcheck.csv`, then run `python spotcheck.py score`.

Use `--models` to compare models, `--runs` to repeat with different seeds and `--out` to name the results file.

## What's in the repo

```
main.py              runs the benchmark
evaluator.py         strategies, model calls and judge
benchmark_data.py    hand-written questions
dataset.py           the original 20
generate.py          template questions
retrieval.py         BM25 search
metrics.py           scoring and statistics
report.py            summary tables
dashboard.py         Streamlit app
spotcheck.py         hand-check the scorer
rescore_results.py   re-score saved answers
tests/               unit tests
```

## Keep in mind

- Templates are more repetitive and easier than real user questions.
- The names are distinctive, so retrieval hit 100% here. Real documents would be harder.
- Keyword matching can miss a paraphrase or accept a wrong answer that mentions the fact. Some chain-of-thought refusals are still counted as wrong.
- The judge is a small model and makes mistakes.
- I left latency out of the table because switching between two models skews it.
