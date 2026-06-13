# Study Planner Agent

Study Planner Agent is a production-ready Streamlit application that creates personalized study schedules for students based on their learning goal, current level, available study hours, and target completion date.

## Features

- Personalized daily, weekly, and monthly study plans
- Learning milestones, revision cycles, practice sessions, mock tests, and final assessment plan
- Resource recommendations, project suggestions, interview preparation tasks, weekly goals, and productivity tips
- Technical subject detection for coding projects, interview questions, and practice platforms
- Dashboard with summary cards, tables, progress bars, tabs, and expandable sections
- Export generated plans as PDF, CSV, and TXT
- User-friendly validation for empty fields, invalid dates, and invalid study hours

## Multilingual Support

The full web interface supports two languages only:

- English
- Telugu (తెలుగు)

The language selector is available at the top of the app. Interface text is managed centrally in `translations.py`, and generated study-plan content follows the selected language.

## Installation

```bash
pip install -r requirements.txt
```

## Usage

```bash
streamlit run app.py
```

Then open the local Streamlit URL shown in the terminal.

## Project Structure

```text
study-planner-agent/
├── app.py
├── planner.py
├── translations.py
├── utils.py
├── requirements.txt
├── README.md
├── assets/
├── data/
├── exports/
└── screenshots/
```

## Screenshots

Add screenshots in the `screenshots/` folder after running the app locally.

Suggested screenshots:

- Planner form
- Generated dashboard
- Export page
- Telugu interface

## Future Enhancements

- Optional login and saved study plans
- Calendar integration
- Adaptive progress updates
- LLM-powered topic generation
- Email reminders and streak tracking
- More export templates

## Notes

For best Telugu PDF rendering on Windows, the app automatically tries to use system Telugu-capable fonts such as Nirmala UI or Gautami. You can also place `NotoSansTelugu-Regular.ttf` in the `assets/` folder.
