"""Allow ``python -m movie_booking``."""

import sys

from movie_booking.cli import main

sys.exit(main())
