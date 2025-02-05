from checkers.src.Board import Board
import pytest

@pytest.fixture
def board():
    return Board()