"""The thinking part of MarksMax. Nothing in this file touches the screen."""

from dataclasses import dataclass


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

    Work in half-hour units so that all hours are whole numbers.
    Leave out any topic with zero gain.

    Returns the same three things as simple_plan:
        chosen, total_gain, hours_used
    """
    raise NotImplementedError
