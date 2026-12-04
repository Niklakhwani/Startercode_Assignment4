"""Step definitions for tests/acceptance/features/movie_booking.feature.

Every step talks ONLY to the Application Driver (``booking`` fixture).
No step imports or constructs Movie, Customer or BookingSystem, and no step
inspects raw result dictionaries or message strings. That knowledge lives in
``drivers/``, which keeps these steps a pure statement of business intent.
"""

from pytest_bdd import given, parsers, scenarios, then, when

from drivers import RejectionReason

# Bind every scenario in the feature file to a pytest test.
scenarios("movie_booking.feature")


# ------------------------------------------------------------------- Given

@given(parsers.parse('a movie "{title}" has {seats:d} available seats'))
def movie_with_seats(booking, title, seats):
    booking.a_movie_with_available_seats(title, seats)


@given(parsers.parse('a movie "{title}" is sold out'))
def sold_out_movie(booking, title):
    booking.the_movie_is_sold_out(title)


@given(parsers.parse('a customer "{name}" is {age:d} years old'))
def customer_of_age(booking, name, age):
    booking.a_customer_aged(name, age)


# -------------------------------------------------------------------- When

@when(parsers.re(r"the customer books (?P<tickets>-?\d+) tickets?"))
def customer_books(booking, tickets):
    booking.customer_books(int(tickets))


# -------------------------------------------------------------------- Then

@then("the booking is successful")
def booking_successful(booking):
    assert booking.booking_succeeded(), (
        "Expected the booking to succeed but it was rejected: "
        f"{booking.rejection_reason()}"
    )


@then(parsers.parse("the booking is rejected because {reason}"))
def booking_rejected(booking, reason):
    expected = RejectionReason(reason)
    assert not booking.booking_succeeded(), "Expected a rejection but it succeeded"
    assert booking.rejection_reason() == expected, (
        f"Expected rejection because {expected.value}, got {booking.rejection_reason()}"
    )


@then(parsers.parse("{seats:d} seats remain available"))
def seats_remaining(booking, seats):
    assert booking.available_seats() == seats
