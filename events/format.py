"""
Event formatting utilities.
"""
from __future__ import annotations

from typing import Union


def format_duration(days: Union[int, str]) -> str:
    if days == "Always":
        return "All-Time"
    if days == 1:
        return "1 Day"
    if days < 7:
        return f"{days} Days"
    if days == 7:
        return "1 Week"
    if days < 30:
        weeks = round(days / 7)
        return "1 Week" if weeks == 1 else f"{weeks} Weeks"
    if days == 30:
        return "1 Month"
    months = round(days / 30)
    return "1 Month" if months == 1 else f"{months} Months"


def format_repeat(repeat: Union[int, str]) -> str:
    if repeat == "Unknown":
        return "Unknown (Need more data)"
    if repeat == "Unregularly":
        return "Unregularly"
    if repeat == "Seasonal":
        return "Seasonal"
    if repeat == 0:
        return "Never"

    known = {7: "Weekly", 30: "Monthly", 90: "Quarterly", 365: "Yearly"}
    if repeat in known:
        return f"{known[repeat]} ({repeat} Days)"

    if repeat % 7 == 0 and repeat < 30:
        weeks = repeat // 7
        return f"Every {weeks} Week{'s' if weeks > 1 else ''} ({repeat} Days)"

    if repeat % 30 == 0 and repeat < 365:
        months = repeat // 30
        return f"Every {months} Month{'s' if months > 1 else ''} ({repeat} Days)"

    return f"Every {repeat} Days"