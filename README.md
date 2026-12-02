# Groundedness Checker

A small, dependency-free Python CLI that checks whether individual claims in an AI-generated answer are supported by a reference text.

Built for the take-home brief: provide a reference document and an answer, then return a verdict for each answer claim with the closest reference sentence as evidence.

## Requirements

- Python 3.10+
- No paid API, external service, or third-party package required

## Run it

From the project root:

```bash
python main.py --reference examples/reference.txt --answer examples/answer.txt
```

The command prints JSON containing:
- `overall_verdict`
- one verdict per claim
- the closest reference sentence (`evidence`)
- a short explanation

Possible per-claim verdicts are `SUPPORTED`, `UNSUPPORTED`, and `CONTRADICTED`. The overall verdict can also be `PARTIALLY_SUPPORTED` or `NO_CLAIMS`.

## Run the tests

```bash
python -m unittest discover -s tests -v
```

The tests cover the three hand-written examples (supported, unsupported, and mixed/partially supported), evidence fields, and an empty answer.

## Example cases

The reference policy is in `examples/reference.txt`. The three required examples are defined in `examples/test_cases.py`:

1. **Supported:** employee can request 20 days of paid leave.
2. **Unsupported/contradicted:** answer says 30 days, while the reference says 20.
3. **Partially supported:** first claim matches the policy, second claim reverses the carry-forward rule.

## How it works

1. Split the answer into sentence-sized claims.
2. Split the reference into sentences.
3. Normalize text and remove common stop words.
4. Score each claim against each reference sentence using claim-token overlap.
5. Check close matches for conflicting numbers and negation.
6. Return the closest sentence as evidence and a verdict.

The implementation is deliberately deterministic and easy to inspect. It uses only the Python standard library.

## Limitations / what I would change

This is a heuristic baseline, not semantic entailment. It can miss paraphrases (for example, “annual leave” versus “paid time off”), misunderstand scope or exceptions, and be fooled by sentences that share many words but express different meanings. Negation detection is intentionally simple and does not understand complex language such as “not only” or double negatives. Sentence splitting can also be imperfect.

With more time, I would add a broader adversarial test set and replace the overlap heuristic with a calibrated natural-language-inference model, while keeping evidence sentences visible and requiring human review for uncertain cases.

## Design choices

- **No external API:** the brief allows deterministic checks and does not require a paid model.
- **Evidence included:** reviewers can inspect why a claim received its verdict.
- **Contradiction is separate:** a clearly conflicting number or negation is more informative than simply calling it unsupported.
- **No confidence claims:** the overlap score is used internally as a simple rule, not presented as a probability.

## Repository hygiene

No API keys, credentials, employer code, or private data are included.
