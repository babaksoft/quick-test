# Implementation Records

## Slice 1 · Tutor with the Responses API

The Tutor accepts a question and a learner level, calls the Responses API
directly, and reports latency and token counts. The original live check used
`gpt-4o-mini` and the same embeddings question at all three levels. The
[recorded sample](src/quick_test/openai/tutor/sample-output.md) predates the
prompt and model refresh.

## Slice 1 follow-up · Live experiment budget

- The Tutor now uses `gpt-6-luna`, with a per-invocation `--budget` of
  $0.05 by default. SDK retries are disabled so one reservation covers one
  attempt. The legacy demo is outside this budget and ledger.
- The Pydantic registry loads model capabilities, context and output limits,
  and Standard USD rates verified on 2027-01-01 from the packaged
  [JSON file](src/quick_test/experiments/model_registry.json). The Tutor uses the 30-minute
  cache policy and accounts for long-context pricing above 272,000 input
  tokens. [OpenAI model specification](https://developers.openai.com/api/docs/models/gpt-6-luna)
  · [OpenAI pricing](https://developers.openai.com/api/docs/pricing)
  · [OpenAI prompt caching](https://developers.openai.com/api/docs/guides/prompt-caching)
- The local SQLite ledger records pending reservations, denials, reconciled
  token costs, and unresolved usage. A call with missing billing details
  retains its reservation for the rest of the invocation.
- `./scripts/check.sh` passed all 17 tests, including mocked checks for both
  topics across all three levels, budget denial, reservation reuse,
  connection failure, missing usage, and ledger entries. A CLI smoke check
  with `--budget 0` recorded a denial in SQLite without opening an API
  connection. The updated prompt and model have yet to be verified with a
  live run.

### Tutor benchmark

Use “What are text embeddings, and why use cosine similarity with them?”
at all three levels. Review the answer for the following:

| Level | What to look for |
| --- | --- |
| Beginner | Describes embeddings intuitively. Uses a familiar example such as arrows pointing in the same direction despite different lengths. Treats the score as a clue about meaning. |
| Intermediate | Explains how cosine compares vector direction with a checkable example or calculation. Distinguishes vector magnitude from source text length. |
| Advanced | States the equivalence to the dot product of nonzero, L2-normalized vectors. Explains a trade-off of discarding magnitude and a setting where retaining it matters. |

Repeat the comparison with “Why do databases use indexes?” Look for an
intuitive example at Beginner, a concrete query and write trade-off at
Intermediate, and details such as index selection, selectivity, or access
paths at Advanced. The benchmark criteria guide the review of answers.
