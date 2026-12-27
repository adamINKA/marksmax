# MarksMax

**Make every study hour count.**

Too much syllabus, too few hours left? MarksMax shows what to study first across all your exams, so you gain the most marks in the time you have.

**Try it:** https://marksmax.streamlit.app

Built for Cosmo Hacks 2026, College+ division.

![The MarksMax start screen](start-screen.png)

![The plan for an example week with three exams](screenshot.png)

## How it works

1. Add your exams and how many days are left before each one.
2. Add topics: the marks, the hours to study it, how often it comes up and how much you already know.
3. MarksMax works out the marks you can expect to gain from each topic:

   `gain = marks × chance × (1 − known)`

4. It then finds the set of topics with the highest total gain, where every topic is finished before its exam.

### Why not just take the best marks per hour first?

Because that can waste time. Say you have 10 hours left:

| Topic | Hours | Marks |
|---|---|---|
| A | 6 | 13 |
| B | 5 | 10 |
| C | 5 | 10 |

A gives the most marks per hour, but it leaves 4 hours that nothing fits into, so you gain 13. B and C together fill all 10 hours and gain 20.

MarksMax solves this with dynamic programming (the 0/1 knapsack problem), going through the exams from earliest to latest. The tests compare its answers with a check of every possible combination.

## Known limits

- The results depend on your own estimates of marks, hours, how often a topic comes up and how much you know.
- MarksMax assumes that the gains from different topics simply add up.
- It ignores choice questions, where you pick which ones to answer.
- Your exams and topics are lost when you refresh the page.

## Files

| File | What it does |
|---|---|
| `engine.py` | Works out the plan |
| `app.py` | The web page, made with Streamlit |
| `test_engine.py` | 10 tests for the engine |
| `sample_data.py` | The example week |

## Run it

In PowerShell, from this folder:

```
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m pytest
.venv\Scripts\python -m streamlit run app.py
```

## AI use

I used AI (Claude and Claude Code) for a large part of this project.

- **Done by Amit:** wrote `gain`, collected feedback from classmates, and chose the idea, exam week, the tagline and the thumbnail from options. Also decided to design for students in any country.
- **Written by Amit with AI help:** `gain_per_hour`, `simple_plan`, and the expected answer in test 5.
- **Done by AI:** suggested the idea, wrote `best_plan`, the exam week functions, the tests, the sample data and the web page, and made the thumbnail and this README.
- **Changed after classmates tried it:** the start screen and the forms, which replaced tables that were hard to edit.
