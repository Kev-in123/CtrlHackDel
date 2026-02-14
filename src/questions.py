

import json
import os
import sys
import re
from typing import List, Dict

# Simple .env loader: reads key=value lines and sets them in os.environ
def _load_dotenv(path: str = ".env"):
    try:
        with open(path, "r", encoding="utf-8") as f:
            for raw in f:
                line = raw.strip()
                if not line or line.startswith("#"):
                    continue
                if "=" not in line:
                    continue
                key, val = line.split("=", 1)
                key = key.strip()
                val = val.strip()
                if (val.startswith('"') and val.endswith('"')) or (val.startswith("'") and val.endswith("'")):
                    val = val[1:-1]
                if key and key not in os.environ:
                    os.environ[key] = val
    except FileNotFoundError:
        return

OUT_TXT = os.path.join(os.path.dirname(__file__), "misc", "out.txt")
OUT_JSON = os.path.join(os.path.dirname(__file__), "questions.json")

def split_text_to_chunks(text: str, max_words: int = 80) -> List[str]:
    words = text.split()
    chunks = []
    for i in range(0, len(words), max_words):
        chunk = " ".join(words[i:i+max_words])
        chunks.append(chunk)
    return chunks

import google.generativeai as genai

def call_gemini_generate_questions(text: str, api_key: str) -> List[Dict]:
    """
    Calls Gemini API to generate questions and classify their difficulty.
    Returns a list of dicts: {"question": ..., "difficulty": ...}
    """
    try:
        genai.configure(api_key=api_key)
        # Using a modern model with a specific response schema
        model = genai.GenerativeModel(
            model_name="gemini-2.0-flash", # Use the modern 2026 standard
            generation_config={"response_mime_type": "application/json"}
        )
        prompt = (
            "Generate 3 questions from the following lecture material. "
            "Return a JSON array of objects. Each object must have "
            "'question' (string) and 'difficulty' (string: low, medium, or high). "
            f"Lecture material:\n{text}"
        )
        response = model.generate_content(prompt)
        if response.text:
            # Because we set response_mime_type, response.text IS a clean JSON string
            questions = json.loads(response.text)
            return questions if isinstance(questions, list) else []
        return []
    except Exception as e:
        print(f"Gemini API error: {e}")
        return []

def main():

    # Load .env file if present
    _load_dotenv()

    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("GEMINI_API_KEY environment variable not set.")
        sys.exit(1)



    # Read the out.txt file with encoding fallback
    try:
        with open(OUT_TXT, "rb") as f:
            raw = f.read()
        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError:
            try:
                text = raw.decode("cp1252")
            except Exception:
                text = raw.decode("utf-8", errors="replace")
    except FileNotFoundError:
        print(f"Cannot find {OUT_TXT}")
        sys.exit(1)

    # Split text into chunks if very long
    chunks = split_text_to_chunks(text, max_words=80)
    all_questions = []
    for chunk in chunks:
        questions = call_gemini_generate_questions(chunk, api_key)
        for q in questions:
            # Ensure fields
            question = q.get("question") or q.get("Question")
            difficulty = q.get("difficulty") or q.get("Difficulty")
            if question and difficulty:
                all_questions.append({"question": question.strip(), "difficulty": difficulty.strip().lower()})

    # Write to JSON file
    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(all_questions, f, ensure_ascii=False, indent=2)

    print(f"Generated {len(all_questions)} questions and saved to {OUT_JSON}.")

if __name__ == "__main__":
    main()
