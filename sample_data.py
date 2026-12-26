"""Sample topics: one subject for the tests, and an exam week for the page.

These numbers are placeholders. Replace them with counts from real past papers.
"""

from engine import Topic

SAMPLE_TOPICS = [
    Topic(name="Stacks and queues", marks=10, chance=0.9, hours=3, known=0.5),
    Topic(name="Linked lists", marks=10, chance=0.8, hours=4, known=0.25),
    Topic(name="Trees and BST", marks=20, chance=0.9, hours=6, known=0.25),
    Topic(name="Graphs BFS/DFS", marks=10, chance=0.8, hours=5, known=0),
    Topic(name="Hashing", marks=10, chance=0.6, hours=2.5, known=0),
    Topic(name="Sorting", marks=10, chance=0.7, hours=3, known=0.5),
    Topic(name="Heaps", marks=10, chance=0.5, hours=3.5, known=0),
    Topic(name="AVL trees", marks=10, chance=0.4, hours=4.5, known=0),
]

# A sample exam week
WEEK_TOPICS = [
    Topic(name="Integration", marks=20, chance=0.9, hours=4, known=0.25, exam="Maths"),
    Topic(name="Matrices", marks=15, chance=0.8, hours=3, known=0, exam="Maths"),
    Topic(name="Probability", marks=15, chance=0.6, hours=4, known=0, exam="Maths"),
    Topic(name="Electricity", marks=20, chance=0.8, hours=5, known=0.25, exam="Physics"),
    Topic(name="Waves", marks=10, chance=0.7, hours=3, known=0, exam="Physics"),
    Topic(name="Optics", marks=15, chance=0.6, hours=3, known=0.5, exam="Physics"),
    Topic(name="Trees", marks=20, chance=0.9, hours=6, known=0.25, exam="Computer Science"),
    Topic(name="Graphs", marks=10, chance=0.8, hours=5, known=0, exam="Computer Science"),
    Topic(name="Hashing", marks=10, chance=0.6, hours=2.5, known=0, exam="Computer Science"),
]

# Study days from today until each exam. Physics has 4 days in total,
# and that includes the 2 days before Maths.
WEEK_EXAM_DAYS = {"Maths": 2, "Physics": 4, "Computer Science": 6}

WEEK_HOURS_PER_DAY = 3
