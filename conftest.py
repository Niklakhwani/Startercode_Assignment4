"""Fixtures for the acceptance tests.

Choose which Application Driver runs the scenarios:

    pytest tests/acceptance                 # in-process Python API (default)
    pytest tests/acceptance --driver=cli    # the installed movie-booking program
"""

import pytest

from drivers import DRIVERS


def pytest_addoption(parser):
    parser.addoption(
        "--driver",
        action="store",
        default="api",
        choices=sorted(DRIVERS),
        help="Application Driver used by acceptance tests (default: api)",
    )


@pytest.fixture
def booking(request):
    """A fresh Application Driver for each scenario."""
    return DRIVERS[request.config.getoption("--driver")]()
