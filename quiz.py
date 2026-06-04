import storage
import utils
import random
from collections import defaultdict
import datetime
import textwrap
from inputimeout import inputimeout, TimeoutOccurred

# ------ Start Quiz Functions ------ #
def start_quiz(quiz_config, questions_list=None):
    print("Starting Quiz...\n")
    score = 0
    if questions_list is None:
        questions_json = storage.load_questions()
        questions = questions_json['questions']
    else:
        questions = questions_list
    total_questions = len(questions)

    if not questions:
        print("No questions available. Please add questions to start the quiz.\n")
        return
    
    random.shuffle(questions)
    for i, question in enumerate(questions, start=1):
        score += ask_question(i, question, total_questions, quiz_config)
    final_score = score / total_questions

    print(f"Your final score is: {score}/{total_questions} ({final_score:.2%})\n")

    passed = final_score >= 0.6
    if passed:
        print("Congratulations! You passed the quiz.\n")
    else:
        print("You did not pass the quiz.\n")

    score_obj = {
        "score": score,
        "total_questions": total_questions,
        "passed": passed,
        "category": quiz_config['categories'],
        "difficulty": quiz_config['difficulties'],
        "timestamp": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }

    storage.save_score(score_obj)

    input("Quiz finished. Press Enter to go back.")

def ask_question(index, question, total_questions, quiz_config):
    question_text = question['question']
    title = f" Question {index}/{total_questions} "
    width = min(max(len(question_text), 40) + 4, 80)

    message = ""
    while True:
        utils.clear_screen()

        print(f"{title:=^{width}}\n")
        if quiz_config['timer_enabled']:
            print(f"Timer: {quiz_config['timer_duration']} seconds")
            print("-" * width)
        print(question_text)

        for letter, choice in question["choices"].items():
            print(f"{letter}. {choice}")
        
        if message:
            print(message)
            message = ""

        answer = get_answer("Your answer: ", quiz_config)

        if answer is None:  
            print("\nTime's up!!")
            input("\nPress Enter to continue...")
            return 0
        
        if answer in question["choices"]:
            break
        
        message ="\nInvalid input. Enter letters only (e.g., A, B, C, D).\n"

    result = 1 if answer == question["answer"] else 0
    print(f"\nCorrect!" if result == 1 else f"\nWrong! The correct answer was {question['answer']}.")
    input("Press Enter to continue...")

    return result

def get_answer(prompt, quiz_config):
    try:
        if not quiz_config['timer_enabled']:
            return input(prompt).strip().upper()
        
        return inputimeout(prompt=prompt, timeout=quiz_config['timer_duration']).strip().upper()
    
    except TimeoutOccurred:
        return None

def view_scores():
    scores = storage.load_scores()
    if not scores:
        return False
    
    print("\n========== QUIZ SCORES ==========\n")
    
    for attempt, entry in enumerate(scores, start=1):
        status = "✔ PASSED" if entry["passed"] else "✘ FAILED"
        print(f"[ Attempt #{attempt} ]")
        print(f"Score   : {entry['score']} / {entry['total_questions']}")
        print(f"Status  : {status}")
        print(f"Date    : {entry['timestamp']}")
        print("-" * 35)

    print("\n=================================")
    return True

# ------ View Statistics Functions ------ #
def view_statistics():
    quiz_stats = calculate_quiz_statistics()
    quiz_counts = calculate_question_breakdown()

    print("\n========== QUIZ STATISTICS ==========\n")
    if not quiz_stats:
        print("No scores available to calculate statistics.")
    else:
        print(f"Total quizzes taken : {quiz_stats['total_quizzes']}")
        print(f"Average score       : {quiz_stats['average_score']:.2f}%")
        print(f"Highest score       : {quiz_stats['highest_score']}")
        print(f"Lowest score        : {quiz_stats['lowest_score']}")
        print(f"Pass rate           : {quiz_stats['pass_rate']:.2f}%")
        print(f"Last quiz score     : {quiz_stats['last_quiz_score']}")
        print(f"Best quiz score     : {quiz_stats['best_quiz_score']}")
        print(f"Worst quiz score    : {quiz_stats['worst_quiz_score']}")
        print(f"Best category       : {quiz_stats['best_category']}")
        print(f"Worst category      : {quiz_stats['worst_category']}")
        print(f"Longest pass streak : {quiz_stats['longest_pass_streak']}")
        print(f"Current pass streak : {quiz_stats['current_pass_streak']}")

    print("\n========== QUESTION BANK ==========\n")

    if not quiz_counts:
        print("No questions in the bank.\n")
        return
    else:
        total_questions, category_counts, difficulty_counts = quiz_counts
        print(f"TOTAL QUESTIONS: {total_questions}")
        print("-" * 30)
        
        print("\nCategories:")
        print("-" * 30)
        for category, count in category_counts.items():
            print(f"{category:<20} {count}")

        print("\nDifficulty:")
        print("-" * 30)
        for difficulty, count in difficulty_counts.items():
            print(f"{difficulty:<20} {count}")

        print("===================================\n")

#helper functions for view_statistics()
def calculate_quiz_statistics():
    scores = storage.load_scores()
    if not scores:
        return {}

    total_ratio = 0
    highest = float("-inf")
    lowest = float("inf")
    passed_count = 0

    best_ratio = float("-inf")
    worst_ratio = float("inf")
    best_score = float("-inf")
    worst_score = float("inf")
    best_score_str = ""
    worst_score_str = ""

    longest_pass_streak = 0
    current_pass_streak = 0

    category_stats = defaultdict(lambda: {"total_ratio": 0, "count": 0})

    for entry in scores:
        score = entry["score"]
        total = entry["total_questions"]
        passed = entry["passed"]

        ratio = score / total
        score_str = f"{score} / {total}"

        total_ratio += ratio

        for category in entry.get("category", []):
            category_stats[category]["total_ratio"] += ratio
            category_stats[category]["count"] += 1

        #best quiz
        if ratio > best_ratio or (ratio == best_ratio and score > best_score):
            best_ratio = ratio
            best_score = score
            best_score_str = score_str

        #worst quiz
        if ratio < worst_ratio or (ratio == worst_ratio and score < worst_score):
            worst_ratio = ratio
            worst_score = score
            worst_score_str = score_str

        highest = max(highest, score)
        lowest = min(lowest, score)

        if passed:
            passed_count += 1
            current_pass_streak += 1
            longest_pass_streak = max(longest_pass_streak, current_pass_streak)
        else:
            current_pass_streak = 0

    best_category = None
    worst_category = None
    best_category_ratio = float("-inf")
    worst_category_ratio = float("inf")

    for category, stats in category_stats.items():
        avg_ratio = stats["total_ratio"] / stats["count"]

        if avg_ratio > best_category_ratio:
            best_category_ratio = avg_ratio
            best_category = category

        if avg_ratio < worst_category_ratio:
            worst_category_ratio = avg_ratio
            worst_category = category

    count = len(scores)
    last_quiz = scores[-1]

    return {
        "total_quizzes": count,
        "average_score": total_ratio / count * 100,
        "highest_score": highest,
        "lowest_score": lowest,
        "pass_rate": passed_count / count * 100,
        "last_quiz_score": (
            f"{last_quiz['score']} / {last_quiz['total_questions']}"
        ),
        "best_quiz_score": f"{best_score_str} | {(best_ratio * 100):.2f}%",
        "worst_quiz_score": f"{worst_score_str} | {(worst_ratio * 100):.2f}%",
        "best_category": (f"{best_category} | {(best_category_ratio * 100):.2f}%"),
        "worst_category": (f"{worst_category} | {(worst_category_ratio * 100):.2f}%"),
        "longest_pass_streak": longest_pass_streak,
        "current_pass_streak": current_pass_streak,
    }
    

def calculate_question_breakdown():
    questions_json = storage.load_questions()
    questions = questions_json['questions']
    if not questions:
        return {}
    total_questions = len(questions)
    category_counts = defaultdict(int)
    difficulty_counts = defaultdict(int)
    for question in questions:
        category_counts[question["category"]] += 1
        difficulty_counts[question["difficulty"]] += 1

    return total_questions, category_counts, difficulty_counts
#end of view_statistics() helper functions

# ------ Edit Functions (Add) ------ #
def add_question():
    while True:
        question_text = get_question_text()
        if question_text is None:
            return
        category = get_category()
        if category is None:
            continue
        difficulty = get_difficulty()
        if difficulty is None:
            continue
        choices = get_choices()
        correct_answer = get_correct_answer()
        if correct_answer is None:
            continue

        questions_json = storage.load_questions()

        questions = questions_json["questions"]

        new_question = {
            "id": questions_json["next_id"],
            "question": question_text,
            "category": category,
            "difficulty": difficulty,
            "choices": choices,
            "answer": correct_answer
        }

        questions_json["next_id"] += 1
        questions.append(new_question)
        storage.save_questions(questions_json)

        print("Question added successfully!\n")

        if not utils.do_again("add"):
            return

#helper functions for add_question()
def get_question_text():
    question_text = input("\nEnter question text (or '0' to return): ").strip()

    if question_text == '0':
            print("Returning...\n")
            return None
    
    return question_text

def get_category():
    category = input("Enter the category for this question (or '0' to try again): ").strip().capitalize()
    if category == '0':
        return None
    return category

def get_difficulty():
    while True:
        difficulty = input("Enter the difficulty level (Easy, Medium, Hard), or enter '0' to try again.: ").strip().capitalize()
        if difficulty in ("Easy", "Medium", "Hard"):
            return difficulty
        elif difficulty == '0':
            return None
        else:
            print("Invalid difficulty. Please enter Easy, Medium, or Hard.\n")

def get_choices():
    choices = {}
    for letter in ["A", "B", "C", "D"]:
        choice_text = input(f"Enter choice {letter}: ")
        choices[letter] = choice_text

    return choices

def get_correct_answer():
    while True:
        correct_answer = input("Enter the letter of your answer (A, B, C, D), or enter '0' to try again.: ").upper()
        if correct_answer in ("A", "B", "C", "D"):
            validation = utils.ask_yes_no(f"Are you sure '{correct_answer}' is the correct answer? (y/n): ")
            if validation == 'y':
                return correct_answer
            elif validation == 'n':
                retry = utils.ask_yes_no("Would you like to try again? (y/n): ")
                if retry == 'y':
                    return None
            else:
                print("Please try again.\n")
        elif correct_answer == '0':
            return None
        else:
            print("Invalid input. Please enter A, B, C, or D.\n")

def display_questions(questions=None):
    if questions is None:
        questions = storage.load_questions().get("questions", [])

    if not questions:
        print("No questions available.\n")
        return

    id_width = 5
    category_width = 20
    question_width = 60

    print(
        f"{'ID':<{id_width}} "
        f"{'Category':<{category_width}} "
        f"{'Question':<{question_width}}"
    )

    print("-" * (id_width + category_width + question_width + 2))

    for q in questions:
        wrapped_question = textwrap.wrap(
            q["question"],
            width=question_width
        )

        print(
            f"{q['id']:<{id_width}} "
            f"{q['category']:<{category_width}} "
            f"{wrapped_question[0]:<{question_width}}"
        )

        for line in wrapped_question[1:]:
            print(
                f"{'':<{id_width}} "
                f"{'':<{category_width}} "
                f"{line:<{question_width}}"
            )

    print("-" * (id_width + category_width + question_width + 2))
    print()

def group_questions_by_category(questions):
    grouped = defaultdict(list)

    for i, question in enumerate(questions, start=1):
        category = question["category"]
        grouped[category].append((i, question["question"]))

    return grouped

# ------ Edit Functions (Delete) ------ #
def delete_all_questions():
    confirmation = utils.ask_yes_no("Are you sure you want to delete ALL questions? (y/n): ")
    if confirmation == 'y':
        storage.save_questions({"next_id": 1, "questions": []})
        print("All questions have been deleted.\n")
        input("Press Enter to return...")
        return True
    else:
        return False

def delete_question(question, questions, questions_json):
    if not confirm_deletion(question['id']):
        return False

    questions.remove(question)

    storage.save_questions(questions_json)

    print(
        f"\nDeleted question: [ID #{question['id']}] "
        f"{textwrap.shorten(question['question'], width=50, placeholder='...')}\n"
    )
    input("Press Enter to return...")
    return True

def confirm_deletion(choice):
    confirmation = utils.ask_yes_no(f"Are you sure you want to delete question ID #{choice}? (y/n): ")
    return confirmation == 'y'

# ------ Edit Functions (Update) ------ #
def update_question_by_id():
    while True:
        questions_json = storage.load_questions()
        questions = questions_json["questions"]

        if not questions:
            print("No questions available to update.\n")
            input("Press Enter to return...")
            return
        
        display_questions(questions)

        edit_question = get_question_by_id(questions, "update")
        if edit_question is None:
            return
        
        _, status = update_question(edit_question)

        if status == 'cancelled':
            continue

        storage.save_questions(questions_json)
        print("\nQuestion edited successfully!\n")

        if not utils.do_again("edit"):
            return
        
def update_question_by_search(question, questions, questions_json):
    edited_question, status = update_question(question)

    if status == 'cancelled':
        return question, False
    
    for i, q in enumerate(questions):
        if q['id'] == edited_question['id']:
            questions[i] = edited_question
            break
    
    storage.save_questions(questions_json)
    print("\nQuestion edited successfully!\n")
    input("Press enter to return...")

    return edited_question, True
            
def update_question(question):
    while True:
        question_text = get_question_text()
        if question_text is None:
            return question, "cancelled" #aborted
        category = get_category()
        if category is None:
            continue
        difficulty = get_difficulty()
        if difficulty is None:
            continue
        choices = get_choices()
        correct_answer = get_correct_answer()
        if correct_answer is None:
            continue
        
        #edited successfully
        question['question'] = question_text
        question['category'] = category
        question['difficulty'] = difficulty
        question['choices'] = choices
        question['answer'] = correct_answer

        return question, "again" #succeeded
            
# ------ Edit Functions (Search) ------ #
def view_question_details(question):
    print("========== Question Details ==========\n")

    print(
        f"ID: {question['id']} | "
        f"Category: {question['category']} | "
        f"Difficulty: {question['difficulty']}\n"
    )
    

    print("Question:")
    wrapped = textwrap.wrap(question['question'], width=60)
    for line in wrapped:
        print(line)
    print()

    print("Choices:")
    for key, value in question['choices'].items():
        print(f"{key}. {value}")

    answer = question['answer']
    print(f"\nAnswer: {answer}. {question['choices'][answer]}")

    print("======================================")

def get_question_by_id(questions, usage=None):
    question_map = {q["id"]:q for q in questions}
    while True:
        try:
            if usage:
                choice = int(input(f"Enter the question ID to {usage} (or 0 to cancel): "))
            else:
                choice = int(input(f"Enter the question ID (or 0 to cancel): "))

            if choice == 0:
                return None
            
            elif choice in question_map:
                return question_map[choice] #question to get
            
            print("Invalid question ID. Please try again.\n")

        except ValueError:
            print("Invalid input. Please enter a number.\n")

def get_questions_by_keyword(keyword):
    questions_json = storage.load_questions()
    questions = questions_json['questions']
    return [q for q in questions if keyword in q['question'].lower()]

def get_questions_by_category(category_list):
    questions_json = storage.load_questions()
    questions = questions_json['questions']
    return [q for q in questions if q["category"] in category_list]

def get_questions_by_difficulty(difficulty):
    questions_json = storage.load_questions()
    questions = questions_json['questions']
    return [q for q in questions if q["difficulty"] == difficulty]

def get_all_categories():
    questions_json = storage.load_questions()
    questions = questions_json['questions']
    if not questions:
        return None
    categories = set(q["category"] for q in questions)
    return sorted(categories)
