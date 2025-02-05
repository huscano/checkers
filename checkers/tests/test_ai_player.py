from checkers.src.AIPlayer import AIPlayer
import pytest

@pytest.fixture
def ai_player():
    return AIPlayer()