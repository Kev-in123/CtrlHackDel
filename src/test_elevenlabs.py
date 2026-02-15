import os
import json
from elevenlabs.client import ElevenLabs
from elevenlabs import play
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("ELEVENLABS_API_KEY")
if not api_key:
    raise RuntimeError("ELEVENLABS_API_KEY not set in .env file.")

client = ElevenLabs(api_key=api_key)
QUESTIONS_PATH = os.path.join(os.path.dirname(__file__), "questions.json")

def load_questions():
    try:
        with open(QUESTIONS_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        print(f"Could not load questions: {e}")
        return []

def synthesize_and_play(text, mute=False):
    print(f"Synthesizing: {text[:50]}...")
    
    # Use the official public method: text_to_speech.convert
    audio_generator = client.text_to_speech.convert(
        voice_id="RJj78hfDj16WYH6eSNra",  # Sally
        text=text,
        model_id="eleven_multilingual_v2",
        output_format="mp3_44100_128"
    )
    
    # Collect the generator into a single bytes object
    audio_bytes = b"".join(list(audio_generator))
    
    if not mute:
        try:
                play.play(audio_bytes) # Call to the play method of the play module
        except ValueError as e:
            print(f"\nPlayback Error: {e}")
            print("Tip: Ensure FFmpeg is installed to hear audio directly.")

    with open("output.mp3", "wb") as f:
        f.write(audio_bytes)
    print("Saved to output.mp3")


def synthesize_text_bytes(text):
    """Return synthesized audio bytes for `text` using ElevenLabs client."""
    audio_generator = client.text_to_speech.convert(
        voice_id="RJj78hfDj16WYH6eSNra",  # Sally
        text=text,
        model_id="eleven_multilingual_v2",
        output_format="mp3_44100_128"
    )
    audio_bytes = b"".join(list(audio_generator))
    return audio_bytes

def main():
    questions = load_questions()
    if not questions:
        print("No questions found.")
        return
    
    print("\n--- Question Bank ---")
    for idx, q in enumerate(questions):
        print(f"{idx+1}. [{q['difficulty'].upper()}] {q['question']}")

    try:
        choice = int(input(f"\nSelect a question (1-{len(questions)}): "))
        mute_input = input("Mute audio (just save to file)? (y/N): ").strip().lower()
        mute = (mute_input == "y")
        
        if 1 <= choice <= len(questions):
            synthesize_and_play(questions[choice-1]["question"], mute=mute)
        else:
            print("Invalid selection.")
    except ValueError:
        print("Please enter a valid number.")

if __name__ == "__main__":
    import sys

    # If arguments are provided, treat them as the text to synthesize.
    if len(sys.argv) > 1:
        text = ' '.join(sys.argv[1:]).strip()
        if text:
            try:
                synthesize_and_play(text, mute=False)
            except Exception as e:
                print(f"Error synthesizing text: {e}")
        else:
            print("No text provided on command line.")
    else:
        main()