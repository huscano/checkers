from checkers.src import Game
import pytest

@pytest.fixture
def game():
    return Game()