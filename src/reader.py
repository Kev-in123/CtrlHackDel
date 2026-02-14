from youtube_transcript_api import YouTubeTranscriptApi


video_id = ""
ytt_api = YouTubeTranscriptApi()
m = ytt_api.fetch(video_id)
out_json = m.to_raw_data()

for index, data in enumerate(out_json):
    out_json[index]["type"] = None

if __name__ == "__main__":
    with open("out.json", "w") as f:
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
        #slash = none_null.replace("\\", "\\\\")
        
        f.write(none_null)
