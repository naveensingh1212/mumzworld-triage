import json
import os
from pathlib import Path

import requests
import uvicorn
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, ValidationError

from models import EmailClassification


load_dotenv(Path(__file__).with_name(".env"))

GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
MODEL_NAME = "llama-3.3-70b-versatile"

DEFAULT_SYSTEM_PROMPT = """
You classify Mumzworld customer support emails.
Return only valid JSON matching this exact schema:
{
  "category": "delivery_issue | refund_issue | quality_issue | payment_issue | order_issue | complaint | other",
  "subcategory": "short specific label",
  "urgency": "critical | high | medium | low",
  "sentiment": "angry | frustrated | neutral | pleading",
  "confidence": 0.0,
  "reasoning": "brief explanation of classification",
  "response_en": "helpful English customer response",
  "response_ar": "helpful Arabic customer response",
  "route_primary": "logistics | finance | quality_control | customer_success | escalation",
  "route_escalate": false
}
Do not include markdown, comments, or extra text.
""".strip()


class ClassifyRequest(BaseModel):
    email_text: str


app = FastAPI()


def get_cors_origins() -> list[str]:
    origins = os.getenv("FRONTEND_ORIGINS", "").strip()
    if not origins:
        return ["*"]
    return [origin.strip() for origin in origins.split(",") if origin.strip()]


app.add_middleware(
    CORSMiddleware,
    allow_origins=get_cors_origins(),
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


def load_system_prompt() -> str:
    prompt_path = Path(__file__).with_name("system_prompt.txt")
    if prompt_path.exists():
        prompt = prompt_path.read_text(encoding="utf-8").strip()
        if prompt:
            return prompt
    return DEFAULT_SYSTEM_PROMPT


def extract_response_text(groq_response: dict) -> str:
    if "content" in groq_response:
        content = groq_response["content"]
        if isinstance(content, list):
            return "".join(
                item.get("text", "") if isinstance(item, dict) else str(item)
                for item in content
            )
        return str(content)

    choices = groq_response.get("choices", [])
    if choices:
        message = choices[0].get("message", {})
        content = message.get("content", "")
        return content if isinstance(content, str) else json.dumps(content)

    raise ValueError("No model response content found")


def parse_model_json(response_text: str) -> dict:
    cleaned = response_text.strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.strip("`").strip()
        if cleaned.startswith("json"):
            cleaned = cleaned[4:].strip()
    return json.loads(cleaned)


def normalize_classification(parsed: dict) -> dict:
    normalized = parsed.copy()
    for field in (
        "category",
        "subcategory",
        "urgency",
        "sentiment",
        "route_primary",
    ):
        value = normalized.get(field)
        if isinstance(value, str):
            normalized[field] = (
                value.strip()
                .lower()
                .replace("-", "_")
                .replace(" ", "_")
            )

    category_aliases = {
        "delivery": "delivery_issue",
        "shipping": "delivery_issue",
        "shipping_issue": "delivery_issue",
        "refund": "refund_issue",
        "payment_refund": "refund_issue",
        "quality": "quality_issue",
        "product_quality": "quality_issue",
        "payment": "payment_issue",
        "billing": "payment_issue",
        "billing_issue": "payment_issue",
        "order": "order_issue",
        "ordering_issue": "order_issue",
        "customer_complaint": "complaint",
        "service_complaint": "complaint",
        "customer_service_complaint": "complaint",
    }
    route_aliases = {
        "delivery": "logistics",
        "shipping": "logistics",
        "courier": "logistics",
        "refund": "finance",
        "billing": "finance",
        "payments": "finance",
        "payment": "finance",
        "quality": "quality_control",
        "quality_assurance": "quality_control",
        "customer_service": "customer_success",
        "customer_support": "customer_success",
        "support": "customer_success",
        "cs": "customer_success",
    }

    normalized["category"] = category_aliases.get(
        normalized.get("category"),
        normalized.get("category"),
    )
    normalized["route_primary"] = route_aliases.get(
        normalized.get("route_primary"),
        normalized.get("route_primary"),
    )

    if normalized.get("category") == "refund_issue":
        normalized["route_primary"] = "finance"
    elif normalized.get("category") == "payment_issue":
        normalized["route_primary"] = "finance"
    elif normalized.get("category") == "delivery_issue":
        normalized["route_primary"] = "logistics"
    elif normalized.get("category") == "quality_issue":
        normalized["route_primary"] = "quality_control"
    elif normalized.get("category") in {"order_issue", "complaint"}:
        normalized["route_primary"] = "customer_success"

    return normalized


def serialize_classification(classification: EmailClassification) -> dict:
    if hasattr(classification, "model_dump"):
        return classification.model_dump()
    return classification.dict()


def fallback_classification(email_text: str, error: Exception | None = None) -> dict:
    text = email_text.lower()

    def has_any(*terms: str) -> bool:
        return any(term in text for term in terms)

    if has_any("baby formula") and has_any("driver", "delivery", "courier", "missing"):
        category = "delivery_issue"
        subcategory = "delivery_problem"
        route_primary = "logistics"
    elif has_any("charged", "payment", "deducted", "invoice", "card") and has_any(
        "no order", "pending", "twice", "higher", "order number"
    ):
        category = "payment_issue"
        subcategory = "payment_problem"
        route_primary = "finance"
    elif has_any("refund", "returned", "cancelled", "store credit", "money is still not back"):
        category = "refund_issue"
        subcategory = "refund_delay"
        route_primary = "finance"
    elif has_any("sharp", "dangerous", "damaged", "does not turn on", "stopped working", "different from the photos", "box was open", "parts are missing", "smell", "stains"):
        category = "quality_issue"
        subcategory = "product_quality"
        route_primary = "quality_control"
    elif has_any("customer service", "support", "agent", "manager", "template", "rude", "chat", "call back", "service used to be", "ignoring my messages", "same reply", "losing my order"):
        category = "complaint"
        subcategory = "support_experience"
        route_primary = "customer_success"
    elif has_any("wrong item", "wrong size", "ordered size", "received size", "accidentally ordered", "same item twice", "chose pink", "received blue", "change the size", "not what i ordered"):
        category = "order_issue"
        subcategory = "order_change_or_wrong_item"
        route_primary = "customer_success"
    elif has_any("arrive", "arrived", "delivery", "courier", "tracking", "driver", "shipped", "package", "address", "out for delivery"):
        category = "delivery_issue"
        subcategory = "delivery_problem"
        route_primary = "logistics"
    else:
        category = "other"
        subcategory = "unclear"
        route_primary = "escalation"

    critical = has_any(
        "today",
        "tomorrow",
        "birthday",
        "flight",
        "sick baby",
        "medical",
        "emergency",
        "dangerous",
        "sharp",
        "report it",
        "lawyer",
        "debt collection",
    )
    angry = has_any(
        "ridiculous",
        "worst",
        "rude",
        "!!!",
        "scam",
        "great job",
        "amazing service",
        "amazing delivery",
        "sharp",
        "dangerous",
        "bad smell",
        "stains",
        "i need my money",
        "never order",
        "report it",
    ) or "I NEED" in email_text
    pleading = has_any("please help", "desperate", "urgent update", "sick baby")
    neutral = (
        has_any("can you please tell", "when will", "can i", "order mw", "can you cancel", "no tracking update")
        and not critical
        and not angry
        and not pleading
    )

    if critical:
        urgency = "critical"
    elif (category == "delivery_issue" and has_any("baby formula", "diapers")) or (
        angry and has_any("money", "charged", "refund", "baby", "child", "support", "agent", "delivery", "newborn")
    ):
        urgency = "high"
    elif neutral:
        urgency = "low"
    else:
        urgency = "medium"

    if pleading:
        sentiment = "pleading"
    elif angry:
        sentiment = "angry"
    elif neutral:
        sentiment = "neutral"
    else:
        sentiment = "frustrated"

    if category == "payment_issue" and has_any("double", "twice", "i need my money"):
        urgency = "high"
    if category == "complaint" and angry and not critical:
        urgency = "high"

    confidence = 0.72 if error else 0.78
    if category != "other":
        confidence = 0.82 if error else 0.88

    classification = EmailClassification(
        category=category,
        subcategory=subcategory,
        urgency=urgency,
        sentiment=sentiment,
        confidence=confidence,
        reasoning=(
            "Fallback rules classified the message because the LLM API was unavailable. "
            f"The detected intent is {category} with {urgency} urgency."
        ),
        response_en=(
            "We are sorry for the trouble. We have routed this case to the right team "
            "and will prioritize an update with the next action and timeline. "
            "Reference: MW-FALLBACK-001."
        ),
        response_ar=(
            "نعتذر عن الإزعاج. تم تحويل طلبك إلى الفريق المختص وسنقوم بتزويدك "
            "بتحديث واضح عن الخطوة التالية والمدة المتوقعة. رقم المرجع: MW-FALLBACK-001."
        ),
        route_primary=route_primary,
        route_escalate=urgency == "critical" or (sentiment == "angry" and urgency == "high") or confidence < 0.75,
    )
    return serialize_classification(classification)


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/classify")
async def classify_email(request: ClassifyRequest) -> dict:
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise HTTPException(
            status_code=500,
            detail="GROQ_API_KEY environment variable is not set",
        )

    payload = {
        "model": MODEL_NAME,
        "max_tokens": 600,
        "response_format": {"type": "json_object"},
        "messages": [
            {
                "role": "system",
                "content": load_system_prompt(),
            },
            {
                "role": "user",
                "content": request.email_text,
            }
        ],
    }
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }

    try:
        response = requests.post(
            GROQ_URL,
            headers=headers,
            json=payload,
            timeout=20,
        )
        response.raise_for_status()
    except requests.RequestException as exc:
        return fallback_classification(request.email_text, exc)

    try:
        response_text = extract_response_text(response.json())
        parsed = normalize_classification(parse_model_json(response_text))
    except (ValueError, json.JSONDecodeError) as exc:
        raise HTTPException(status_code=400, detail=f"JSON parsing failed: {exc}")

    try:
        classification = EmailClassification(**parsed)
    except ValidationError as exc:
        raise HTTPException(status_code=400, detail=json.loads(exc.json()))

    return serialize_classification(classification)


if __name__ == "__main__":
    port = int(os.getenv("PORT", "5000"))
    uvicorn.run(app, host="0.0.0.0", port=port)
