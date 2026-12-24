"""Sample topics for one subject.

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
