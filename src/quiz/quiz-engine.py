from quiz.difficulty import DifficultyManager
from quiz.question.question import Question


class QuizEngine:

    def __init__(self):
        self.questions = []
        self.current_question = None

    def add_question(self, question: Question):
        if not isinstance(question, Question):
            raise TypeError("QuizEngine only accepts Question objects")
        self.questions.append(question)

    def add_questions(self, questions):
        for q in questions:
            self.add_question(q)

    def total_questions(self):
        return len(self.questions)

    def nextQuestion(self, current_difficulty: float) -> Question:
        if not self.questions:
            raise ValueError("No questions in engine")

        self.current_question = DifficultyManager.nextQuestion(
            self.questions,
            current_difficulty
        )

        return self.current_question

    def isCorrect(self, answer_index: int) -> bool:
        if self.current_question is None:
            raise ValueError("No active question")
        return self.current_question.is_correct(answer_index)

    def processAnswer(self, answer_index: int, current_difficulty: float) -> float:
        """
        Checks if the answer is correct and updates difficulty accordingly.
        Returns the new user difficulty.
        """
        if self.current_question is None:
            raise ValueError("No active question")

        correct = self.isCorrect(answer_index)

        if correct:
            new_difficulty = DifficultyManager.addDifficulty(self.current_question, current_difficulty)
        else:
            new_difficulty = DifficultyManager.minusDifficulty(self.current_question, current_difficulty)

        return new_difficulty
