# Movie Ticket Booking System

CSCN73010 – Software Quality III: Build and Release, Assignment 4.

**Student:** Nikhil Lakhwani (9026474)

A small movie ticket booking application packaged as a distributable Python
package (`pyproject.toml`, sdist and wheel) and verified with automated
Given/When/Then acceptance tests that run through an Application Driver Layer.

## Business rules

1. Customers must be at least 13 years old to book tickets.
2. Ticket quantity must be greater than zero.
3. Customers cannot book more tickets than available seats.
4. Successful bookings reduce the available seat count.
5. Sold-out movies cannot accept additional bookings.

## Project layout

```
pyproject.toml                  packaging configuration (PEP 517/518/621)
LICENSE                         MIT licence (bundled into the distributions)
src/movie_booking/              the application package
    movie.py, customer.py, booking_system.py
    cli.py                      `movie-booking` console entry point
    __main__.py                 enables `python -m movie_booking`
drivers/                        Application Driver Layer (test support only)
    booking_driver.py           BookingDriver interface + ApiBookingDriver
    cli_driver.py               CliBookingDriver (drives the installed CLI)
tests/unit/                     unit tests
tests/acceptance/
    features/movie_booking.feature   Given/When/Then scenarios (Gherkin)
    test_movie_booking.py            pytest-bdd step definitions
conftest.py                     `booking` driver fixture and --driver option
```

`drivers/` and `tests/` are intentionally **not** shipped in the wheel: only
the `movie_booking` package is installed for end users.

## Packaging

### 1. Build the distributions

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
python -m pip install --upgrade pip build
python -m build                    # builds sdist and wheel into dist/
```

Output:

```
dist/movie_booking_system-1.0.0.tar.gz          # Source Distribution
dist/movie_booking_system-1.0.0-py3-none-any.whl  # Wheel Distribution
```

Optional checks:

```bash
python -m pip install twine && python -m twine check dist/*
tar -tzf dist/movie_booking_system-1.0.0.tar.gz
python -m zipfile -l dist/movie_booking_system-1.0.0-py3-none-any.whl
```

### 2. Install into a clean virtual environment

```bash
deactivate                                      # leave the build venv
python -m venv clean-env
source clean-env/bin/activate                   # Windows: clean-env\Scripts\activate
python -m pip install dist/movie_booking_system-1.0.0-py3-none-any.whl
python -m pip show movie-booking-system
```

(The sdist installs the same way: `pip install dist/movie_booking_system-1.0.0.tar.gz`.)

### 3. Run the installed application

```bash
movie-booking --version
movie-booking demo
movie-booking book --title "The Batman" --seats 20 --customer John --age 25 --tickets 2
movie-booking book --title "The Batman" --seats 20 --customer Tim --age 10 --tickets 1
python -m movie_booking demo
```

Exit code is `0` when every booking succeeds and `1` when a booking is rejected.

## Testing

```bash
python -m pip install -e ".[test]"     # editable install + pytest, pytest-bdd
pytest -v                               # unit + acceptance tests (API driver)
pytest tests/acceptance -v --driver=cli # acceptance tests through the installed CLI
pytest -m success -v                    # only success scenarios
pytest -m failure -v                    # only failure scenarios
```

## Repository

GitHub: <https://github.com/Niklakhwani/Startercode_Assignment4>
