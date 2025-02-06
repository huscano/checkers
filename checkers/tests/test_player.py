from checkers.src.Player import Player
import pytest

@pytest.fixture
def player():
    return Player()