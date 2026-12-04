from movie_booking.booking_system import BookingSystem
from movie_booking.customer import Customer
from movie_booking.movie import Movie


def test_successful_booking():
    res = BookingSystem().book_ticket(Customer('John', 25), Movie('The Batman', 20), 2)
    assert res['success']


def test_underage_customer():
    res = BookingSystem().book_ticket(Customer('Tim', 10), Movie('The Batman', 20), 1)
    assert not res['success']


def test_age_13_is_allowed():
    res = BookingSystem().book_ticket(Customer('Maya', 13), Movie('Inside Out 2', 5), 1)
    assert res['success']


def test_zero_and_negative_quantity_rejected():
    movie = Movie('The Batman', 20)
    for qty in (0, -1):
        res = BookingSystem().book_ticket(Customer('John', 25), movie, qty)
        assert not res['success']
        assert res['message'] == 'Invalid ticket quantity'
    assert movie.available_seats == 20


def test_cannot_exceed_available_seats():
    movie = Movie('Dune', 5)
    res = BookingSystem().book_ticket(Customer('Sara', 30), movie, 6)
    assert not res['success']
    assert res['message'] == 'Not enough seats available'
    assert movie.available_seats == 5


def test_successful_booking_reduces_seats():
    movie = Movie('The Batman', 20)
    BookingSystem().book_ticket(Customer('John', 25), movie, 2)
    assert movie.available_seats == 18


def test_sold_out_movie_rejects_booking():
    movie = Movie('Interstellar', 0)
    res = BookingSystem().book_ticket(Customer('Ava', 22), movie, 1)
    assert not res['success']
    assert res['message'] == 'Movie sold out'
