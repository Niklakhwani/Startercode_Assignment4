"""Command-line entry point for the Movie Ticket Booking System.

Installed as the ``movie-booking`` console script (see ``pyproject.toml``)
and also runnable with ``python -m movie_booking``.

Examples::

    movie-booking --version
    movie-booking demo
    movie-booking book --title "Dune" --seats 20 --customer Alice --age 25 --tickets 2
    movie-booking book --title "Dune" --seats 5 --customer Bob --age 30 \
        --tickets 3 --tickets 3 --json
"""

import argparse
import json
import sys

from movie_booking import __version__
from movie_booking.booking_system import BookingSystem
from movie_booking.customer import Customer
from movie_booking.movie import Movie


def _run_bookings(title, seats, customer_name, age, ticket_requests):
    """Run one or more sequential bookings against a single movie."""
    movie = Movie(title, seats)
    customer = Customer(customer_name, age)
    system = BookingSystem()
    results = [system.book_ticket(customer, movie, count) for count in ticket_requests]
    return {
        "movie": movie.title,
        "customer": customer.name,
        "age": customer.age,
        "results": results,
        "available_seats": movie.available_seats,
    }


def _print_human(summary):
    print(f"Movie: {summary['movie']}")
    print(f"Customer: {summary['customer']} (age {summary['age']})")
    for i, result in enumerate(summary["results"], start=1):
        status = "OK  " if result["success"] else "FAIL"
        print(f"  Booking {i}: [{status}] {result['message']}")
    print(f"Seats remaining: {summary['available_seats']}")


def _demo():
    print(f"Movie Ticket Booking System v{__version__}")
    print("-" * 40)
    scenarios = [
        ("The Batman", 20, "John", 25, [2]),
        ("The Batman", 20, "Tim", 10, [1]),
        ("Dune", 3, "Sara", 30, [3, 1]),
    ]
    for title, seats, name, age, requests in scenarios:
        _print_human(_run_bookings(title, seats, name, age, requests))
        print("-" * 40)


def build_parser():
    parser = argparse.ArgumentParser(
        prog="movie-booking",
        description="Movie Ticket Booking System",
    )
    parser.add_argument(
        "--version", action="version", version=f"%(prog)s {__version__}"
    )
    sub = parser.add_subparsers(dest="command")

    sub.add_parser("demo", help="run a short demonstration (default)")

    book = sub.add_parser("book", help="book tickets for a movie")
    book.add_argument("--title", required=True, help="movie title")
    book.add_argument("--seats", required=True, type=int, help="seats available")
    book.add_argument("--customer", default="Customer", help="customer name")
    book.add_argument("--age", required=True, type=int, help="customer age in years")
    book.add_argument(
        "--tickets",
        required=True,
        type=int,
        action="append",
        help="tickets to book; repeat to make several bookings in sequence",
    )
    book.add_argument("--json", action="store_true", help="print the result as JSON")
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)

    if args.command in (None, "demo"):
        _demo()
        return 0

    summary = _run_bookings(
        args.title, args.seats, args.customer, args.age, args.tickets
    )
    if args.json:
        print(json.dumps(summary))
    else:
        _print_human(summary)
    return 0 if all(r["success"] for r in summary["results"]) else 1


if __name__ == "__main__":
    sys.exit(main())
