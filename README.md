# Quiz App / Exam Engine (Python CLI)

A command-line Quiz Application built with Python that allows users to create, manage, search, and take quizzes from a customizable question bank.

This project was developed as part of my Python portfolio journey to practice application architecture, JSON data persistence, search systems, statistics, and modular program design.

## Features

### Quiz System

* Start full quizzes
* Start random quizzes
* Category selection
* Difficulty selection
* Score calculation
* Pass/fail tracking
* Quiz history storage

### Timer Mode

* Enable or disable timer mode
* Custom timer duration
* Automatic timeout handling

### Question Management

* Add questions
* Update questions
* Delete individual questions
* Delete all questions
* View question bank
* Question ID system

### Search System

* Search by keyword
* Search by category
* Search by difficulty
* Search by ID
* View detailed question information

### Statistics

* Total quizzes taken
* Average score
* Highest and lowest scores
* Pass rate
* Best and worst quiz attempts
* Best and worst categories
* Pass streak tracking
* Question bank breakdown by category and difficulty

### Data Management

* Import built-in question banks
* Backup questions
* Backup scores
* Restore questions
* Restore scores
* Duplicate question detection during imports

## Technologies Used

* Python 3
* JSON
* pathlib
* shutil
* inputimeout
* collections.defaultdict

## Requirements

* Python 3.10 or newer
* Dependencies listed in requirements.txt

## Project Structure

```text
Quiz-App/
│
├── main.py
├── quiz.py
├── storage.py
├── utils.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── data/
│   ├── quizzes/
│   │   ├── quizzes.json
│   │   └── builtin/
│   │       └── *.json
│   │
│   ├── scores/
│   └── backups/
│
└── screenshots/
```

## Screenshots

### Main Menu
![Main Menu](screenshots/main-menu.PNG)

### Category Selection
![Category Selection](screenshots/category_selection.PNG)

### Quiz Confirmation & Timer Settings
![Quiz Confirmation & Timer Settings](screenshots/quiz-setup.PNG)

### Quiz Gameplay
![Quiz Gameplay](screenshots/quiz-gameplay.PNG)

### Question Management
![Question Management](screenshots/question-management.PNG)

### Statistics
![Statistics](screenshots/statistics.PNG)

### Search Results
![Search Results](screenshots/search-results.PNG)

### Data Management
![Data Management](screenshots/data-management.PNG)

## Installation

Clone the repository:

```bash
git clone https://github.com/Haraaa09/quiz-app.git
cd Quiz-App
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Running the Application

```bash
python main.py
```

## Learning Objectives

This project helped me practice:

* Modular program design
* File handling and persistence
* JSON data management
* Menu-driven CLI applications
* Search and filtering systems
* Data validation
* Error handling
* Application architecture
* Working with external Python packages

## Future Improvements

Planned enhancements for future versions:

* Question import/export improvements
* Advanced statistics and analytics
* Logging system
* Multi-user support
* Additional quiz modes
* Improved search filters
* GUI version

## Author

Built by Brent Vallarta as part of a Python portfolio project series.
