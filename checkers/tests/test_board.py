from checkers.src import Board
import pytest

@pytest.fixture
def board():
    return Board()