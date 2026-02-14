import json
import os
import sys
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

    # Basic classification rules
    if text.strip().endswith("?"):
        item["type"] = "question"
    elif words <= 8 and duration <= 300:
        item["type"] = "short_statement"
    else:
        # Candidate for summarization/cutting if long
        if duration > 800 or words > 30:
            item["type"] = "cut"
            # try to summarize using genai if available and requested
            if summarize_with_genai:
                try:
                    from google import genai

                    api_key = os.getenv("GEMINI_API_KEY")
                    if api_key:
                        client = genai.Client(api_key=api_key)
                        prompt = (
                            "Summarize the following sentence into one concise sentence, preserving meaning:\n\n"
                            + text
                        )
                        resp = client.responses.create("generate", input=prompt)
                        # fall back to first text field if available
                        summary = None
                        if hasattr(resp, "output") and resp.output:
                            # attempt common fields
                            for item_out in resp.output:
                                if getattr(item_out, "content", None):
                                    summary = item_out.content[0].text
                                    break
                        if not summary and hasattr(resp, "candidates") and resp.candidates:
                            summary = resp.candidates[0].content
                        if summary:
                            item["text"] = summary.strip()
                        else:
                            item["text"] = simple_summary(text)
                    else:
                        item["text"] = simple_summary(text)
                except Exception:
                    item["text"] = simple_summary(text)
            else:
                item["text"] = simple_summary(text)
        else:
            item["type"] = "statement"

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
