"""CLI implementation of the Application Driver Layer.

Drives the *installed* ``movie-booking`` program as a black box through its
``book --json`` command, exactly as an end user would run it.

The program keeps no state between runs, so the driver tracks the movie's
remaining seat count (read back from each JSON result) and passes it to the
next invocation. This lets multi-step scenarios ("a movie that is sold out",
"two consecutive bookings") run end to end through the real executable.
"""

import json
import subprocess
import sys

from drivers.booking_driver import BookingDriver


class CliBookingDriver(BookingDriver):
    def __init__(self):
        super().__init__()
        self._seats = None
        self._customer = None

    def a_movie_with_available_seats(self, title, seats):
        self.movie_title = title
        self._seats = seats

    def a_customer_aged(self, name, age):
        self._customer = (name, age)

    def _book(self, tickets):
        name, age = self._customer
        cmd = [
            sys.executable, "-m", "movie_booking", "book",
            "--title", self.movie_title,
            "--seats", str(self._seats),
            "--customer", name,
            "--age", str(age),
            "--tickets", str(tickets),
            "--json",
        ]
        proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
        # Exit code 0 = accepted, 1 = rejected; anything else is a crash.
        if proc.returncode not in (0, 1):
            raise AssertionError(
                f"movie-booking crashed (exit {proc.returncode}):\n{proc.stderr}"
            )
        summary = json.loads(proc.stdout)
        self._seats = summary["available_seats"]
        return summary["results"][-1]

    def available_seats(self):
        return self._seats
