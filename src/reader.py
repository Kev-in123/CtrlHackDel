from youtube_transcript_api import YouTubeTranscriptApi
import re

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
        out_json = self.data.to_raw_data()

        for index, data in enumerate(out_json):
            out_json[index]["type"] = None
            start_split = f"{out_json[index]['start']}".split('.')
            stamp_start = int(start_split[0])*60+ int(start_split[1])

            duration_split = f"{out_json[index]['duration']}".split('.')
            stamp_duration = int(duration_split[0])*60+ int(duration_split[1])
            
            out_json[index]["start"] = stamp_start
            out_json[index]["duration"] = stamp_duration

            

        with open("src/out.json", "w") as f:
            output = str(out_json)
            json_quote1 = output.replace(" '", ' "')
            json_quote2 = json_quote1.replace("', ", '", ')
            json_quote3 = json_quote2.replace("\"type':", '"type":')
            json_quote4 = json_quote3.replace("\"text'", '"text"')
            json_quote5 = json_quote4.replace("\"duration': ", '"duration": ')
            json_quote6 = json_quote5.replace("\"start'", '"start"')
            json_quote7 = json_quote6.replace("'text'", '"text"')
            json_space1 = json_quote7.replace(r"\xa0", " ")
            json_space2 = json_space1.replace(r"\n", " ")
            none_null = json_space2.replace('"type": None', '"type": null')
            f.write(none_null)


if __name__ == "__main__":
    video_url = "https://youtu.be/3MqYE2UuN24?si=EQ2dPId7E5bBimEH"
    reader = Reader(video_url)
    reader.clean_write()