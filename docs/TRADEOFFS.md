# Design Tradeoffs

## Why This Problem?

The project focuses on customer service triage because support breakdowns are a direct source of poor ecommerce experience: delayed responses, template replies, unclear ownership, and no follow-up. A triage layer is useful because it improves the first step of the workflow: classify the issue, understand urgency, route correctly, and draft a specific reply.

## Model Choice: Groq vs Claude

### Groq with Llama 3.3 70B

- Cost: free tier friendly for a demo and repeated evaluations.
- Speed: fast enough for interactive support triage.
- Integration: OpenAI-compatible chat completions endpoint.
- Tradeoff: quality may be less consistent on nuance such as sarcasm, Arabic tone, and confidence calibration.

### Claude or other paid frontier models

- Likely stronger on tone and nuanced reasoning.
- Better candidate for production-quality Arabic and escalation judgment.
- Not chosen because this build optimized for zero-cost iteration and a short deadline.

## Architecture Choices

### FastAPI Backend

FastAPI gives a small, readable service boundary with built-in request handling and easy local development. Pydantic validation is important because model output is probabilistic; bad JSON or invalid labels should fail early instead of silently entering a support workflow.

### Prompt-First Rules

The classification rules live in `backend/system_prompt.txt` so they can be reviewed and tuned without changing application code. This is useful during evaluation because failure modes often require prompt changes before they require code changes.

### Fallback Rules

The backend includes a deterministic fallback for Groq outages and rate limits. The tradeoff is that it can overfit known patterns and is less flexible than the LLM, but it keeps the triage workflow alive and makes failure behavior explicit instead of returning a 500 error to the frontend.

### React Frontend

The frontend is intentionally simple: one input area, one result panel, response tabs, urgency badge, and routing section. That mirrors the workflow a support lead would test during a demo.

### Evaluation CSV

The 42 labeled scenarios are stored in CSV because it is easy to inspect, update, and compare against model predictions. The evaluator writes both machine-readable JSON and a markdown report so failures can be reviewed quickly.

## What We Would Do With 5 More Hours

1. Add human feedback: allow support agents to mark predictions as correct or incorrect.
2. Add regression tests: preserve known hard cases like sarcasm, safety issues, and refund/payment ambiguity.
3. Improve Arabic quality: review generated responses with a native speaker and add stronger tone examples.
4. Add analytics: track category volume, escalation rate, and confidence over time.
5. Compare models: run the same eval set across Groq, Claude, and GPT models to measure quality versus cost.
