import random
from quiz.question.question import Question  # adjust import path if needed

class DifficultyManager:
    MIN_DIFFICULTY = 1.0
    MAX_DIFFICULTY = 5.0
    STEP = 0.3   # how much each question moves difficulty

    @staticmethod
    def addDifficulty(question: Question, current_difficulty: float) -> float:
        """Increase difficulty based on question's difficulty level"""
        adjustment = DifficultyManager.STEP * question.difficulty
        new_difficulty = current_difficulty + adjustment
        return min(new_difficulty, DifficultyManager.MAX_DIFFICULTY)

    @staticmethod
    def minusDifficulty(question: Question, current_difficulty: float) -> float:
        """Decrease difficulty based on question's difficulty level"""
        adjustment = DifficultyManager.STEP * question.difficulty
        new_difficulty = current_difficulty - adjustment
        return max(new_difficulty, DifficultyManager.MIN_DIFFICULTY)

    @staticmethod
    def nextQuestion(question_list: list, current_difficulty: float) -> Question:
        """Return a question closest to the current difficulty.
        If none match, gradually increase tolerance until one is found."""
        if not question_list:
            raise ValueError("Question list cannot be empty")

        tolerance = 0.2      # initial strict tolerance
        max_tolerance = 5.0  # maximum allowed tolerance
        growth = 0.2         # amount to widen tolerance each iteration

        while tolerance <= max_tolerance:
            candidates = [
                q for q in question_list
                if abs(q.difficulty - current_difficulty) <= tolerance
            ]
            if candidates:
                return random.choice(candidates)
            tolerance += growth

        # fallback if absolutely no match found
        return random.choice(question_list)
