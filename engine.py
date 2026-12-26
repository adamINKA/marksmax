"""The thinking part of MarksMax. Nothing in this file touches the screen."""

from dataclasses import dataclass
import math


@dataclass
class Topic:
    """One exam topic."""

    name: str      # topic name
    marks: float   # marks it usually carries in a paper, 0 or more
    chance: float  # share of past papers it appeared in, 0 to 1
    hours: float   # hours needed to prepare it, above 0, in steps of 0.5
    known: float   # how much of it you already know, 0 to 1
    exam: str = ""  # which exam it belongs to, only needed for the week plans


def gain(topic):
    """Return the marks you can expect to gain by studying this topic.

    Formula: marks * chance * (1 - known)
    """
    return topic.marks * topic.chance * (1-topic.known)


def gain_per_hour(topic):
    """Return the marks you can expect to gain per hour of studying this topic.

    Formula: gain(topic) / hours
    """
    return gain(topic) / topic.hours


def simple_plan(topics, hours_left):
    """Return a quick plan. This is the baseline that best_plan has to beat.

    Sort by gain per hour, highest first. Take each topic that still fits.

    Returns three things, in this order:
        chosen      a list of the chosen topics
        total_gain  the gains of the chosen topics added up
        hours_used  the hours of the chosen topics added up
    """
    chosen = []
    total_gain = 0
    hours_used = 0

    for topic in sorted(topics, key=gain_per_hour, reverse=True):
        if hours_used + topic.hours <= hours_left and gain(topic) > 0:
            chosen.append(topic)
            total_gain += gain(topic)
            hours_used += topic.hours

    return chosen, total_gain, hours_used


def best_plan(topics, hours_left):
    """Return the plan with the highest total gain that fits in hours_left.

    best_gain[slot] is the most marks possible in that many half hours.
    Each topic is added to every slot where it improves the plan.

    Returns the same three things as simple_plan:
        chosen, total_gain, hours_used
    """
    slots = max(0, math.floor(hours_left * 2))
    best_gain = [0] * (slots + 1)
    best_used = [0] * (slots + 1)
    best_topics = [[] for _ in range(slots + 1)]

    for topic in topics:
        if gain(topic) <= 0:
            continue
        need = math.ceil(topic.hours * 2)

        for slot in range(slots, need - 1, -1):
            new_gain = round(best_gain[slot - need] + gain(topic), 6)
            new_used = best_used[slot - need] + need
            more_marks = new_gain > best_gain[slot]
            same_marks_less_time = new_gain == best_gain[slot] and new_used < best_used[slot]

            if more_marks or same_marks_less_time:
                best_gain[slot] = new_gain
                best_used[slot] = new_used
                best_topics[slot] = best_topics[slot - need] + [topic]

    chosen = sorted(best_topics[slots], key=gain_per_hour, reverse=True)
    hours_used = sum(topic.hours for topic in chosen)
    return chosen, best_gain[slots], hours_used


def fits_every_exam(topics, hours_before):
    """Return True if all these topics can be finished before their exams.

    hours_before maps each exam to the total study hours available before it.
    For every exam, the topics for that exam and all earlier exams must fit
    in the hours before it.
    """
    for exam_limit in hours_before.values():
        hours_needed = 0
        for topic in topics:
            if hours_before[topic.exam] <= exam_limit:
                hours_needed += topic.hours
        if hours_needed > exam_limit:
            return False
    return True


def simple_week_plan(topics, hours_before):
    """Return a quick plan for several exams. best_week_plan has to beat it.

    Go through topics by gain per hour, highest first. Take a topic only if
    every exam's topics can still be finished in time.
    Topics whose exam is not in hours_before are left out.

    Returns the same three things as simple_plan:
        chosen, total_gain, hours_used
    """
    chosen = []
    total_gain = 0
    hours_used = 0

    for topic in sorted(topics, key=gain_per_hour, reverse=True):
        if topic.exam not in hours_before or gain(topic) <= 0:
            continue
        if fits_every_exam(chosen + [topic], hours_before):
            chosen.append(topic)
            total_gain += gain(topic)
            hours_used += topic.hours

    return chosen, total_gain, hours_used


def best_week_plan(topics, hours_before):
    """Return the plan with the highest total gain for several exams.

    Uses the same slots as best_plan: best_gain[slot] is the most marks
    possible in that many half hours. The exams are added one at a time,
    earliest first, and a topic may only use slots up to its exam's hours.
    Topics whose exam is not in hours_before are left out.

    Returns the same three things as simple_plan, with the topics in study
    order: earliest exam first, then highest gain per hour.
    """
    exams = sorted(hours_before, key=hours_before.get)
    slots = 0
    for exam in exams:
        slots = max(slots, math.floor(hours_before[exam] * 2))

    best_gain = [0] * (slots + 1)
    best_used = [0] * (slots + 1)
    best_topics = [[] for _ in range(slots + 1)]

    for exam in exams:
        limit = max(0, math.floor(hours_before[exam] * 2))

        for topic in topics:
            if topic.exam != exam or gain(topic) <= 0:
                continue
            need = math.ceil(topic.hours * 2)

            for slot in range(limit, need - 1, -1):
                new_gain = round(best_gain[slot - need] + gain(topic), 6)
                new_used = best_used[slot - need] + need
                more_marks = new_gain > best_gain[slot]
                same_marks_less_time = new_gain == best_gain[slot] and new_used < best_used[slot]

                if more_marks or same_marks_less_time:
                    best_gain[slot] = new_gain
                    best_used[slot] = new_used
                    best_topics[slot] = best_topics[slot - need] + [topic]

        # This exam is over, so its result can't improve any more.
        # Later exams start from it, whichever later slot they use.
        for slot in range(limit + 1, slots + 1):
            best_gain[slot] = best_gain[limit]
            best_used[slot] = best_used[limit]
            best_topics[slot] = best_topics[limit]

    chosen = []
    for exam in exams:
        exam_topics = [topic for topic in best_topics[slots] if topic.exam == exam]
        chosen += sorted(exam_topics, key=gain_per_hour, reverse=True)
    hours_used = sum(topic.hours for topic in chosen)
    return chosen, best_gain[slots], hours_used
