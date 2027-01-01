# Agentic AI Learning Plan

Give each slice one main behavior and a check that shows it works. Build the
working path first, then add controls where their effect is easy to observe.
Keep each lab in a self-contained package under `src/quick_test/` and reuse
the same examples when comparing models or frameworks.

## First Slices

Use embeddings as the first Tutor topic. Ask the same questions at Beginner,
Intermediate, and Advanced levels so the answers are easy to compare.

| Slice | Build | Done when |
| --- | --- | --- |
| 1. Tutor with the Responses API | Make a small CLI that accepts a question and level. Call one OpenAI model directly through the Responses API. Record latency and token usage. | The same question produces accurate explanations appropriate for all three levels. Mock the API in unit tests and use one manual run to review the live answers. |
| 2. Tutor with the Agents SDK | Run the same task using the installed OpenAI Agents SDK. Set a turn limit and an output-token limit. | The same questions work through the agent, and a test shows it stops cleanly at the turn limit. |
| 3. Tutor with one tool | Add a read-only lesson lookup with a schema and argument validation. Treat lesson text as data and handle missing lessons and tool failures. | A simple question skips lookup. Tests cover invalid arguments, a missing lesson, a tool failure, and a fixture containing instructions the Tutor should ignore. |

Slice 1 is implemented. Mocked API tests cover all three levels and the CLI
metrics. A live comparison used the same embeddings question at each level and
reported latency and token counts for every answer. The
[README comparison command](README.md#running-experiments) repeats that check.

## Model and Framework Choices

- Use project OpenAI credits for direct Responses API inference calls and
  try OpenAI embeddings when a lab needs retrieval. The project owner
  manages the restricted OpenAI key.
- Use the project owner's AWS account and a short-lived Bedrock API key for
  development experiments. Start with one Bedrock model, then explore Claude,
  Llama, Amazon, and Mistral models as needed. Keep both providers' credentials
  in the local environment and out of logs and version control.
- Start agent work with the OpenAI Agents SDK. Compare LangGraph and CrewAI
  later by porting one working lab and running the same checks.

## Backlog

- [ ] **Second model provider.** Run the Tutor questions with one Bedrock
  model. Add a small model selector with provider adapters once there are two
  integrations to compare. Compare answer quality, latency, token usage, and
  estimated spend. Use those measurements to try per-request token and spend
  budgets.
- [ ] **Mentor lab.** Generate a small runnable example with setup steps and
  expected output, matched to the selected level. Run sample snippets locally
  during testing. If the agent gains an execution tool, require human approval
  before it runs and test the denial path.
- [ ] **Interviewer lab.** Offer study questions with sample answers, then run
  a mock interview one question at a time. Give feedback with a simple rubric
  and summarize progress. Start with in-memory state, checkpoint after each
  answer, and test resuming a session and keeping long chats within a context
  budget.
- [ ] **Shared chat lab.** Route requests to the Tutor, Mentor, or Interviewer.
  Keep follow-ups with an active interview and try a handoff from a Tutor
  explanation to a Mentor example. Test input, output, and tool guardrails at
  the relevant steps. Evaluate model behavior using final answers, short
  user-facing explanations, tool calls, and outcomes. Keep private model
  reasoning out of chat history and diagnostics.
- [ ] **Framework comparison.** Port a small lab to LangGraph or CrewAI and
  use the same checks to compare tool calls, state, and stopping behavior.
- [ ] **First app feature.** Carry the Tutor through
  `UI → API Client → API → Service → Infrastructure Adapter → Persistence`.
  As FastAPI takes shape, practice typed request and response schemas,
  consistent errors, dependency wiring, and API tests. Use PostgreSQL to
  resume chats, then persist interview progress when that feature follows.
- [ ] **Operator view.** Trace routing and model calls in Phoenix, measure
  request counts, errors, and response times in Prometheus, and save
  diagnostic events in PostgreSQL. Use request IDs to link events and traces.
  Keep credentials and chat content out of diagnostics by default.

## Keeping the Docs Current

Update the README when setup or usage changes and update this plan as slices
finish or priorities change. Add `DESIGN.md` when the first lab moves into
FastAPI and the app has boundaries worth documenting. Add numbered decision
records and an index at `docs/adr/README.md` when there is a decision worth
revisiting. The model selector is a candidate once both providers are in use.
