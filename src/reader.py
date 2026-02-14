from youtube_transcript_api import YouTubeTranscriptApi
import re
import os


class Reader:
    def __init__(self, video_url: str):
        self.video_id = self.extract_video_id(video_url)

    def extract_video_id(self, url: str):
        """Extract video ID from YouTube URL"""
        patterns = [
            r'(?:youtube\.com/watch\?v=|youtu\.be/)([^&\n?#]+)',
            r'youtube\.com/embed/([^&\n?#]+)',
        ]

        for pattern in patterns:
            match = re.search(pattern, url)
            if match:
                return match.group(1)
        return None

    def clean_write(self, out_path: str = None):
        """Fetch transcript and write plain text to `out_path`.

        Defaults to writing to src/misc/out.txt next to the project `src`.
        """
        if not self.video_id:
            raise ValueError("Could not extract video id from URL")

        transcript = YouTubeTranscriptApi.get_transcript(self.video_id)

        output = "\n".join(item.get("text", "") for item in transcript)

        # default output path is src/misc/out.txt relative to this file
        base_dir = os.path.dirname(os.path.abspath(__file__))
        if not out_path:
            out_dir = os.path.join(base_dir, "misc")
            os.makedirs(out_dir, exist_ok=True)
            out_path = os.path.join(out_dir, "out.txt")

        with open(out_path, "w", encoding="utf-8") as f:
            f.write(output)


if __name__ == "__main__":
    # simple demo (won't run during import)
    r = Reader("https://youtu.be/3MqYE2UuN24?si=EQ2dPId7E5bBimEH")
    r.clean_write()
