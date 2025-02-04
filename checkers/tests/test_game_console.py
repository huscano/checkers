from checkers.src import GameConsole
import pytest

@pytest.fixture
def game_console():
    return GameConsole()