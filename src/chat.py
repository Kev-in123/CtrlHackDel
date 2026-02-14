import os
import argparse
from google import genai


# Simple .env loader: reads key=value lines and sets them in os.environ
# only if they are not already present. This makes local development easier
# without requiring external dependencies like python-dotenv.
def _load_dotenv(path: str = ".env"):
    """Load environment variables from a .env file (if present)."""
    try:
        with open(path, "r", encoding="utf-8") as f:
            for raw in f:
                line = raw.strip()
                # skip empty lines and comments
                if not line or line.startswith("#"):
                    continue
                # expect KEY=VALUE format
                if "=" not in line:
                    continue
                key, val = line.split("=", 1)
                key = key.strip()
                val = val.strip()
                # remove optional surrounding quotes
                if (val.startswith('"') and val.endswith('"')) or (val.startswith("'") and val.endswith("'")):
                    val = val[1:-1]
                # only set if not already in environment
                if key and key not in os.environ:
                    os.environ[key] = val
    except FileNotFoundError:
        # it's fine if there's no .env; we silently continue
        return


def main():
    # Load local .env (if present) before reading environment variables
    _load_dotenv()

    # CLI: allow passing an API key, model, and prompt
    parser = argparse.ArgumentParser(description="Generate content with Google GenAI (Gemini API)")
    parser.add_argument("--api-key", help="Google AI API key (can also be set via GEMINI_API_KEY env var)")
    parser.add_argument("--model", default="gemini-3-flash-preview", help="Model to use")
    parser.add_argument("--prompt", default="Write a detailed 500 word paragraph about how WW2", help="Prompt / contents to generate")
    args = parser.parse_args()

    # Prefer the explicit CLI arg, fall back to GEMINI_API_KEY from env/.env
    api_key = args.api_key or os.getenv("GEMINI_API_KEY")

    # If we still don't have a key, print a helpful message and exit
    if not api_key:
        print("Missing key inputs argument! To use the Google AI API, provide (`--api-key` or set GEMINI_API_KEY in your environment or .env).")
        raise SystemExit(1)

    # Create the genai client using the provided API key
    client = genai.Client(api_key=api_key)

    # Call the model to generate content and print the result
    response = client.models.generate_content(model=args.model, contents=args.prompt)
    print(response.text)


if __name__ == "__main__":
    main()
