# marksmax
Too much syllabus, too few hours left? MarksMax tells you which topics to study first, so you gain the most marks before your exam.

**Try it:** https://marksmax.streamlit.app

## Screenshot

<!-- Save a picture as screenshot.png in this folder, then replace the next line with:
![The MarksMax example week](screenshot.png) -->
*Screenshot coming soon.*

## Known limits

- The results depend on your own estimates of marks, hours, how often a topic comes up and how much you know.
- MarksMax assumes that the gains from different topics simply add up.
- It ignores choice questions, where you pick which ones to answer.
- Your exams and topics are lost when you refresh the page.

## Run it

In PowerShell, from this folder:

```
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m pytest
.venv\Scripts\python -m streamlit run app.py
```

## AI use

Up to date as of the clearer input boxes.

- **Idea and thumbnail:** AI (Claude) suggested the project idea and made the thumbnail.
- **Written by AI (Claude Code):** in `engine.py`, the `Topic` dataclass, `best_plan`, `fits_every_exam`, `simple_week_plan`, `best_week_plan`, and the function outlines and docstrings. Also `sample_data.py`, `test_engine.py`, the web page in `app.py`, its theme in `.streamlit/config.toml`, and every section of this file below the introduction.
- **Written by Amit:** `gain` in `engine.py`.
- **Written by Amit with AI help:** `gain_per_hour` and `simple_plan` in `engine.py`, and the expected answer in test 5.
- **Exam week:** AI wrote the functions, their method and rules, the tests and the sample data.
- **Changed after feedback from classmates:** the start screen and the forms, which replaced the editable tables. AI wrote the code for both.
- **Decided by Amit:** the idea, the tagline and the thumbnail, each chosen from options. Also adding exam week, chosen from a few options, and designing for students in any country.
- **Done by Amit:** collecting the classmates' feedback.
