# Acceptance Scenarios

The executable acceptance scenarios now live in
[`features/movie_booking.feature`](features/movie_booking.feature) (Gherkin,
Given/When/Then) and are automated by
[`test_movie_booking.py`](test_movie_booking.py) using `pytest-bdd`.

| # | Scenario | Type | Business rule(s) |
|---|----------|------|------------------|
| 1 | Successful booking reduces the available seats | Success | 4 |
| 2 | A customer who is exactly 13 years old can book | Success | 1 (boundary) |
| 3 | Booking every remaining seat sells out the movie | Success | 3 (boundary), 4 |
| 4 | Consecutive bookings keep reducing the available seats | Success | 4 |
| 5 | Customer under 13 cannot book tickets | Failure | 1 |
| 6 | Ticket quantity must be greater than zero (0 and -3) | Failure | 2 |
| 7 | Customer cannot book more tickets than the available seats | Failure | 3 |
| 8 | A sold-out movie cannot accept additional bookings | Failure | 5 |

Run them with:

```bash
pytest tests/acceptance -v                 # through the Python API driver
pytest tests/acceptance -v --driver=cli    # through the installed movie-booking CLI
```
