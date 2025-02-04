from checkers.src import Player
import pytest

@pytest.fixture
def player():
    return Player()