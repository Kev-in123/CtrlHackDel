from youtube_transcript_api import YouTubeTranscriptApi
import re

class Reader():
    def __init__(self, video_url: str):
        self.video_id = self.extract_video_id(video_url)
        self.ytt_api = YouTubeTranscriptApi()
        self.data = self.ytt_api.fetch(self.video_id)

    def extract_video_id(self, url: str):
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
        out_json = self.data.to_raw_data()
        output = ""

        for i, d in enumerate(out_json):
            output += d['text'] + "\n"
            

        with open("src/misc/out.txt", "w") as f:
            f.write(str(output))

r = Reader("https://youtu.be/3MqYE2UuN24?si=EQ2dPId7E5bBimEH")
r.clean_write()
