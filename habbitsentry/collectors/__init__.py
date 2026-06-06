"""Feature extractors -- one module per behavioural domain.

Each collector is a pure-ish function taking a ``SystemContext`` and returning
a plain dict of aggregate metrics. Collectors never score and never persist
raw identifiers; they only read the host transiently and may append to
``ctx.uncollected_checks``.
"""

from habbitsentry.collectors.os_posture import extract_os_posture
from habbitsentry.collectors.browser import extract_browser_metrics
from habbitsentry.collectors.files import extract_file_organization
from habbitsentry.collectors.passwords import (
    detect_password_managers,
    extract_password_indicators,
)

__all__ = [
    "extract_os_posture",
    "extract_browser_metrics",
    "extract_file_organization",
    "detect_password_managers",
    "extract_password_indicators",
]
