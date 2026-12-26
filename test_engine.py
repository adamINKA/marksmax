"""Tests for engine.py. Run them with: python -m pytest"""

import random
from itertools import combinations

import pytest

from engine import Topic, best_plan, best_week_plan, gain, simple_plan, simple_week_plan
from sample_data import SAMPLE_TOPICS, WEEK_EXAM_DAYS, WEEK_HOURS_PER_DAY, WEEK_TOPICS

# pytest.approx means "equal, ignoring tiny rounding errors".
# Computers store decimals imprecisely: 0.1 + 0.2 comes out as 0.30000000000000004.


def test_1_zero_hours_gives_empty_plan():
    chosen, total_gain, hours_used = simple_plan(SAMPLE_TOPICS, 0)
    assert chosen == []
    assert total_gain == 0
    assert hours_used == 0

    chosen, total_gain, hours_used = best_plan(SAMPLE_TOPICS, 0)
    assert chosen == []
    assert total_gain == 0
    assert hours_used == 0


def test_2_everything_fits():
    no_gain = Topic(name="Never asked", marks=10, chance=0, hours=1, known=0)
    topics = SAMPLE_TOPICS + [no_gain]

    chosen, total_gain, hours_used = best_plan(topics, 100)

    for topic in SAMPLE_TOPICS:
        assert topic in chosen
    assert no_gain not in chosen
    assert len(chosen) == len(SAMPLE_TOPICS)
    assert hours_used == 31.5


def test_3_known_topic_is_never_chosen():
    known = Topic(name="Known already", marks=50, chance=1, hours=1, known=1)
    new = Topic(name="New", marks=5, chance=1, hours=1, known=0)

    chosen, total_gain, hours_used = best_plan([known, new], 10)

    assert chosen == [new]


def test_4_never_uses_more_than_hours_left():
    for hours_left in [0.5, 2.5, 7, 10.5, 19, 31, 40]:
        for plan in [simple_plan, best_plan]:
            chosen, total_gain, hours_used = plan(SAMPLE_TOPICS, hours_left)

            real_hours = 0
            for topic in chosen:
                real_hours = real_hours + topic.hours

            assert hours_used == real_hours
            assert real_hours <= hours_left


def test_5_worked_out_by_hand():
    topics = [
        Topic(name="A", marks=13, chance=1, hours=6, known=0),
        Topic(name="B", marks=10, chance=1, hours=5, known=0),
        Topic(name="C", marks=10, chance=1, hours=5, known=0),
    ]

    # TODO Amit: work out the best plan for 10 hours on paper.
    # Then replace each None below with your answer.
    expected_names = ["B", "C"]  # a list of names in alphabetical order
    expected_gain = 20           # a number

    assert expected_names is not None, "Amit: fill in expected_names"
    assert expected_gain is not None, "Amit: fill in expected_gain"

    chosen, total_gain, hours_used = best_plan(topics, 10)

    names = []
    for topic in chosen:
        names.append(topic.name)
    names.sort()

    assert names == expected_names
    assert total_gain == pytest.approx(expected_gain)


def brute_force_gain(topics, hours_left):
    """Try every possible combination and return the highest gain that fits.

    Too slow for long lists, but easy to trust, so we check best_plan against it.
    """
    best = 0
    for size in range(len(topics) + 1):
        for group in combinations(topics, size):
            group_hours = 0
            group_gain = 0
            for topic in group:
                group_hours = group_hours + topic.hours
                group_gain = group_gain + gain(topic)
            if group_hours <= hours_left and group_gain > best:
                best = group_gain
    return best


def test_6_matches_brute_force():
    # A fixed seed gives the same "random" inputs every run,
    # so a failure can be repeated and investigated.
    rng = random.Random(2026)

    for round_number in range(200):
        topics = []
        for number in range(rng.randint(1, 9)):
            topic = Topic(
                name="Topic " + str(number),
                marks=rng.randint(0, 20),
                chance=rng.randint(0, 10) / 10,
                hours=rng.randint(1, 12) / 2,
                known=rng.randint(0, 4) / 4,
            )
            topics.append(topic)
        hours_left = rng.randint(0, 40) / 2

        chosen, total_gain, hours_used = best_plan(topics, hours_left)

        # Two different plans can tie, so compare the gain and not the topics.
        assert total_gain == pytest.approx(brute_force_gain(topics, hours_left))

        # The reported numbers must match the topics that were chosen.
        real_gain = 0
        real_hours = 0
        for topic in chosen:
            real_gain = real_gain + gain(topic)
            real_hours = real_hours + topic.hours
        assert total_gain == pytest.approx(real_gain)
        assert hours_used == real_hours
        assert real_hours <= hours_left


def test_7_sample_data_with_19_hours():
    chosen, total_gain, hours_used = simple_plan(SAMPLE_TOPICS, 19)
    assert total_gain == pytest.approx(32.0)

    chosen, total_gain, hours_used = best_plan(SAMPLE_TOPICS, 19)
    assert total_gain == pytest.approx(35.0)


# Tests for exam week


def is_possible(topics, hours_before):
    """Check a plan the way a student would: study for the earliest exam first,
    one topic after another, and see if each topic is finished before its exam.
    """
    clock = 0
    for exam in sorted(hours_before, key=hours_before.get):
        for topic in topics:
            if topic.exam == exam:
                clock = clock + topic.hours
        if clock > hours_before[exam]:
            return False
    return True


def brute_force_week_gain(topics, hours_before):
    """Try every combination and return the highest gain of a possible plan."""
    best = 0
    for size in range(len(topics) + 1):
        for group in combinations(topics, size):
            group_gain = 0
            for topic in group:
                group_gain = group_gain + gain(topic)
            if group_gain > best and is_possible(group, hours_before):
                best = group_gain
    return best


def test_8_sample_exam_week():
    hours_before = {}
    for exam in WEEK_EXAM_DAYS:
        hours_before[exam] = WEEK_EXAM_DAYS[exam] * WEEK_HOURS_PER_DAY

    chosen, total_gain, hours_used = simple_week_plan(WEEK_TOPICS, hours_before)
    assert total_gain == pytest.approx(37.0)
    assert is_possible(chosen, hours_before)

    chosen, total_gain, hours_used = best_week_plan(WEEK_TOPICS, hours_before)
    assert total_gain == pytest.approx(46.0)
    assert is_possible(chosen, hours_before)


def test_9_one_exam_matches_best_plan():
    topics = []
    for topic in SAMPLE_TOPICS:
        topics.append(
            Topic(topic.name, topic.marks, topic.chance, topic.hours, topic.known, exam="Maths")
        )

    for hours_left in [0, 0.5, 2.5, 7, 10.5, 19, 31, 40]:
        chosen, one_exam_gain, hours_used = best_plan(topics, hours_left)
        chosen, week_gain, hours_used = best_week_plan(topics, {"Maths": hours_left})
        assert week_gain == pytest.approx(one_exam_gain)


def test_10_week_plans_match_brute_force():
    rng = random.Random(2027)

    for round_number in range(200):
        # The exams are not in date order here, and two can be on the same day.
        hours_before = {}
        for exam in ["Maths", "Physics", "Biology"][: rng.randint(1, 3)]:
            hours_before[exam] = rng.randint(0, 30) / 2

        topics = []
        for number in range(rng.randint(1, 8)):
            topic = Topic(
                name="Topic " + str(number),
                marks=rng.randint(0, 20),
                chance=rng.randint(0, 10) / 10,
                hours=rng.randint(1, 12) / 2,
                known=rng.randint(0, 4) / 4,
                exam=rng.choice(list(hours_before)),
            )
            topics.append(topic)

        highest = brute_force_week_gain(topics, hours_before)

        for plan in [simple_week_plan, best_week_plan]:
            chosen, total_gain, hours_used = plan(topics, hours_before)

            # The plan is possible, and its numbers match its topics.
            assert is_possible(chosen, hours_before)
            real_gain = 0
            real_hours = 0
            for topic in chosen:
                real_gain = real_gain + gain(topic)
                real_hours = real_hours + topic.hours
            assert total_gain == pytest.approx(real_gain)
            assert hours_used == real_hours

            # No plan can beat brute force, and the best plan must equal it.
            assert total_gain <= highest + 0.001
            if plan == best_week_plan:
                assert total_gain == pytest.approx(highest)
