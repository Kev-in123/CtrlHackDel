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
    