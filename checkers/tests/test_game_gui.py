from checkers.src.GameGUI import GameGUI
import pytest

@pytest.fixture
def game_gui():
    return GameGUI()