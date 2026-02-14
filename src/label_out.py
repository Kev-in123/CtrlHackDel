import json
import os
import sys
import re
from typing import List, Dict

OUT_JSON = os.path.join(os.path.dirname(__file__), "out.json")


def simple_summary(text: str, max_words: int = 20) -> str:
    words = text.split()
    if len(words) <= max_words:
        return text
    return " ".join(words[:max_words]).rstrip(".,;:") + "..."


def classify_item(item: Dict, summarize_with_genai=False) -> Dict:
    text = item.get("text", "")
    duration = float(item.get("duration", 0))
    words = len(text.split())
    # helper: heuristic mapping to allowed labels
    def heuristic_label(t: str) -> str:
        lt = t.strip().lower()
        if "for example" in lt or "e.g." in lt or "example" in lt:
            return "Example"
        if lt.startswith("in summary") or lt.startswith("summary") or "recap" in lt or "restate" in lt or "reiterat" in lt:
            return "Recap"
        if any(kw in lt for kw in ("you should", "should", "recommend", "to stay", "therefore", "so that", "thus", "therefore", "to remain")):
            return "Solution"
        return "Theory"

    # If segment is very short and imperative/recommendatory, prefer Solution
    if words <= 8 and duration <= 300:
        item["type"] = "Solution" if any(w in text.lower() for w in ("should", "try to", "recommend", "minimiz")) else "Theory"
        return item

    # If long, try to shorten text first (preserve existing summarize behavior)
    if duration > 800 or words > 30:
        # shorten using local summary or Gemini if requested
        if summarize_with_genai:
            try:
                from google import genai

                api_key = os.getenv("GEMINI_API_KEY")
                if api_key:
                    client = genai.Client(api_key=api_key)
                    # Ask Gemini to return an exact two-line response for reliable parsing
                    prompt = (
                        "Classify the following segment into exactly one of these labels: Theory, Example, Solution, Recap. "
                        "Also provide a one-sentence concise summary suitable for a learner.\n\n"
                        "Respond in the exact format (no extra text):\nLABEL: <one of Theory|Example|Solution|Recap>\nSUMMARY: <one concise sentence>\n\nSegment:\n" + text
                    )
                    resp = client.responses.create("generate", input=prompt)
                    summary = None
                    label = None
                    # extract plain text output if available
                    resp_text = None
                    if hasattr(resp, "output") and resp.output:
                        parts = []
                        for out in resp.output:
                            content = getattr(out, "content", None)
                            if content and isinstance(content, list):
                                for c in content:
                                    maybe = getattr(c, "text", None) or getattr(c, "content", None)
                                    if maybe:
                                        parts.append(str(maybe))
                        if parts:
                            resp_text = "\n".join(parts)
                    if not resp_text and hasattr(resp, "candidates") and resp.candidates:
                        resp_text = str(getattr(resp.candidates[0], "content", resp.candidates[0]))

                    if resp_text:
                        m_label = re.search(r"LABEL:\s*(Theory|Example|Solution|Recap)", resp_text, re.IGNORECASE)
                        m_summary = re.search(r"SUMMARY:\s*(.+)", resp_text, re.IGNORECASE | re.DOTALL)
                        if m_label:
                            label = m_label.group(1).capitalize()
                        if m_summary:
                            summary = m_summary.group(1).strip()

                    if summary:
                        item["text"] = summary
                    else:
                        item["text"] = simple_summary(text)
                    if label and label in ("Theory", "Example", "Solution", "Recap"):
                        item["type"] = label
                        return item
                else:
                    item["text"] = simple_summary(text)
            except Exception:
                item["text"] = simple_summary(text)
        else:
            item["text"] = simple_summary(text)

        # classify after shortening
        item["type"] = heuristic_label(item["text"])
        return item

    # Use Gemini to classify into one of the four labels if requested and available
    if summarize_with_genai:
        try:
            from google import genai

            api_key = os.getenv("GEMINI_API_KEY")
            if api_key:
                client = genai.Client(api_key=api_key)
                prompt = (
                    "Classify the following segment into exactly one of these labels: Theory, Example, Solution, Recap. "
                    "Respond with only the single label (no explanation).\n\nSegment:\n" + text
                )
                resp = client.responses.create("generate", input=prompt)
                label = None
                if hasattr(resp, "output") and resp.output:
                    for out in resp.output:
                        content = getattr(out, "content", None)
                        if content and isinstance(content, list) and len(content) > 0:
                            maybe = getattr(content[0], "text", None) or getattr(content[0], "content", None)
                            if maybe:
                                label = maybe.strip()
                                break
                if not label and hasattr(resp, "candidates") and resp.candidates:
                    label = getattr(resp.candidates[0], "content", None) or resp.candidates[0]
                if label:
                    lab = str(label).strip().split()[0].capitalize()
                    if lab in ("Theory", "Example", "Solution", "Recap"):
                        item["type"] = lab
                        return item
        except Exception:
            # fall through to heuristic
            pass

    # Fallback heuristic classification
    item["type"] = heuristic_label(text)
    return item


def main():
    summarize_with_genai = bool(os.getenv("GEMINI_API_KEY"))

    try:
        # Be resilient to files saved with different encodings
        with open(OUT_JSON, "rb") as f:
            raw = f.read()
        try:
            text_json = raw.decode("utf-8")
        except UnicodeDecodeError:
            try:
                text_json = raw.decode("cp1252")
            except Exception:
                text_json = raw.decode("utf-8", errors="replace")
        data = json.loads(text_json)
    except FileNotFoundError:
        print(f"Cannot find {OUT_JSON}")
        sys.exit(1)

    updated: List[Dict] = []
    for item in data:
        updated.append(classify_item(item, summarize_with_genai=summarize_with_genai))

    # Write back updated file (overwrite)
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(updated, f, ensure_ascii=False, indent=2)

    print(f"Updated {OUT_JSON} with types and (optionally) shortened text.")


if __name__ == "__main__":
    main()
