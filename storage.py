import json
import shutil
from utils import question_signature
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

DATA_DIR = BASE_DIR / "data"

QUIZ_DIR = DATA_DIR / "quizzes"
SCORE_DIR = DATA_DIR / "scores"
BACKUPS_DIR = DATA_DIR / "backups"
BUILTIN_QUESTIONS_DIR = QUIZ_DIR / "builtin"

QUIZ_DIR.mkdir(parents=True, exist_ok=True)
SCORE_DIR.mkdir(parents=True, exist_ok=True)
BACKUPS_DIR.mkdir(parents=True, exist_ok=True)
BUILTIN_QUESTIONS_DIR.mkdir(parents=True, exist_ok=True)

QUESTIONS_FILE = QUIZ_DIR / "quizzes.json"
SCORES_FILE = SCORE_DIR / "scores.json"
BACKUP_QUESTIONS_FILE = BACKUPS_DIR / "quizzes_backup.json"
BACKUP_SCORES_FILE = BACKUPS_DIR / "scores_backup.json"

if not QUESTIONS_FILE.exists():
    QUESTIONS_FILE.write_text(
        json.dumps({"next_id": 1, "questions": []}, indent=4),
        encoding="utf-8"
        )
    
if not SCORES_FILE.exists():
    SCORES_FILE.write_text("[]", encoding="utf-8")

def load_questions():
    try:
        with QUESTIONS_FILE.open("r", encoding="utf-8") as file:
            return json.load(file)
    except FileNotFoundError:
        print("No questions found. Please add questions to start the quiz.")
        return {"next_id": 1, "questions": []}
    except json.JSONDecodeError:
        print("Error loading questions. Please check the questions file.")
        return {"next_id": 1, "questions": []}

def save_questions(questions):
    try:
        with QUESTIONS_FILE.open("w", encoding="utf-8") as file:
            json.dump(questions, file, indent=4)
    except Exception as e:
        print(f"Error saving questions: {e}")

def load_scores():
    try:
        with SCORES_FILE.open("r", encoding="utf-8") as file:
            return json.load(file)
    except (FileNotFoundError, json.JSONDecodeError):
        return []

def save_score(score_obj):
    scores = load_scores()
    scores.append(score_obj)
    try:
        with SCORES_FILE.open("w", encoding="utf-8") as file:
            json.dump(scores, file, indent=4)
    except Exception as e:
        print(f"Error saving score: {e}")

def clear_scores():
    try:
        with SCORES_FILE.open("w", encoding="utf-8") as file:
            json.dump([], file, indent=4)
    except Exception as e:
        print(f"Error saving score: {e}")

def backup_questions():
    return copy_file(QUESTIONS_FILE, BACKUP_QUESTIONS_FILE, "Questions backed up")

def backup_scores():
    return copy_file(SCORES_FILE, BACKUP_SCORES_FILE, "Scores backed up")

def restore_questions():
    return copy_file(BACKUP_QUESTIONS_FILE, QUESTIONS_FILE, "Questions restored from backup")

def restore_scores():
    return copy_file(BACKUP_SCORES_FILE, SCORES_FILE, "Scores restored from backup")
    
def copy_file(src, dest, message):
    try:
        shutil.copy(src, dest)
        return True, f"\n{message} successfully!"
    except Exception as e:
        return False, f"\nError occurred: {e}"

    
def get_builtin_filenames():
    return [path.name for path in BUILTIN_QUESTIONS_DIR.glob("*.json")]

def get_builtin_questions():
    questions = []
    for path in BUILTIN_QUESTIONS_DIR.glob("*.json"):
        try:
            with path.open("r", encoding="utf-8") as file:
                data = json.load(file)
                if "questions" in data:
                    questions.extend(data["questions"])
        except Exception as e:
            print(f"Error loading {path.name}: {e}")
    return questions
    
def import_builtin_questions(file_import):
    file_path = BUILTIN_QUESTIONS_DIR / file_import
    if not file_path.exists():
        return False, f"\nFile {file_import} not found in built-in questions."

    try:
        with file_path.open("r", encoding="utf-8") as file:
            import_questions = json.load(file)

        if not import_questions:
            return False, f"\nFile {file_import} does not contain questions."
        
        existing_data = load_questions()
        existing_questions = existing_data.get("questions", [])
        next_id = existing_data.get("next_id", 1)
        existing_signatures = {question_signature(q) for q in existing_questions}

        imported_count = 0
        skipped_count = 0
        
        for q in import_questions:
            sig = question_signature(q)
            if sig in existing_signatures:
                skipped_count += 1
                continue

            q["id"] = next_id
            existing_questions.append(q)
            existing_signatures.add(sig)

            imported_count += 1
            next_id += 1

        save_questions({"next_id": next_id, "questions": existing_questions})

        if imported_count == 0:
            return True, f"\nNo new questions were imported. All {skipped_count} question(s) already exist."

        return True, f"\nImported {imported_count} question(s) from {file_import}. Skipped {skipped_count} duplicate(s)."

    except Exception as e:
        return False, f"\nError importing questions: {e}"
    


