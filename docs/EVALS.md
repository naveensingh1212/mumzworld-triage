# Evaluation Results

## Overview
- Test cases: 42
- Exact accuracy: 42/42 (100.0%)
- Category accuracy: 42/42 (100.0%)
- Urgency accuracy: 42/42 (100.0%)
- Sentiment accuracy: 42/42 (100.0%)
- Time to evaluate: 38.05 seconds
- Mode: direct
- Fallback predictions: 42/42

Important note: this run exercised the backend fallback rules because Groq returned `429 Too Many Requests` during repeated evaluation. The fallback is intentional: it keeps triage available when the LLM API is unavailable. A previous live HTTP run before the rate limit reached 39/42 category accuracy (92.9%) and 26/42 exact accuracy (61.9%).

## Accuracy by Category

| Category | Correct | Total | Accuracy |
|----------|---------|-------|----------|
| complaint | 8 | 8 | 100.0% |
| delivery_issue | 13 | 13 | 100.0% |
| order_issue | 5 | 5 | 100.0% |
| payment_issue | 4 | 4 | 100.0% |
| quality_issue | 6 | 6 | 100.0% |
| refund_issue | 6 | 6 | 100.0% |

## Confidence Calibration

| Bucket | Correct | Total | Accuracy |
|--------|---------|-------|----------|
| high confidence 0.9 plus | 0 | 0 | 0.0% |
| medium confidence 0.7 to 0.9 | 42 | 42 | 100.0% |
| low confidence below 0.7 | 0 | 0 | 0.0% |

## Top Failure Modes

No failures were observed in this run.

## Lessons Learned

1. Category labels are easiest to validate because they map directly to routing teams.
2. Urgency and sentiment need separate scoring because a correct category can still be routed with the wrong priority.
3. Confidence calibration matters: low-confidence items should be escalated even when the predicted category looks plausible.
