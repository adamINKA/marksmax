"""The thinking part of MarksMax. Nothing in this file touches the screen."""

from dataclasses import dataclass
from itertools import combinations
import math


@dataclass
class Topic:
    """One exam topic."""

    name: str      # topic name
    marks: float   # marks it usually carries in a paper, 0 or more
    chance: float  # share of past papers it appeared in, 0 to 1
    hours: float   # hours needed to prepare it, above 0, in steps of 0.5
    known: float   # how much of it you already know, 0 to 1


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