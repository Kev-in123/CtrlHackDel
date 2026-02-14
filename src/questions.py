import json
import os
from pathlib import Path
import google.generativeai as genai
from dotenv import load_dotenv  # <-- Step 1: Import this

# Load .env file automatically from the current directory
load_dotenv() 

def generate_questions_from_lecture(input_file: str, output_file: str, num_questions: int = 5):
    # Configure Gemini API
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        # Step 2: Clearer error message for the Hackathon
        raise ValueError("GEMINI_API_KEY not found. Check if your .env file exists in the same folder.")
    
    genai.configure(api_key=api_key)
    # Using 'gemini-2.0-flash' is faster and more cost-effective for 2026
    model = genai.GenerativeModel("gemini-2.0-flash")
    
    with open(input_file, 'r', encoding='utf-8', errors='replace') as f:
        lecture_content = f.read()
    
    # Pre-defined target difficulties on a 1-10 scale
    target_difficulties = [2, 4, 6, 8, 10][:num_questions]
    while len(target_difficulties) < num_questions:
        target_difficulties.append(5) # Fill with medium if needed

    questions = []
    
    print(f"Generating {num_questions} questions...")
    for i, diff_level in enumerate(target_difficulties, 1):
        prompt = f"""
        Based on this lecture material:
        {lecture_content}

        Generate a question with a difficulty of {diff_level}/10. 
        Return ONLY a JSON object with these keys:
        {{
            "question": "...",
            "answer": "...",
            "difficulty": {diff_level}
        }}
        """
        
        try:
            # We use generation_config to force JSON response format
            response = model.generate_content(
                prompt, 
                generation_config={"response_mime_type": "application/json"}
            )
            question_data = json.loads(response.text)
            questions.append(question_data)
            print(f"  [✔] Question {i} created (Diff: {diff_level})")
        except Exception as e:
            print(f"  [✘] Error on question {i}: {e}")
            continue
    
    # Save results
    output_data = {
        "source_file": input_file,
        "total_questions": len(questions),
        "questions": questions
    }
    
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(output_data, f, indent=2, ensure_ascii=False)
    
    print(f"\nDone! Saved to {output_file}")

if __name__ == "__main__":
    # Ensure these files exist in your folder!
    input_file = r"C:\Hackathon\CtrlHackDel\src\misc\out.txt" 
    output_file = "generated_questions.json"
    generate_questions_from_lecture(input_file, output_file, num_questions=5)