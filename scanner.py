#!/usr/bin/env python3
"""PrivaCoach entry point.

The implementation now lives in the ``habbitsentry`` package (see
``habbitsentry/__init__.py`` for the module map). This file is kept so the tool
can still be launched the original way:

    python scanner.py -o scan_results.json

``PrivaCoachScanner`` is re-exported for backward compatibility with any code
that did ``from scanner import PrivaCoachScanner``.
"""

from habbitsentry import PrivaCoachScanner  # noqa: F401  (re-exported)
from habbitsentry.cli import main

if __name__ == "__main__":
    main()
