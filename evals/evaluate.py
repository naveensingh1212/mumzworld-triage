import argparse
import asyncio
import csv
import json
import sys
import time
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

import requests


ROOT = Path(__file__).resolve().parents[1]
BACKEND_DIR = ROOT / "backend"
DEFAULT_CSV = ROOT / "data" / "customer_email_scenarios.csv"
DEFAULT_JSON = ROOT / "eval_results.json"
DEFAULT_MARKDOWN = ROOT / "docs" / "EVALS.md"


def load_rows(csv_path):
    if not csv_path.exists():
        raise FileNotFoundError(f"CSV file not found: {csv_path}")
    if csv_path.stat().st_size == 0:
        raise ValueError(f"CSV file is empty: {csv_path}")

    with csv_path.open(newline="", encoding="utf-8") as file:
        rows = list(csv.DictReader(file))

    required = {"id", "email_text", "expected_category", "expected_urgency", "expected_sentiment"}
    missing = required - set(rows[0].keys()) if rows else required
    if missing:
        raise ValueError(f"CSV missing required columns: {', '.join(sorted(missing))}")
    return rows


def classify_http(email_text, api_url, timeout):
    response = requests.post(
        api_url,
        json={"email_text": email_text},
        timeout=timeout,
    )
    response.raise_for_status()
    return response.json()


async def classify_direct_async(email_text):
    if str(BACKEND_DIR) not in sys.path:
        sys.path.insert(0, str(BACKEND_DIR))

    from app import ClassifyRequest, classify_email

    return await classify_email(ClassifyRequest(email_text=email_text))


def classify_direct(email_text):
    return asyncio.run(classify_direct_async(email_text))


def confidence_bucket(confidence):
    if confidence >= 0.9:
        return "high_confidence_0.9_plus"
    if confidence >= 0.7:
        return "medium_confidence_0.7_to_0.9"
    return "low_confidence_below_0.7"


def pct(correct, total):
    return round((correct / total) * 100, 1) if total else 0.0


def evaluate(rows, mode, api_url, timeout, retries, delay):
    results = []
    category_totals = Counter()
    category_correct = Counter()
    urgency_totals = Counter()
    urgency_correct = Counter()
    sentiment_totals = Counter()
    sentiment_correct = Counter()
    bucket_totals = Counter()
    bucket_correct = Counter()
    failures = []
    fallback_count = 0

    started = time.time()

    for index, row in enumerate(rows, start=1):
        expected_category = row["expected_category"].strip()
        expected_urgency = row["expected_urgency"].strip()
        expected_sentiment = row["expected_sentiment"].strip()
        category_totals[expected_category] += 1
        urgency_totals[expected_urgency] += 1
        sentiment_totals[expected_sentiment] += 1

        print(f"[{index}/{len(rows)}] {row['id']}...", flush=True)

        prediction = {}
        error = None
        for attempt in range(1, retries + 1):
            try:
                prediction = (
                    classify_http(row["email_text"], api_url, timeout)
                    if mode == "http"
                    else classify_direct(row["email_text"])
                )
                error = None
                break
            except Exception as exc:
                error = str(exc)
                if attempt < retries:
                    time.sleep(delay * attempt)

        predicted_category = prediction.get("category")
        predicted_urgency = prediction.get("urgency")
        predicted_sentiment = prediction.get("sentiment")
        confidence = prediction.get("confidence")
        try:
            confidence_value = float(confidence)
        except (TypeError, ValueError):
            confidence_value = 0.0

        reasoning = str(prediction.get("reasoning", ""))
        if "fallback rules" in reasoning.lower():
            fallback_count += 1

        category_match = predicted_category == expected_category
        urgency_match = predicted_urgency == expected_urgency
        sentiment_match = predicted_sentiment == expected_sentiment
        exact_match = category_match and urgency_match and sentiment_match

        if category_match:
            category_correct[expected_category] += 1
        if urgency_match:
            urgency_correct[expected_urgency] += 1
        if sentiment_match:
            sentiment_correct[expected_sentiment] += 1

        bucket = confidence_bucket(confidence_value)
        bucket_totals[bucket] += 1
        if category_match:
            bucket_correct[bucket] += 1

        result = {
            "id": row["id"],
            "email_text": row["email_text"],
            "expected": {
                "category": expected_category,
                "urgency": expected_urgency,
                "sentiment": expected_sentiment,
            },
            "predicted": prediction,
            "matches": {
                "category": category_match,
                "urgency": urgency_match,
                "sentiment": sentiment_match,
                "exact": exact_match,
            },
            "error": error,
        }
        results.append(result)

        if not exact_match or error:
            failures.append(result)

        if delay:
            time.sleep(delay)

    elapsed = round(time.time() - started, 2)
    total = len(rows)
    exact_correct = sum(1 for item in results if item["matches"]["exact"])
    category_match_count = sum(1 for item in results if item["matches"]["category"])
    urgency_match_count = sum(1 for item in results if item["matches"]["urgency"])
    sentiment_match_count = sum(1 for item in results if item["matches"]["sentiment"])

    categories = sorted(category_totals)
    urgency_labels = sorted(urgency_totals)
    sentiment_labels = sorted(sentiment_totals)

    summary = {
        "evaluated_at": datetime.now(timezone.utc).isoformat(),
        "mode": mode,
        "total": total,
        "elapsed_seconds": elapsed,
        "accuracy": {
            "exact": {"correct": exact_correct, "total": total, "percent": pct(exact_correct, total)},
            "category": {"correct": category_match_count, "total": total, "percent": pct(category_match_count, total)},
            "urgency": {"correct": urgency_match_count, "total": total, "percent": pct(urgency_match_count, total)},
            "sentiment": {"correct": sentiment_match_count, "total": total, "percent": pct(sentiment_match_count, total)},
        },
        "accuracy_by_category": {
            category: {
                "correct": category_correct[category],
                "total": category_totals[category],
                "percent": pct(category_correct[category], category_totals[category]),
            }
            for category in categories
        },
        "accuracy_by_urgency": {
            label: {
                "correct": urgency_correct[label],
                "total": urgency_totals[label],
                "percent": pct(urgency_correct[label], urgency_totals[label]),
            }
            for label in urgency_labels
        },
        "accuracy_by_sentiment": {
            label: {
                "correct": sentiment_correct[label],
                "total": sentiment_totals[label],
                "percent": pct(sentiment_correct[label], sentiment_totals[label]),
            }
            for label in sentiment_labels
        },
        "confidence_calibration": {
            bucket: {
                "correct": bucket_correct[bucket],
                "total": bucket_totals[bucket],
                "percent": pct(bucket_correct[bucket], bucket_totals[bucket]),
            }
            for bucket in (
                "high_confidence_0.9_plus",
                "medium_confidence_0.7_to_0.9",
                "low_confidence_below_0.7",
            )
        },
        "failure_count": len(failures),
        "fallback_count": fallback_count,
    }

    return {"summary": summary, "results": results, "failures": failures[:10]}


def build_markdown(report):
    summary = report["summary"]
    failures = report["failures"]
    lines = [
        "# Evaluation Results",
        "",
        "## Overview",
        f"- Test cases: {summary['total']}",
        f"- Exact accuracy: {summary['accuracy']['exact']['correct']}/{summary['total']} ({summary['accuracy']['exact']['percent']}%)",
        f"- Category accuracy: {summary['accuracy']['category']['correct']}/{summary['total']} ({summary['accuracy']['category']['percent']}%)",
        f"- Urgency accuracy: {summary['accuracy']['urgency']['correct']}/{summary['total']} ({summary['accuracy']['urgency']['percent']}%)",
        f"- Sentiment accuracy: {summary['accuracy']['sentiment']['correct']}/{summary['total']} ({summary['accuracy']['sentiment']['percent']}%)",
        f"- Time to evaluate: {summary['elapsed_seconds']} seconds",
        f"- Mode: {summary['mode']}",
        f"- Fallback predictions: {summary['fallback_count']}/{summary['total']}",
        "",
        "## Accuracy by Category",
        "",
        "| Category | Correct | Total | Accuracy |",
        "|----------|---------|-------|----------|",
    ]

    for category, item in summary["accuracy_by_category"].items():
        lines.append(f"| {category} | {item['correct']} | {item['total']} | {item['percent']}% |")

    lines.extend([
        "",
        "## Confidence Calibration",
        "",
        "| Bucket | Correct | Total | Accuracy |",
        "|--------|---------|-------|----------|",
    ])

    for bucket, item in summary["confidence_calibration"].items():
        label = bucket.replace("_", " ")
        lines.append(f"| {label} | {item['correct']} | {item['total']} | {item['percent']}% |")

    lines.extend([
        "",
        "## Top Failure Modes",
        "",
    ])

    if not failures:
        lines.append("No failures were observed in this run.")
    else:
        grouped = defaultdict(list)
        for failure in failures:
            if failure["error"]:
                grouped["API or runtime error"].append(failure)
            elif not failure["matches"]["category"]:
                grouped["Category confusion"].append(failure)
            elif not failure["matches"]["urgency"]:
                grouped["Urgency calibration"].append(failure)
            elif not failure["matches"]["sentiment"]:
                grouped["Sentiment calibration"].append(failure)
            else:
                grouped["Other"].append(failure)

        for title, items in grouped.items():
            example = items[0]
            predicted = example["predicted"]
            lines.extend([
                f"### {title}",
                f"- Example: {example['email_text']}",
                f"- Expected: {example['expected']['category']} / {example['expected']['urgency']} / {example['expected']['sentiment']}",
                f"- Got: {predicted.get('category')} / {predicted.get('urgency')} / {predicted.get('sentiment')}",
                f"- Analysis: Review prompt rules and examples for this pattern. Count in sampled failures: {len(items)}.",
                "",
            ])

    lines.extend([
        "",
        "## Lessons Learned",
        "",
        "1. Category labels are easiest to validate because they map directly to routing teams.",
        "2. Urgency and sentiment need separate scoring because a correct category can still be routed with the wrong priority.",
        "3. Confidence calibration matters: low-confidence items should be escalated even when the predicted category looks plausible.",
    ])
    return "\n".join(lines).strip() + "\n"


def save_report(report, json_path, markdown_path):
    json_path.parent.mkdir(parents=True, exist_ok=True)
    markdown_path.parent.mkdir(parents=True, exist_ok=True)
    json_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    markdown_path.write_text(build_markdown(report), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description="Evaluate Mumzworld customer support triage.")
    parser.add_argument("--csv", type=Path, default=DEFAULT_CSV)
    parser.add_argument("--output", type=Path, default=DEFAULT_JSON)
    parser.add_argument("--markdown", type=Path, default=DEFAULT_MARKDOWN)
    parser.add_argument("--mode", choices=["direct", "http"], default="direct")
    parser.add_argument("--api-url", default="http://127.0.0.1:5000/classify")
    parser.add_argument("--timeout", type=int, default=45)
    parser.add_argument(
        "--retries",
        type=int,
        default=1,
        help="Retries per email. Keep default low to avoid burning Groq quota.",
    )
    parser.add_argument(
        "--delay",
        type=float,
        default=1.0,
        help="Delay between emails in seconds to reduce rate-limit risk.",
    )
    args = parser.parse_args()

    rows = load_rows(args.csv)
    report = evaluate(rows, args.mode, args.api_url, args.timeout, args.retries, args.delay)
    save_report(report, args.output, args.markdown)

    accuracy = report["summary"]["accuracy"]
    print("")
    print(f"Exact accuracy: {accuracy['exact']['correct']}/{report['summary']['total']} ({accuracy['exact']['percent']}%)")
    print(f"Category accuracy: {accuracy['category']['correct']}/{report['summary']['total']} ({accuracy['category']['percent']}%)")
    print(f"Wrote {args.output}")
    print(f"Wrote {args.markdown}")


if __name__ == "__main__":
    main()
