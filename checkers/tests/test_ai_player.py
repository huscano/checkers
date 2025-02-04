from checkers.src import AIPlayer
import pytest

@pytest.fixture
def ai_player():
    return AIPlayer()