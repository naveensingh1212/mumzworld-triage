# Why Evals Matter

Evals are tests for the AI part of the project.

The frontend shows that the product looks good. The backend shows that the app can call an AI model. But evals answer the most important question: is the AI actually classifying customer emails correctly?

For this project, the eval file uses 42 realistic customer support emails. Each row already has the correct answer:

- expected category
- expected urgency
- expected sentiment

The evaluator runs every email through the triage system, compares the model output to the expected answer, and produces accuracy numbers.

This matters because a reviewer can trust a measured system more than a single demo. Instead of saying "it seems to work," you can say:

> I evaluated it on 42 labeled customer support cases and measured category, urgency, and sentiment accuracy.

## Why Not Just Use The UI?

The UI tests one message at a time. That is useful for demos, but it does not prove accuracy.

Evals test many cases at once, including difficult examples:

- late delivery
- refund delay
- double charge
- wrong item
- damaged product
- angry complaint
- urgent child-care situation

## API Call Control

One eval row usually means one backend classification call. With 42 rows, a normal eval should be about 42 calls.

The evaluator defaults to one retry now to avoid burning Groq quota. If Groq rate-limits the app, the backend uses fallback rules so the demo does not break.
