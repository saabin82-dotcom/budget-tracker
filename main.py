"""Entry point: starts the Budget Tracker web app.

Run this file (green Run button in PyCharm, or ``python main.py``)
instead of running a file inside ``budget/`` directly.
It does the same as typing ``streamlit run app.py`` in the terminal.
"""

import sys
from pathlib import Path

from streamlit.web import cli


def main() -> None:
    """Launch Streamlit with app.py, which lives next to this file."""
    app = Path(__file__).parent / "app.py"
    sys.argv = ["streamlit", "run", str(app)]
    sys.exit(cli.main())


if __name__ == "__main__":
    main()
