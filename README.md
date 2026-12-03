# LLM Job Posting Extractor

Extracts structured information from job postings (job title, company, required and nice-to-have skills, seniority, remote) using an LLM with structured output and Pydantic validation.

**Stack:** Python · Gemini API (`gemini-3.1-flash-lite`) · Pydantic · pytest

## Final result: F1 = 0.77

F1 of prompt v4 on 5 new job postings, separate from the ones used to tune the prompts, with 3 runs per posting.

| Prompt | F1 on tuning postings | F1 on new postings |
|--------|:---------------------:|:------------------:|
| v1     | 0.60                  | not measured       |
| v2     | 0.74                  | not measured       |
| v3     | 0.80                  | 0.62               |
| **v4** | 0.92 \*               | **0.77**           |

How to read the table:

- The metric is the F1 score for **required skills**, averaged across postings.
- Each set has 5 postings, in Spanish and English.
- \* Measured in a [later run](results/extract_v4_dev_2026-12-02_14-46.json) that evaluated both sets together. In that run, the new postings scored 0.72: **20 points lower** than the tuning ones.
- The v1 to v3 measurements on the tuning postings predate synonym normalization in code, so their gap with v4 is not due to the prompt alone.
- The new postings were also used to choose v4 over v3, so 0.77 may be slightly optimistic.
- With so few postings, these figures are useful for comparing versions, not as a general estimate of accuracy.

## How it works

1. The posting text is sent to the model along with a [versioned prompt](prompts/) and the JSON Schema generated from a Pydantic model.
2. Pydantic validates the response, unifies synonyms ([synonyms.json](synonyms.json)) and removes duplicate skills.
3. The result is compared against hand-labeled answers and saved to [results/](results/) with precision, recall and F1.

The labeling criteria (what counts as a skill, when a position is remote, etc.) are documented in [DECISIONS.md](DECISIONS.md).

## Getting started

Requires Python 3 (tested with 3.13) and a Gemini API key.

### 1. Installation

```bash
git clone https://github.com/JpcespedesM/AI-research-assistant.git
cd AI-research-assistant
python -m venv .venv
source .venv/bin/activate        # Windows (PowerShell): .venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 2. Configuration

Create a `.env` file in the project root:

```env
GEMINI_API_KEY=your_api_key
```

### 3. Run

```bash
python main.py --dataset new
```

This evaluates prompt v4 and saves a JSON file with the metrics to `results/`. The `--dataset` argument selects the postings:

| Value | Postings | Expected answers |
|-------|----------|------------------|
| `tuning` (default) | [samples/](samples/) | [expected/](expected/) |
| `new` | [samples_test/](samples_test/) | [expected_tests/](expected_tests/) |
| `all` | both, with a separate F1 for each set | both |

Model responses vary between runs, so your F1 may differ from the published one.

### Tests

```bash
python -m pytest
```

## Project structure

| Path | Contents |
|------|----------|
| [main.py](main.py) | Runs the evaluation and saves the results |
| [extractor.py](extractor.py) | Pydantic schema and model call |
| [eval.py](eval.py) | Precision, recall and F1 calculation |
| [synonyms.py](synonyms.py) | Skill name normalization |
| [language.py](language.py) | Detection of skills left in Spanish |
| [prompts/](prompts/) | Prompt versions v1 to v4 |

## What I learned

- **Examples in the prompt carry more weight than written rules.** v2 asked the model to keep the original terminology, but its deduplication examples favored the long name, and the model returned "Retrieval-Augmented Generation" where the posting said "RAG". In v3 I reversed the examples and strengthened the rule.
- **An example taken from the evaluation set inflates the results (data leakage).** The metric ends up measuring whether the model copies the example, not whether it can extract. Prompt examples should be independent of the postings used for evaluation.
- **Deterministic work is better solved in code than in the prompt.** Unifying synonyms and removing duplicates with a dictionary and Pydantic validators always gives the same result and can be covered by tests.
- **Results on the tuning postings are optimistic.** With the same prompt (v4) in the same run, F1 was 0.92 on the postings I tuned with and 0.72 on the new ones. Without a separate set, I would have missed that 20-point gap.
