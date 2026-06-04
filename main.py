import quiz
import storage
import utils
import random
import textwrap

MAIN_MENU_OPTIONS = {
    '1': 'Start Quiz',
    '2': 'View Scores',
    '3': 'View Statistics',
    '4': 'View/Edit Questions',
    '5': 'Data Management',
    '0': 'Exit'
}

EDIT_MENU_OPTIONS = {
    '1': 'View Questions',
    '2': 'Add Question',
    '3': 'Delete Question',
    '4': 'Update Question',
    '5': 'Search Questions',
    '0': 'Return to Main Menu'
}

DELETE_MENU_OPTIONS = {
    '1': 'Delete a Question',
    '2': 'Delete All Questions',
    '0': 'Return to Edit Menu'
}

SEARCH_MENU_OPTIONS = {
    '1': 'Search by Keyword',
    '2': 'Search by Category',
    '3': 'Search by Difficulty',
    '4': 'Search by ID',
    '0': 'Return to View/Edit Menu'
}

SEARCH_ACTION_OPTIONS = {
    '1': 'View Details',
    '2': 'Delete Question',
    '3': 'Update Question',
    '4': 'Return to Search Results',
    '0': 'Back to Search Menu'
}

IMPORT_BACKUP_OPTIONS = {
    '1': 'Import Question Bank',
    '2': 'Backup & Restore',
    '0': 'Back to Main Menu'
}

BACKUP_RESTORE_OPTIONS = {
    '1': 'Backup Questions',
    '2': 'Backup Scores',
    '3': 'Restore Questions',
    '4': 'Restore Scores',
    '0': 'Return to Data Management Menu'
}

MIN_TIMER = 10
MAX_TIMER = 30
DEFAULT_TIMER = 20

def main():
    message = ""
    while True:
        utils.clear_screen()
        show_menu(MAIN_MENU_OPTIONS, "Main Menu")
        if message:
            print(message)
            message = ""
        choice = input("\nSelect an option: ")
        if choice == '1':
            quiz_config = {
                "categories": [],
                "difficulties": [],
                "timer_enabled": False,
                "timer_duration": DEFAULT_TIMER
            }
            handle_select_category_menu(quiz_config)

        elif choice == '2':
            handle_view_scores_menu()

        elif choice == '3':
            utils.clear_screen()
            quiz.view_statistics()
            input("Press Enter to go back...")

        elif choice == '4':
            handle_edit_menu()

        elif choice == '5':
            handle_import_backup_menu()
            pass

        elif choice == '0':
            print("Exiting...")
            break

        else:
            message = "\nInvalid option. Please try again."

# ------ Menu Functions ------ #
def show_menu(options, title=None):
    if not options:
        return
    if title:
        print(f"========== {title} ==========\n")
    for key, value in options.items():
        print(f"{key}. {value}")

def show_edit_menu(options, title=None):
    if title:
        print(f"========== {title} ==========\n")
    menu_layout = [
    ('1', '4'),
    ('2', '5'),
    ('3', ''),
    ('0', '')
    ]

    for left, right in menu_layout:
        left_text = f"{left}. {options[left]}" if left else ""
        right_text = f"{right}. {options[right]}" if right else ""
        print(f"{left_text:<25}{right_text}")

# ------ Quiz Selection Flow ------- #
def handle_select_category_menu(quiz_config):
    remaining_categories = quiz.get_all_categories()
    if remaining_categories is None:
        utils.clear_screen()
        print("No questions available. Please add questions first.\n")
        input("Press Enter to return...")
        return
    chosen_categories = quiz_config["categories"]
    message = ""

    while True:
        utils.clear_screen()
        print("===== Select Category =====")
        if chosen_categories:
            print("\nCategories:")
            for cat in chosen_categories:
                print(f"- {cat}")
        print()

        show_menu(generate_menu_select_options(remaining_categories, chosen_categories, "category"))

        if message:
            print(message)
            message = ""

        try:
            choice = int(input("\nSelect category (or 0 to cancel): "))

            proceed_index = 1 if chosen_categories else None
            remove_index = 2 if chosen_categories else None
            category_start = 3 if chosen_categories else 1
            category_end = category_start + len(remaining_categories) - 1

            if choice == 0:
                return
            
            elif chosen_categories and choice == proceed_index:
                result = handle_select_difficulty_menu(quiz_config)
                if result == "start":
                    return
                
            elif chosen_categories and choice == remove_index:
                handle_remove_option_menu(remaining_categories, chosen_categories, "category")   

            elif category_start <= choice <= category_end:
                selected_index = choice - category_start
                selected_category = remaining_categories.pop(selected_index)
                chosen_categories.append(selected_category)
                message = f"\n{selected_category} category added."

            elif choice == category_end + 1 and remaining_categories:
                chosen_categories.extend(remaining_categories)
                remaining_categories.clear()
                message = "\nAll existing categories has been added."

            else:
                message = "\nPlease enter a valid number."

        except ValueError:
            message = "\nPlease enter a valid number."

def handle_select_difficulty_menu(quiz_config): #output must have return 'start' if proceeded
    remaining_difficulties = ['Easy', 'Medium', 'Hard']
    chosen_difficulties = quiz_config['difficulties']
    message = ""

    while True:
        utils.clear_screen()
        print("===== Select Difficulties =====")
        if chosen_difficulties:
            print("\nDifficulties:")
            for diff in chosen_difficulties:
                print(f"- {diff}")
        print()

        show_menu(generate_menu_select_options(remaining_difficulties, chosen_difficulties, "difficulty"))

        if message:
            print(message)
            message = ""

        try:
            choice = int(input("\nSelect difficulty (or 0 to cancel): "))

            proceed_index = 1 if chosen_difficulties else None
            remove_index = 2 if chosen_difficulties else None
            difficulty_start = 3 if chosen_difficulties else 1
            difficulty_end = difficulty_start + len(remaining_difficulties) - 1

            if choice == 0:
                return
            
            elif chosen_difficulties and choice == proceed_index:
                result = handle_quiz_confirmation_menu(quiz_config)
                if result == "start":
                    return "start"
                
            elif chosen_difficulties and choice == remove_index:
                handle_remove_option_menu(remaining_difficulties, chosen_difficulties, "difficulty")  

            elif difficulty_start <= choice <= difficulty_end:
                selected_index = choice - difficulty_start
                selected_difficulty = remaining_difficulties.pop(selected_index)
                chosen_difficulties.append(selected_difficulty)
                message = f"\n{selected_difficulty} difficulty added."
 
            elif choice == difficulty_end + 1 and remaining_difficulties:
                chosen_difficulties.extend(remaining_difficulties)
                remaining_difficulties.clear()
                message = "\nAll difficulties has been added."

            else:
                message = "\nPlease enter a valid number."

        except ValueError:
            message = "\nPlease enter a valid number."

def generate_menu_select_options(remaining, chosen, usage):
    option_menu = {}
    count = 1
    if chosen:
        option_menu[str(count)] = "Proceed"
        count += 1

        option_menu[str(count)] = f"Remove {usage.capitalize()}"
        count += 1

    for item in remaining:
        option_menu[str(count)] = f"Add {item}"
        count += 1

    if remaining:
        option_menu[str(count)] = f"All {usage.capitalize()}"

    option_menu["0"] = "Go Back"
    return option_menu

def handle_remove_option_menu(remaining, chosen, usage):
    message = ""
    while True:   
        utils.clear_screen()

        if not chosen:
            input(f"No {usage.lower()} left. Press Enter to continue...")
            return
        
        print(f"\n===== {usage.capitalize()} Category =====")
        print(f"\nChosen {usage.capitalize()}:")
        
        for i, item in enumerate(chosen, start=1):
            print(f"{i}. {item}")

        if message:
            print(message)
            message = ""

        try:
            remove_choice = int(input(f"\nSelect {usage.lower()} to remove: (or 0 to go back) "))

            if remove_choice == 0:
                return
            
            elif 1 <= remove_choice <= len(chosen):
                removed = chosen.pop(remove_choice - 1)
                remaining.append(removed)
                message = f"\n{removed} {usage} removed."
            
            else:
                message = "\nInvalid choice."

        except ValueError:
            message = "\nPlease enter a valid number."

def handle_quiz_confirmation_menu(quiz_config):
    cat_questions = quiz.get_questions_by_category(quiz_config['categories'])
    all_questions = [q for q in cat_questions if q['difficulty'] in quiz_config['difficulties']]
    total_questions = len(all_questions)
    message = ""

    if total_questions == 0:
        print("No questions available.")
        input("Press Enter to return...")
        return

    while True:
        utils.clear_screen()
        quiz_confirmation_menu(quiz_config, total_questions)
        if message:
            print(message)
            message = ""
        choice = input("\nSelect option: ")

        if choice == '1':
            selected_questions = all_questions
            quiz.start_quiz(quiz_config, selected_questions)
            return "start"
        
        elif choice == '2':
            result = handle_random_quiz_menu(quiz_config, all_questions)
            if result == "start":
                return result
            
        elif choice == '3':
            if not quiz_config['timer_enabled']:
                quiz_config['timer_enabled'] = True
                message = f"\nTimer mode enabled"
            else:
                quiz_config['timer_enabled'] = False
                message = "\nTimer mode disabled."

        elif choice == '4' and quiz_config['timer_enabled']:
            timer_duration = get_timer_setting()
            if timer_duration is None:
                message = "\nTimer mode setting cancelled."
                continue
            quiz_config['timer_duration'] = timer_duration
            message = f"\nTimer set to {timer_duration} seconds."

        elif choice == '0':
            return "back"
        
        else:
            message = "\nPlease enter a valid choice."

def get_timer_setting():
    message = ""
    while True:
        utils.clear_screen()
        print("===== Timer Setting =====\n")
        print(f"Enter timer duration in seconds ({MIN_TIMER}-{MAX_TIMER} seconds).")
        print(f"Default is {DEFAULT_TIMER} seconds.")
        if message:
            print(message)
            message = ""

        choice = input("\nTimer duration [Enter=default | 0=cancel]: ").strip()

        if choice == '0':
            return None

        if choice == '':
            return DEFAULT_TIMER

        try:
            timer = int(choice)
            if MIN_TIMER <= timer <= MAX_TIMER:
                return timer
            else:
                message = f"\nPlease enter a number between {MIN_TIMER} and {MAX_TIMER}."
        except ValueError:
            message = "\nPlease enter a valid number."


def quiz_confirmation_menu(quiz_config, total_questions):
    chosen_categories = quiz_config['categories']
    chosen_difficulties = quiz_config['difficulties']
    timer_enabled = quiz_config['timer_enabled']
    
    print("==== Quiz Confirmation ====\n")
    print("Timer mode:", "Enabled" if timer_enabled else "Disabled\n")
    if timer_enabled:
        print(f"Timer duration per question: {quiz_config['timer_duration']} seconds\n")

    print("Selected Categories:")
    for cat in chosen_categories:
        print(f"• {cat}")

    print("\nSelected Difficulties:")
    for diff in chosen_difficulties:
        print(f"• {diff}")

    print(f"\nTotal Available Questions: {total_questions}\n")

    show_menu(generate_quiz_confirm_options(quiz_config['timer_enabled']))

def generate_quiz_confirm_options(timer_enabled):
    option_menu = {
        '1': 'Start Full Quiz',
        '2': 'Start Random Quiz',
        '3': 'Disable Timer Mode' if timer_enabled else 'Enable Timer Mode',
    }
    if timer_enabled:
        option_menu['4'] = 'Set Timer Duration'
    option_menu['0'] = 'Go Back'
    return option_menu

def handle_random_quiz_menu(quiz_config, all_questions):
    total_questions = len(all_questions)

    while True:
        try:
            amount = int(input(f"How many random questions? (1-{total_questions}) (0 if back): "))

            if amount == 0:
                print("Returning...")
                return

            if 1 <= amount <= total_questions:
                selected_questions = random.sample(all_questions, amount)
                quiz.start_quiz(quiz_config, selected_questions)
                return "start"

            else:
                print("Invalid amount.")

        except ValueError:
            print("Please enter a valid number.")

# ------ View Scores Menu ------ #
def handle_view_scores_menu():
    message = ""
    while True:
        utils.clear_screen()
        status = quiz.view_scores()
        if not status:
            print("No scores available. Complete a quiz to generate scores.")
            input("\nPress Enter to go back...")
            return
        show_menu({
            '1': 'Clear score history',
            '0': 'Return to Main Menu'
                })
        if message:
            print(message)
            message = ""
        choice = input("\nSelect an option: ")
        if choice == '1':
            confirmation = utils.ask_yes_no("Are you sure you want to clear ALL scores? (y/n): ")
            if confirmation == 'y':
                storage.clear_scores()
                utils.clear_screen()
                print("All scores have been cleared.")
                input("\nPress Enter to go back...")
                return
        elif choice == '0':
            return
        else:
            message = "\nInvalid option. Please try again."

# ------ Edit Menu Flow ------ #
def handle_edit_menu():
    message = ""
    while True:
        utils.clear_screen()
        show_edit_menu(EDIT_MENU_OPTIONS, "Edit/View Questions")
        if message:
            print(message)
            message = ""

        edit_choice = input("\nSelect an option: ")

        if edit_choice == '1': #view
            utils.clear_screen()
            quiz.display_questions()
            input("Press Enter to return...")

        elif edit_choice == '2': #add
            quiz.add_question()
            
        elif edit_choice == '3': #delete
            handle_delete_menu()

        elif edit_choice =='4': #update
            utils.clear_screen()
            quiz.update_question_by_id()

        elif edit_choice =='5': #search
            handle_search_menu()

        elif edit_choice == '0':
            break
        else:
            message = "\nInvalid option. Please try again."

def handle_delete_menu():
    questions_json = storage.load_questions()
    questions = questions_json["questions"]
    message = ""

    if not questions:
        utils.clear_screen()
        print("No questions available to delete.\n")
        input("Press Enter to return...")
        return

    while True:
        utils.clear_screen()
        show_menu(DELETE_MENU_OPTIONS, "Delete Questions")
        if message:
            print(message)
            message = ""

        delete_choice = input("\nSelect an option: ")

        if delete_choice == '1':
            while True:
                utils.clear_screen()
                quiz.display_questions(questions)

                delete_question = quiz.get_question_by_id(questions, "delete")
                if delete_question is None:
                    break

                status = quiz.delete_question(delete_question, questions, questions_json)
                if not status:
                    continue

                if not utils.do_again("delete"):
                    break

        elif delete_choice == '2':
            status = quiz.delete_all_questions()
            if status:
                return

        elif delete_choice == '0':
            break
        else:
            message = "\nInvalid option. Please try again."

# ------ Search Menu Flow ------ #
def handle_search_menu():
    message = ""
    while True:
        utils.clear_screen()
        show_menu(SEARCH_MENU_OPTIONS, "Search Questions")
        if message:
            print(message)
            message = ""
        search_choice = input("\nSelect an option: ")

        if search_choice == '1':
            search_by_keyword()

        elif search_choice == '2':
            search_by_category()

        elif search_choice == '3':
            search_by_difficulty()

        elif search_choice == '4':
            questions_json = storage.load_questions()
            questions = questions_json['questions']
            searched_question = quiz.get_question_by_id(questions, "search")
            handle_search_actions(searched_question, True)

        elif search_choice == '0':
            return
        else:
            message = "\nInvalid option. Please try again."

def search_by_keyword():
    while True:
        keyword = input("Enter keyword to search for (or enter '0' to return): ").strip().lower()
        if keyword == '0':
            return
        searched_questions = quiz.get_questions_by_keyword(keyword)
        if not searched_questions:
            print(f"\nNo matching questions found for keyword '{keyword}'.\n")
            continue
        handle_search_results(searched_questions)
        return

def search_by_category():
    while True:
        category = input("Enter category to search for (or enter '0' to return): ").strip().capitalize()
        if category == '0':
            return
        searched_questions = quiz.get_questions_by_category([category])
        if not searched_questions:
            print("\nNo categories available.\n")
            continue
        handle_search_results(searched_questions)
        return
    
def search_by_difficulty():
    while True:
        difficulty = input("Enter difficulty to search for (Easy, Medium, Hard), or enter '0' to return: ").strip().capitalize()
        if difficulty == '0':
            return
        if difficulty in {'Easy', 'Medium', 'Hard'}:
            searched_questions = quiz.get_questions_by_difficulty(difficulty)
            if not searched_questions:
                print(f"\nNo questions found with difficulty '{difficulty}'.\n")
                continue
            handle_search_results(searched_questions)
            return
        else:
            print("Invalid difficulty. Please enter Easy, Medium, or Hard.\n")

def handle_search_results(questions):
    while True:
        utils.clear_screen()
        print("========== Search Results ==========\n")
        if not questions:
            print("No questions found.\n")
            input("Press Enter to return...")
            return

        for question in questions:
            print(f"ID# {question['id']} - {textwrap.shorten(question['question'], width=70, placeholder='...')}")
        print()
        chosen_question = quiz.get_question_by_id(questions)
        if chosen_question is None:
            return
        
        action = handle_search_actions(chosen_question)
        if action == 'refresh_deleted':
            questions.remove(chosen_question)
            continue

        if action == 'back':
            return

def handle_search_actions(question, by_id=False):
    questions_json = storage.load_questions()
    questions = questions_json['questions']
    message = ""
    while True:
        utils.clear_screen()
        print("========== Question Actions ==========")
        print(f"\nQuestion: {textwrap.shorten(question['question'], width=70, placeholder='...')}")
        print()
        if by_id:
            show_menu({
                '1': 'View Details',
                '2': 'Delete Question',
                '3': 'Update Question',
                '0': 'Back to Search Menu'
            })
        else:
            show_menu(SEARCH_ACTION_OPTIONS)
        if message:
            print(message)
            message = ""

        choice = input("\nSelect an option: ")

        if choice == '1':
            result = handle_question_details(question, questions, questions_json)
            if result == 'refresh_deleted':
                return result

        elif choice == '2': #delete question
            if quiz.delete_question(question, questions, questions_json):
                return 'refresh_deleted'
            
        elif choice == '3': #update question
            question, _ = quiz.update_question_by_search(question, questions, questions_json)

        elif choice == '4' and not by_id:
            return 'again'
        
        elif choice == '0':
            return 'back'
        else:
            message = "\nInvalid option. Please try again."

def handle_question_details(question, questions, questions_json):
    message = ""
    while True:
        utils.clear_screen()
        quiz.view_question_details(question)
        show_menu({
            '1': 'Delete Question',
            '2': 'Update Question',
            '0': 'Back to Question Action Menu'
        })
        if message:
            print(message)
            message = ""
        detail_choice = input("\nSelect an option: ")
        if detail_choice == '1':
            if quiz.delete_question(question, questions, questions_json):
                return 'refresh_deleted'

        elif detail_choice == '2':
            question, _ = quiz.update_question_by_search(question, questions, questions_json)

        elif detail_choice == '0':
            return
        else:
            message = "\nInvalid option. Please try again."

# ------ Import/Backup Menu ------ #
def handle_import_backup_menu():
    message = ""
    while True:
        utils.clear_screen()
        show_menu(IMPORT_BACKUP_OPTIONS, "Data Management")
        if message:
            print(message)
            message = ""
        
        choice = input("\nSelect an option: ")
        if choice == '1':
            handle_import_menu()
        
        elif choice == '2':
            handle_backup_restore_options()

        elif choice == '0':
            return
        
        else:
            message = "\nInvalid option. Please try again."

def handle_import_menu():
    builtin_files = storage.get_builtin_filenames()
    message = ""
    while True:
        utils.clear_screen()
        show_menu(generate_import_menu(builtin_files), "Import Question Bank")
        if message:
            print(message)
            message = ""
        try:
            choice = int(input("\nSelect an option: "))
            if 1 <= choice <= len(builtin_files):
                selected_file = builtin_files[choice - 1]
                confirm = utils.ask_yes_no(f"Are you sure you want to import questions from {selected_file}? (y/n): ")
                if confirm == 'y':
                    status, stat_message = storage.import_builtin_questions(selected_file)
                    if status:
                        print(stat_message)
                        input("\nPress Enter to return...")
                    message = stat_message
                else:
                    message = "Import questions cancelled."
            elif choice == 0:
                return
            else:
                message = "\nInvalid option. Please try again."
        except ValueError:
            message = "\nPlease enter valid number."

def generate_import_menu(files):
    option_menu = {}
    count = 1
    
    for file in files:
        option_menu[count] = f"Import {file}"
        count += 1
    option_menu[0] = 'Return to Import & Backup Menu'

    return option_menu

def handle_backup_restore_options():
    message = ""
    while True:
        utils.clear_screen()
        show_menu(BACKUP_RESTORE_OPTIONS, "Backup & Restore")
        if message:
            print(message)
            message = ""

        choice = input("\nSelect an option: ")
        if choice == '1':
            confirm = utils.ask_yes_no("Are you sure you want to backup questions? (y/n): ")
            if confirm == 'y':
                _, stat_message = storage.backup_questions()
                message = stat_message
            else:
                message = "Backup questions cancelled."

        elif choice == '2':
            confirm = utils.ask_yes_no("Are you sure you want to backup scores? (y/n): ")
            if confirm == 'y':
                _, stat_message = storage.backup_scores()
                message = stat_message
            else:
                message = "Backup scores cancelled."

        elif choice == '3':
            confirm = utils.ask_yes_no("Are you sure you want to restore questions? (y/n): ")
            if confirm == 'y':
                _, stat_message = storage.restore_questions()
                message = stat_message
            else:
                message = "Restore questions cancelled."

        elif choice == '4':
            confirm = utils.ask_yes_no("Are you sure you want to restore scores? (y/n): ")
            if confirm == 'y':
                _, stat_message = storage.restore_scores()
                message = stat_message
            else:
                message = "Restore scores cancelled."

        elif choice == '0':
            return
        else:
            message = "\nInvalid option. Please try again."

main()