class Question:
    def __init__(self, id, topic, difficulty, text, options, correct_index):
        self.id = id
        self.topic = topic
        self.difficulty = difficulty
        self.text = text
        self.options = options
        self.correct_index = correct_index

    def is_correct(self, answer_index):
        return answer_index == self.correct_index

        @staticmethod
    def from_dict(data):
        return Question(
            id=data["id"],
            topic=data["topic"],
            difficulty=data["difficulty"],
            text=data["text"],
            options=[opt["option"] for opt in data["options"]],
            correct_index=next(i for i, opt in enumerate(data["options"]) if opt["correct"])
        )