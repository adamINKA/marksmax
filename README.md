# marksmax
Too much syllabus, too few hours left? MarksMax tells you which topics to study and which to skip, so you gain the most marks before your exam.

## Run it

In PowerShell, from this folder:

```
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m pytest
.venv\Scripts\python -m streamlit run app.py
```

## AI use

Up to date as of milestone 4.

- **Written by AI (Claude Code):** `best_plan` and the `Topic` dataclass in `engine.py`, the function outlines and docstrings, `sample_data.py`, `test_engine.py`, the web page in `app.py`, its theme in `.streamlit/config.toml`, and the "Run it" and "AI use" sections of this file.
- **Written by Amit:** `gain` in `engine.py`.
- **Written by Amit with AI help:** `gain_per_hour` and `simple_plan` in `engine.py`, and the expected answer in test 5.
