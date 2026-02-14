from youtube_transcript_api import YouTubeTranscriptApi
import re
import json
import os


OUT_JSON = os.path.join(os.path.dirname(__file__), "out.json")


class Reader():
    def __init__(self, video_url):
        self.video_id = self.extract_video_id(video_url)
        self.ytt_api = YouTubeTranscriptApi()
        self.data = self.ytt_api.fetch(self.video_id)

    def extract_video_id(self, url):
        """Extract video ID from YouTube URL"""
        patterns = [
            r'(?:youtube\.com\/watch\?v=|youtu\.be\/)([^&\n?#]+)',
            r'youtube\.com\/embed\/([^&\n?#]+)',
        ]

        for pattern in patterns:
            match = re.search(pattern, url)
            if match:
                return match.group(1)
        return None

    def clean_write(self):
        """Combine transcript segments into 3-5 sentence chunks and write JSON."""
        segments = self.data.to_raw_data()

        # Merge consecutive segments into chunks of ~3-5 sentences (preferred 4)
        preferred = 4

        combined = []
        acc_texts = []
        acc_start = None
        acc_duration = 0
        acc_sentences = 0
        acc_type = None

        for seg in segments:
            text = seg.get("text", "").replace("\xa0", " ").replace("\n", " ").strip()
            # basic sentence count: count sentence-ending punctuation; treat fragments as 1
            s_count = len(re.findall(r"[.!?]", text))
            if s_count == 0:
                s_count = 1

            if acc_start is None:
                acc_start = int(float(seg.get("start", 0)))
                acc_type = seg.get("type", "statement")

            acc_texts.append(text)
            acc_duration += int(float(seg.get("duration", 0)))
            acc_sentences += s_count

            # finalize chunk when preferred threshold reached
            if acc_sentences >= preferred:
                combined_text = " ".join(acc_texts).strip()
                combined.append({
                    "text": combined_text,
                    "start": acc_start,
                    "duration": acc_duration,
                    "type": acc_type,
                })
                acc_texts = []
                acc_start = None
                acc_duration = 0
                acc_sentences = 0
                acc_type = None

        # flush remainder
        if acc_texts:
            combined_text = " ".join(acc_texts).strip()
            combined.append({
                "text": combined_text,
                "start": acc_start or 0,
                "duration": acc_duration,
                "type": acc_type or "statement",
            })

        # write properly formatted JSON
        with open(OUT_JSON, "w", encoding="utf-8") as f:
            json.dump(combined, f, ensure_ascii=False, indent=2)



