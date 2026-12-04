"""Application Driver Layer for the Movie Ticket Booking System.

The acceptance tests (``tests/acceptance``) express *business intent* only:
"a movie has 20 available seats", "the customer books 2 tickets",
"the booking is rejected because the movie is sold out".

This module translates that intent into calls against the system under test.
It is the ONLY place that knows how the system is actually driven:

* which classes to construct (Movie, Customer, BookingSystem),
* what the raw result looks like (a dict with ``success``/``message``),
* which message text corresponds to which business rule.

Two interchangeable implementations share the same business-level interface:

* :class:`ApiBookingDriver` drives the Python API in-process (fast, default).
* :class:`CliBookingDriver` (``drivers/cli_driver.py``) drives the installed
  ``movie-booking`` command-line program as a black box.

Because the step definitions only talk to :class:`BookingDriver`, the same
scenarios run unchanged against either one (``pytest --driver=cli``).
If the implementation changes (new message text, a REST API, a GUI), only a
driver changes; the Given/When/Then scenarios stay the same.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from enum import Enum


class RejectionReason(Enum):
    """Business reasons a booking can be refused (one per business rule)."""

    UNDERAGE = "the customer is under the minimum age"           # Rule 1
    INVALID_QUANTITY = "the ticket quantity is invalid"          # Rule 2
    NOT_ENOUGH_SEATS = "there are not enough seats available"    # Rule 3
    SOLD_OUT = "the movie is sold out"                           # Rule 5


# Maps implementation-specific message text to business reasons.
# This mapping is deliberately kept out of the tests.
_MESSAGE_TO_REASON = {
    "Customer does not meet age requirement": RejectionReason.UNDERAGE,
    "Invalid ticket quantity": RejectionReason.INVALID_QUANTITY,
    "Not enough seats available": RejectionReason.NOT_ENOUGH_SEATS,
    "Movie sold out": RejectionReason.SOLD_OUT,
}


@dataclass(frozen=True)
class BookingOutcome:
    """Business-level view of one booking attempt."""

    succeeded: bool
    tickets_booked: int = 0
    reason: RejectionReason = None

    @classmethod
    def from_raw(cls, raw):
        """Translate the system's raw result dict into a BookingOutcome."""
        if raw.get("success"):
            return cls(succeeded=True, tickets_booked=raw.get("tickets", 0))
        message = raw.get("message", "")
        if message not in _MESSAGE_TO_REASON:
            raise AssertionError(f"Unrecognised rejection message: {message!r}")
        return cls(succeeded=False, reason=_MESSAGE_TO_REASON[message])


class BookingDriver(ABC):
    """Business-intent interface used by every acceptance step."""

    def __init__(self):
        self.movie_title = None
        self.last_outcome = None

    # ---- Given -----------------------------------------------------------
    @abstractmethod
    def a_movie_with_available_seats(self, title, seats):
        """Arrange a movie that currently has ``seats`` seats available."""

    @abstractmethod
    def a_customer_aged(self, name, age):
        """Arrange the customer who will make the next bookings."""

    # ---- When ------------------------------------------------------------
    @abstractmethod
    def _book(self, tickets):
        """Perform one booking; return the system's raw result dict."""

    def customer_books(self, tickets):
        """The current customer attempts to book ``tickets`` tickets."""
        self.last_outcome = BookingOutcome.from_raw(self._book(tickets))
        return self.last_outcome

    def the_movie_is_sold_out(self, title):
        """Arrange a movie whose seats have all been booked by other customers."""
        self.a_movie_with_available_seats(title, 2)
        self.a_customer_aged("Earlier Customer", 30)
        outcome = self.customer_books(2)
        if not outcome.succeeded or self.available_seats() != 0:
            raise AssertionError("Could not arrange a sold-out movie")
        self.last_outcome = None

    # ---- Then ------------------------------------------------------------
    @abstractmethod
    def available_seats(self):
        """Seats currently available for the arranged movie."""

    def booking_succeeded(self):
        return self.last_outcome is not None and self.last_outcome.succeeded

    def rejection_reason(self):
        return None if self.last_outcome is None else self.last_outcome.reason


class ApiBookingDriver(BookingDriver):
    """Drives the application through its Python API, in-process."""

    def __init__(self):
        super().__init__()
        # Imports live here so the tests never import application classes.
        from movie_booking.booking_system import BookingSystem

        self._system = BookingSystem()
        self._movie = None
        self._customer = None

    def a_movie_with_available_seats(self, title, seats):
        from movie_booking.movie import Movie

        self.movie_title = title
        self._movie = Movie(title, seats)

    def a_customer_aged(self, name, age):
        from movie_booking.customer import Customer

        self._customer = Customer(name, age)

    def _book(self, tickets):
        return self._system.book_ticket(self._customer, self._movie, tickets)

    def available_seats(self):
        return self._movie.available_seats
