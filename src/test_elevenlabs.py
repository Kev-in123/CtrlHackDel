import os


from elevenlabs.client import ElevenLabs
from elevenlabs import play
from dotenv import load_dotenv


# Load .env file if present
load_dotenv()

api_key = os.getenv("ELEVENLABS_API_KEY")
if not api_key:
    raise RuntimeError("ELEVENLABS_API_KEY not set. Please add it to your .env file or environment.")

# Initialize the client using environment variable for security
client = ElevenLabs(api_key=api_key)

# Generate the audio (returns a generator of bytes)
audio_generator = client._text_to_speech.convert(
    voice_id="dOdGri2hgsKdUEaU09Ct",  # "Sally"
    text="Hello! The error is now fixed.",
    model_id="eleven_multilingual_v2",
    output_format="mp3_44100_128"
)

# Convert generator to bytes for playing/saving
audio_bytes = b"".join(list(audio_generator))

# Play the audio
play.play(audio_bytes)

# Save the audio
with open("output.mp3", "wb") as f:
    f.write(audio_bytes)