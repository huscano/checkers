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

def test_print_timer(player, capsys):
    player.print_timer()
    captured = capsys.readouterr()
    assert f"Time remaining for {player.color}: 30 minutes 0 seconds" in captured.out

def timer_to_0(player):
    player.timer = 0
    player.start_timer()
    player.end_timer()
    assert player.forfeit == True

def test_on_time_up_callback(player):
    def mock_callback(p):
        p.callback_called = True  

    player.set_on_time_up_callback(mock_callback)
    player.callback_called = False 
    player.timer = 0  
    player.start_timer()
    player.end_timer()
    
    assert player.callback_called == True 
