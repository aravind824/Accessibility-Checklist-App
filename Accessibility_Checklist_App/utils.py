"""
utils.py
--------
General-purpose helper functions shared across the application:
    - Timestamp formatting
    - Status-to-color mapping (for GUI display)
    - Simple input/state validation helpers
"""

from datetime import datetime


def get_current_timestamp() -> str:
    """Return the current date and time as a formatted string."""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def get_current_date() -> str:
    """Return just the current date, formatted for report headers."""
    return datetime.now().strftime("%B %d, %Y")


def status_color(status: str) -> str:
    """
    Map a status label to a color hex code for GUI display.
    Used to visually reinforce the accessibility score status.
    """
    color_map = {
        "Excellent": "#1E8449",         # green
        "Good": "#2E86C1",              # blue
        "Needs Improvement": "#D68910", # orange
        "Poor": "#C0392B",              # red
    }
    return color_map.get(status, "#333333")


def format_score_line(passed: int, total: int) -> str:
    """Return a formatted 'x/y' score string, e.g. '8/10'."""
    return f"{passed}/{total}"


def safe_divide(numerator: float, denominator: float) -> float:
    """Divide safely, returning 0.0 if the denominator is zero."""
    try:
        return numerator / denominator
    except ZeroDivisionError:
        return 0.0


def wrap_text(text: str, width: int = 70) -> str:
    """
    Simple word-wrap helper used when writing recommendations to the
    plain-text report, so lines don't run indefinitely long.
    """
    import textwrap
    return "\n".join(textwrap.wrap(text, width=width))
