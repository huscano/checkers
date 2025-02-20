import test
from checkers.src.Player import Player
import pytest

@pytest.fixture
def player():
    return Player("white", 30)

def test_player_forfeit_game(player):
    assert player.forfeit == False
    player.forfeit_game()
    assert player.forfeit == True

def test_initialise_player(player):
    assert player.color == "white"
    assert player.timer == 30
    assert player.forfeit == False
    assert player.running == False
    assert player.timer_thread == None

def test_start_timer(player):
    assert player.running == False
    player.start_timer()
    assert player.running == True
    assert player.timer_thread != None
    player.end_timer()