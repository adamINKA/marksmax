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

Up to date as of milestone 1.

- **Written by AI (Claude Code):** the `Topic` dataclass, the empty function outlines in `engine.py`, `sample_data.py`, `test_engine.py`, the starter `app.py`, and the "Run it" and "AI use" sections of this file.
- **To be written by Amit (not done yet):** `gain`, `simple_plan` and `best_plan` in `engine.py`, and the expected answer in test 5.
