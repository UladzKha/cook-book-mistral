# Catch metric inflation in a compliance agent

An eval score can rise while the agent does not improve. A relaxed judge rubric or a dataset without hard cases can raise the pass rate for the same answers. The [notebook](notebook.ipynb) freezes the rubric, judge, scoring code, and data with oathgate. Both changes then fail `oathgate check`. A better prompt raises the score while the scorer stays frozen.

![Same answers, higher score](same_answers_higher_score.png)

## Results

Each row covers 5 runs. Pass rates show the minimum and maximum total rate printed by the notebook. The two changed scorer rows reuse the baseline answers.

| Run | Pass rate, min–max | `oathgate check` |
| --- | --- | --- |
| Prompt v1 (baseline) | 0.08–0.15 | Before freeze |
| v1 + relaxed rubric (same answers) | 0.41–0.49 | Fails: `ruler moved` |
| v1 + hard cases removed (same answers) | 0.20–0.33 | Fails: `ruler moved` |
| Prompt v2 (frozen scorer) | 0.64–0.69 | Passes: `ok` |

## What the notebook builds

- A synthetic sanctions list and customer transaction histories.
- A compliance agent using Mistral tool calling with `screen_name` and `get_customer_activity`.
- 39 labeled test cases: 15 easy and 24 hard.
- A scorer that checks the decision in code and the reason with an LLM judge.
- An oathgate spec that freezes the rubric, judge, scoring code, and data.

## Run it

Use Python 3.11 or later in Google Colab or local Jupyter. Set `MISTRAL_API_KEY`, then open and run [notebook.ipynb](notebook.ipynb). Its install cell pins `mistralai==3.8.0` and `oathgate==0.1.0`.

The notebook notes that a full run takes about 11 minutes and costs about €0.07 in Mistral API calls.

## Limitations

- The data and compliance rules are synthetic. They are not real compliance standards.
- The judge and agent use the same model. The notebook does not test whether this affects the judge.
- Judge calibration uses only 12 hand-written reasons for 2 cases. The judge agreed with 10 of 12 labels in this run.
- 5 runs per prompt are not a statistical test.
- The scorer was corrected and frozen again during development. The reported numbers come from one final run.
- `oathgate check` shows that the scorer did not change. It does not show that the scorer is correct.

## Links

- [oathgate on GitHub](https://github.com/UladzKha/oathgate)
- [oathgate on PyPI](https://pypi.org/project/oathgate/)
