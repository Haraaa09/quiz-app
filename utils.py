import os

def ask_yes_no(prompt):
    while True:
        ans = input(prompt).strip().lower()
        if ans in ("y", "n"):
            return ans
        print("Please enter 'y' for yes or 'n' for no.\n")

def do_again(usage):
    again = ask_yes_no(f"{usage.capitalize()} another question? (y/n): ")

    if again == 'n':
        print("Returning...\n")
        return False
    
    else:
        return True

def clear_screen():
    os.system("cls" if os.name == "nt" else "clear")

def normalize(text):
    return " ".join(text.split()).lower()
    
def question_signature(question):
    return (
        normalize(question["question"]),
        normalize(question["category"]),
        normalize(question["difficulty"]),
        tuple(sorted(question["choices"].items())),
        question["answer"]
    )
