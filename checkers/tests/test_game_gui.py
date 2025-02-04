from checkers.src import GameGUI
import pytest

@pytest.fixture
def game_gui():
    return GameGUI()