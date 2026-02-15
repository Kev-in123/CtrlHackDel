from question import Question

class UserProfile():

    def __init__(self, user_id: str, current_difficulty: float, question_numbers: int):

        if current_difficulty > 5:
            print("difficulty too large, defaulting to 5")
            current_difficulty = 5
        elif current_difficulty < 1:
            print("invalid difficulty, defaulting to 1")
            current_difficulty = 1    

        if question_numbers > 50:
            print("too many questions, defaulting to 50")
            question_numbers = 50
        elif current_difficulty < 10:
            print("to few questions, defaulting to 10")
            question_numbers = 10

        self.correct = 0
        self.streak = 0
        self.score = 0
        self.user_id = user_id
        self.difficulty = current_difficulty
        self.question_numbers = question_numbers
   
    def add_correct(self):
        self.correct += 1
        self.streak += 1
        self.calc_score()
        if self.streak % 5 == 0:
            self.difficulty += 1
        

    def calc_score(self):
        self.score = (self.difficulty * 10 * self.streak) + 89 + self.correct

    def add_incorrect(self):
        self.streak = 0

    def set_correct(self, val):
        if val > self.question_numbers:
            print("Cannot have more correct answers than number of questions, defaulting to number of questions")
            val = self.question_numbers
        self.correct = val

    def get_correct(self):
        return self.correct

    def set_streak(self, val):    
        if val > self.question_numbers:
            print("Cannot have a higher streak than number of questions, defaulting to number of questions")
            val = self.question_numbers
        self.streak = val

    def get_streak(self):
        return self.streak
    
    def set_score(self, val):
        if val > 5139:
            print("Cannot have a higher streak than 5139")
            val = 5139
        self.streak = val
    
    def get_score(self):
        return self.score
    
    def set_user_id(self, val):
        self.user_id = val
    
    def get_user_id(self):
        return self.user_id
    
    def set_difficulty(self, val):
        if current_difficulty > 5:
            print("difficulty too large, defaulting to 5")
            current_difficulty = 5
        elif current_difficulty < 1:
            print("invalid difficulty, defaulting to 1")
            current_difficulty = 1    

    def get_difficulty(self):
        return self.difficulty
    
    def set_question_numbers(self, val):
        if question_numbers > 50:
            print("too many questions, defaulting to 50")
            question_numbers = 50
        elif current_difficulty < 10:
            print("to few questions, defaulting to 10")
            question_numbers = 10
    
    def get_question_numbers(self):
        return self.question_numbers
