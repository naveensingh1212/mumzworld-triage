from typing import Literal

from pydantic import BaseModel, Field


Category = Literal[
    "delivery_issue",
    "refund_issue",
    "quality_issue",
    "payment_issue",
    "order_issue",
    "complaint",
    "other",
]
Urgency = Literal["critical", "high", "medium", "low"]
Sentiment = Literal["angry", "frustrated", "neutral", "pleading"]
RoutePrimary = Literal[
    "logistics",
    "finance",
    "quality_control",
    "customer_success",
    "escalation",
]


class EmailClassification(BaseModel):
    category: Category
    subcategory: str
    urgency: Urgency
    sentiment: Sentiment
    confidence: float = Field(..., ge=0, le=1)
    reasoning: str
    response_en: str
    response_ar: str
    route_primary: RoutePrimary
    route_escalate: bool


CustomerEmailClassification = EmailClassification
