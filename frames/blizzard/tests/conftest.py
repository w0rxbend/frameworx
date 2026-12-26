"""Everything `blizzard check` prints, run once for the whole test session: it takes minutes."""

import pytest

from blizzard.checks import every_check


@pytest.fixture(scope="session")
def report() -> dict:
    return every_check()
