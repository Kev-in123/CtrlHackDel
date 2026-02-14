import json
import os
import time
import random
from google import genai
from google.genai import types
from dotenv import load_dotenv

load_dotenv()


def generate_questions_from_lecture(
    input_file: str,
    output_file: str,
    num_questions: int = 10,
    max_input_chars: int = 4000,
    model: str = "gemini-2.5-flash-lite",
    max_output_tokens: int = 512,
    max_attempts: int = 2,
):
    """Read lecture text from `input_file`, call Gemini to generate `num_questions`
    and write a JSON array of objects with keys: question, difficulty (1-10), topic.

    Includes input truncation, token limits, and exponential backoff for rate limits.
    """

    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("Error: GEMINI_API_KEY not set in environment. Aborting.")
        return

    client = genai.Client(api_key=api_key)

    try:
        with open(input_file, "r", encoding="utf-8", errors="replace") as f:
            lecture_content = f.read()
    except FileNotFoundError:
        print(f"Error: Could not find {input_file}")
        return

    # Truncate long lecture content to avoid excessive input tokens
    truncated = False
    if max_input_chars and len(lecture_content) > max_input_chars:
        lecture_content = lecture_content[:max_input_chars]
        truncated = True

    # Build strict prompt instructing JSON-only output
    prompt = f'''
        You are an assistant that extracts study questions from lecture text. 
        Generate EXACTLY 
         {num_questions}
          JSON objects in an array. 
        Each object MUST have keys: question (string), difficulty (integer 1-10), topic (string).
        DO NOT output any extra keys, commentary, or markdown — output must be valid JSON only.
        Lecture text:
         {lecture_content}
              '''
    
    if truncated:
        prompt += "\n\n[NOTE: Input was truncated to reduce token usage.]"

    response_schema = {
        "type": "ARRAY",
        "minItems": num_questions,
        "items": {
            "type": "OBJECT",
            "properties": {
                "question": {"type": "STRING"},
                "difficulty": {"type": "INTEGER"},
                "topic": {"type": "STRING"},
            },
            "required": ["question", "difficulty", "topic"],
        },
    }

    for attempt in range(max_attempts):
        try:
            print(f"Attempt {attempt + 1}: Generating {num_questions} questions (model={model})...")
            response = client.models.generate_content(
                model=model,
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    response_schema=response_schema,
                    temperature=0.2,
                    max_output_tokens=max_output_tokens,
                ),
            )

            # extract text safely
            text = None
            if hasattr(response, "text") and response.text:
                text = response.text
            else:
                # fallback to stringifying the object
                try:
                    text = json.dumps(response)
                except Exception:
                    text = str(response)

            # Try to parse JSON
            questions_list = json.loads(text)

            # Basic validation
            if not isinstance(questions_list, list):
                raise ValueError("API returned JSON that is not an array")

            # Save output
            with open(output_file, "w", encoding="utf-8") as f:
                json.dump(questions_list, f, indent=2, ensure_ascii=False)

            print(f"✔ Success! Saved {len(questions_list)} items to {output_file}")
            if len(questions_list) < num_questions:
                print("⚠ Warning: fewer questions returned than requested.")
            return

        except Exception as e:
            err_str = repr(e)
            if "429" in err_str or "quota" in err_str.lower() or "rate" in err_str.lower():
                base = 15
                wait_time = (2 ** attempt) * base + random.uniform(0, 3)
                print(f"⚠ Rate limit or quota hit. Retrying in {int(wait_time)}s... ({err_str})")
                time.sleep(wait_time)
                continue
            else:
                print(f"✘ unexpected error: {err_str}")
                break


if __name__ == "__main__":
    # default paths — adjust as needed
    input_path = r"C:\Hackathon\CtrlHackDel\src\misc\out.txt"
    output_path = r"C:\Hackathon\CtrlHackDel\src\questions.json"
    generate_questions_from_lecture(input_path, output_path)
