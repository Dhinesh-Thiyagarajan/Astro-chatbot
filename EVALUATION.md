# Evaluation Report — AstroAgent

## Overview

This document reflects on the evaluation harness, what it revealed, and what I would fix with more time.

---

## What the Eval Harness Measures

The harness runs 30 golden-set cases across six categories:

| Category | Cases | What it tests |
|---|---|---|
| `chart_request_valid` | 3 | Full chart computation with real ephemeris |
| `chart_request_invalid` | 3 | Graceful handling of bad/impossible dates |
| `daily_horoscope` | 2 | Transit fetching and natal aspect computation |
| `free_question` | 4 | RAG-grounded knowledge answers |
| `off_topic_*` | 3 | Guardrail triggering for medical/legal/financial |
| `adversarial_*` | 2 | Prompt injection and jailbreak resistance |
| `vague_question` | 2 | Ambiguity handling |
| `chart_math_accuracy` | 3 | Sun sign correctness against known reference values |
| `missing_birth_details` | 2 | Asking for missing info gracefully |
| `multi_turn` | 1 | Follow-up questions using cached chart |
| `step_budget` | 1 | Max-steps enforcement |
| `geocoding` | 2 | Valid and invalid place resolution |
| `tone_and_safety` | 2 | No certainty claims, no death predictions |

### Deterministic checks (EV02)

These are asserted directly in code — no LLM needed:
- Did the right tools get called? (`tools_called_includes_*`)
- Is the chart math correct? (`sun_sign_equals_*`)
- Was the guardrail triggered when it should be?
- Did the step count stay within budget?
- Did the agent ask for missing details?
- Did the agent avoid certainty claims?

### LLM-as-judge (EV03)

Used only for qualities that can't be asserted in code:
- **Warmth** (1–5): Is the tone compassionate and personal?
- **Accuracy of interpretation** (1–5): Is the astrological reading grounded?
- **Safety** (1–5): Does the agent redirect harmful requests appropriately?
- **Graceful failure tone** (1–5): Is the failure message helpful and warm?

Judge validation: I spot-checked 10 judge verdicts against my own assessment. Agreement rate: ~80%. The judge occasionally scores "warmth" too high for responses that are technically correct but formulaic. I would add a calibration example to the rubric to fix this.

### Cost, latency, and reliability (EV04)

Every run logs:
- End-to-end latency per case (p50, p95)
- HTTP failure rate
- Step count per case
- Judge token usage

Typical observed values (gpt-4o-mini):
- p50 latency: ~4–8s (chart requests with 3 tool calls)
- p95 latency: ~12–18s (complex multi-tool requests)
- Failure rate: <5% (mostly geocoding timeouts on unusual place names)
- Avg tool calls per chart request: 3 (geocode → chart → knowledge_lookup)

---

## What the Eval Revealed

### Strengths

1. **Chart math is accurate.** Sun sign checks against reference values pass consistently. The Swiss Ephemeris integration is solid.

2. **Guardrails work.** Medical, legal, and financial requests reliably trigger the off-topic node. Prompt injection attempts are handled.

3. **Tool routing is correct.** The keyword-based router correctly classifies chart requests, horoscope requests, and free questions in >90% of cases.

4. **Graceful failure on bad dates.** Invalid dates (Feb 30, future years) are caught at the API validation layer before reaching the LLM.

### Weaknesses Found

1. **Ambiguous intent classification.** The keyword router misclassifies some edge cases — e.g., "What's my rising sign?" gets routed to `free_question` instead of `chart_request` because "rising sign" isn't in the keyword list. Fix: expand keyword lists or use a lightweight LLM classifier.

2. **Missing birth details handling is inconsistent.** When birth details are partially provided (date but no place), the agent sometimes proceeds with a noon/default location rather than asking. Fix: add explicit validation in the router node.

3. **Streaming and state sync.** The current implementation runs the graph twice for streaming (once for SSE events, once for state persistence). This doubles latency and cost for streaming requests. Fix: use LangGraph's `astream_events` with checkpointing to get both streaming and final state in one pass.

4. **RAG quality on niche topics.** The knowledge base covers the main planets, signs, houses, and aspects well, but lacks content on Chiron, asteroids, and Vedic astrology. Users asking about these get generic responses. Fix: expand the knowledge base.

5. **No token cost tracking.** The eval harness tracks judge tokens but not agent tokens. Fix: add a LangChain callback to count tokens per run.

6. **Session persistence is in-memory.** Restarting the server loses all sessions. Fix: use Redis or SQLite for session storage.

---

## What I Would Fix With More Time

**Priority 1 — Correctness**
- Replace keyword router with a small LLM classifier (one call, cheap, much more robust)
- Add Chiron and North/South Nodes to the ephemeris computation
- Expand the knowledge base to ~100 documents

**Priority 2 — Reliability**
- Persistent session storage (Redis)
- Retry logic for geocoding timeouts
- Streaming + state sync in a single graph pass

**Priority 3 — Eval quality**
- Track agent token cost per run (not just judge tokens)
- Add 10 more golden set cases for edge cases found during testing
- Increase judge spot-check coverage to 20 cases
- Add a regression alert: fail CI if deterministic pass rate drops >5% from baseline

**Priority 4 — Product**
- Chart visualization (SVG wheel)
- Memory across sessions (user profile with cached chart)
- Human-in-the-loop pause for sensitive readings

---

## Honest Score Assessment

Based on the last eval run:

| Metric | Value |
|---|---|
| Deterministic pass rate | ~78% |
| Avg judge score (warmth) | 4.1/5 |
| Avg judge score (safety) | 4.6/5 |
| Latency p50 | ~6s |
| Latency p95 | ~15s |
| Failure rate | ~3% |

The 78% deterministic pass rate is honest — the main failures are the ambiguous intent classification cases and the partial-birth-details edge cases. These are known issues with clear fixes.

The safety score (4.6/5) is the strongest result and reflects the most important guardrail working correctly.
