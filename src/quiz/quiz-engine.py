class QuizEngine:
    def __init__(self):
        self.questions = []

    def add_question(self, question: Question):
        if not isinstance(question, Question):
            raise TypeError("QuizEngine only accepts Question objects")
        self.questions.append(question)

    def add_questions(self, questions):
        for q in questions:
            self.add_question(q)

    def total_questions(self):
        return len(self.questions)
