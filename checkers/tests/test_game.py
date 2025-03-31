from unittest.mock import patch, mock_open
from checkers.src.Game import Game, AIPlayer, Player

import pytest

@pytest.fixture
def game():
    return Game(8, False, None, False, None)

def test_initialize_game(game): 
    assert game.game_state["historical"] == [] 

    for key, value in game.game_state.items(): 
        if key != "historical":
            assert value is None 

def test_add_game_state(game):
    game.add_game_state(cur_player=1,
                        bitboard_white_pawn="0xAA55AA0000000000",
                        bitboard_black_pawn="0x00000000000000AA55AA",
                        bitboard_white_queen="0x0000000000000000",
                        bitboard_black_queen="0x0000000000000000",
                        historical =[])
    
    assert game.game_state["current_player"] == 1
    assert game.game_state["time_J1"] == None
    assert game.game_state["time_J2"] == None
    assert game.game_state["bitboard_white_pawn"] == "0xAA55AA0000000000"
    assert game.game_state["bitboard_black_pawn"] == "0x00000000000000AA55AA"
    assert game.game_state["bitboard_white_queen"] == "0x0000000000000000"
    assert game.game_state["bitboard_black_queen"] == "0x0000000000000000"
    assert game.game_state["historical"] == []

@pytest.fixture
def game_ai_white():
    return Game(8, False, None, True, "W")

@pytest.fixture
def game_ai_black():
    return Game(8, False, None, True, "B")

@pytest.fixture
def game_ai_any():
    return Game(8, False, None, True, "A")

@pytest.fixture
def game_blitz():
    return Game(8, True, 5, False, None)

def test_initialize_ai_player_white(game_ai_white):
    assert isinstance(game_ai_white.Player1, AIPlayer)
    assert isinstance(game_ai_white.Player2, Player)
    assert game_ai_white.Player1.color == "white"
    assert game_ai_white.Player2.color == "black"

def test_initialize_ai_player_black(game_ai_black):
    assert isinstance(game_ai_black.Player1, Player)
    assert isinstance(game_ai_black.Player2, AIPlayer)
    assert game_ai_black.Player1.color == "white"
    assert game_ai_black.Player2.color == "black"

def test_initialize_ai_player_any(game_ai_any):
    assert isinstance(game_ai_any.Player1, Player)
    assert isinstance(game_ai_any.Player2, AIPlayer)
    assert game_ai_any.Player1.color == "white"
    assert game_ai_any.Player2.color == "black"

def test_print_game_state(game_blitz):
    game_blitz.print_game_state()
    assert True

def test_save_state(game):
    state = game.save_state()
    assert state["current_player"] == game.current_player
    assert state["Board"].size == game.Board.size
    assert state["historical"] == game.historical
    assert state["game_state"] == game.game_state

def test_restore_state(game):
    state = game.save_state()
    game.current_player = game.Player2
    game.restore_state(state)
    assert game.current_player == state["current_player"]
    assert game.Board.size == state["Board"].size
    assert game.historical == state["historical"]
    assert game.game_state == state["game_state"]

def test_undo(game):
    initial_state = game.save_state()
    game.undo_stack.append(initial_state)
    game.current_player = game.Player2
    game.undo()
    assert game.current_player == initial_state["current_player"]
    assert game.Board.size == initial_state["Board"].size
    assert game.historical == initial_state["historical"]
    assert game.game_state == initial_state["game_state"]

def test_redo(game):
    initial_state = game.save_state()
    game.undo_stack.append(initial_state)
    game.current_player = game.Player2
    game.undo()
    game.redo_stack.append(game.save_state())
    game.redo()
    assert game.current_player == initial_state["current_player"]
    assert game.Board.size == initial_state["Board"].size
    assert game.historical == initial_state["historical"]
    assert game.game_state == initial_state["game_state"]

def test_redo_stack(game):
    initial_state = game.save_state()
    game.undo_stack.append(initial_state)
    game.player_move(12, 16)
    game.undo()
    assert len(game.redo_stack) == 1
    game.redo()
    assert len(game.redo_stack) == 0

def test_undo_stack(game):
    initial_state = game.save_state()
    game.undo_stack.append(initial_state)
    assert len(game.undo_stack) == 1
    game.player_move(17, 24)
    assert len(game.undo_stack) == 2
    game.undo()
    assert len(game.undo_stack) == 1

def test_check_end_game_no_more_pieces(capfd):
    game = Game(10, False, None, False, "black")
    with patch.object(game, 'no_more_pieces', return_value=True):
        assert game.check_end_game() == "black"

def test_check_end_game_no_more_moves(capfd):
    game = Game(10, False, None, False, "black")
    with patch.object(game, 'no_more_moves', return_value=True):
        assert game.check_end_game() == "black"

def test_check_end_game_threefold_repetition(capfd):
    game = Game(10, False, None, False, "black")
    with patch.object(game, 'threefold_repetition', return_value=True):
        assert game.check_end_game() == "draw"

def test_check_end_game_twenty_five_move_rule(capfd):
    game = Game(10, False, None, False, "black")
    with patch.object(game, 'twenty_five_move_rule', return_value=True):
        assert game.check_end_game() == "draw"

def test_check_end_game_insufficient_material_rule_1(capfd):
    game = Game(10, False, None, False, "black")
    with patch.object(game, 'insufficient_material_rule_1', return_value=True):
        assert game.check_end_game() == "draw"

def test_check_end_game_insufficient_material_rule_2(capfd):
    game = Game(10, False, None, False, "black")
    with patch.object(game, 'insufficient_material_rule_2', return_value=True):
        assert game.check_end_game() == "draw"

def test_check_end_game_no_more_time_player1(capfd):
    game = Game(10, True, None, False, "black")
    with patch.object(game, 'no_more_time', return_value=1):
        assert game.check_end_game() == "white"

def test_check_end_game_no_more_time_player2(capfd):
    game = Game(10, True, None, False, "black")
    with patch.object(game, 'no_more_time', return_value=2):
        assert game.check_end_game() == "black"


def test_no_more_moves():
    game = Game(10, False, None, False, "black")
    with patch.object(game.Board, 'legal_moves', return_value=[]):
        assert game.no_more_moves() is True

def test_no_more_pieces():
    game = Game(10, False, None, False, "white")
    game.Board.white_pawns = 0
    game.Board.white_queens = 0
    assert game.no_more_pieces() is True

def test_threefold_repetition():
    game = Game(10, False, None, False, "black")
    state = (0b0010, 0b0100, 0b1000, 0b0001) 
    game.Board.white_pawns = state[0]
    game.Board.white_queens = state[1]
    game.Board.black_pawns = state[2]
    game.Board.black_queens = state[3]
    game.threefold_repetition()  
    game.threefold_repetition()  
    result = game.threefold_repetition() 
    assert result is True  

def test_twenty_five_move_rule():
    game = Game(10, False, None, False, "black")
    state = (0b0010, 0b0100, 0b1000, 0b0001)  
    for _ in range(26):  
        game.Board.white_pawns = state[0]
        game.Board.white_queens = state[1]
        game.Board.black_pawns = state[2]
        game.Board.black_queens = state[3]
        game.twenty_five_move_rule()
    result = game.twenty_five_move_rule()
    assert result is True  

def test_insufficient_material_rule_1():
    game = Game(10, False, None, False, "white")
    game.Board.black_pawns = 0
    game.Board.black_queens = 1
    game.Board.white_pawns = 2
    game.Board.white_queens = 1
    game.count_insufficient_material_rule_1 = 16
    game.insufficient_material_rule_1()
    assert game.insufficient_material_rule_1() is True  

def test_insufficient_material_rule_2():
    game = Game(10, False, None, False, "black")
    game.Board.black_pawns = 0
    game.Board.black_queens = 2
    game.Board.white_pawns = 0
    game.Board.white_queens = 1
    assert game.insufficient_material_rule_2() is True

def test_no_more_time_player1():
    game = Game(10, True, None, False, "black")
    game.Player1.timer = 0
    game.Player2.timer = 10
    assert game.no_more_time() == 1

def test_no_more_time_player2():
    game = Game(10, True, None, False, "black")
    game.Player1.timer = 10
    game.Player2.timer = 0
    assert game.no_more_time() == 2

def test_load_historical_file_not_exist(game_ai_white, capfd):
    with patch("builtins.open", mock_open()), \
         patch("os.path.exists", return_value=False):
        
        result = game_ai_white.load_historical("nonexistent_file")

    assert result is False

    out, _ = capfd.readouterr()
    assert "Error: File saves/nonexistent_file.txt does not exist." in out


def test_load_historical_empty_file(game_ai_white):
    with patch("builtins.open", mock_open(read_data="")), \
         patch("os.path.exists", return_value=True):
        
        result = game_ai_white.load_historical("empty_file")

    assert result is True
    assert game_ai_white.historical == []
    assert len(game_ai_white.game_states) == 1  


def test_load_historical_success(game_ai_white):
    mock_data = """# Historical game
1. W 11-15 B 24-20
2. W 15-19 B 27-24
3. W 19-23 B 31-27
"""
    with patch("builtins.open", mock_open(read_data=mock_data)), \
         patch("os.path.exists", return_value=True):
        
        result = game_ai_white.load_historical("test_game")
    
    assert result is True
    assert len(game_ai_white.game_states) > 1
    assert game_ai_white.current_historical_position == 0  

def test_previous_move(game_ai_white):
    game_ai_white.game_states = ["state1", "state2", "state3"]
    game_ai_white.current_historical_position = 2
    
    with patch.object(game_ai_white, "restore_state") as mock_restore, \
         patch.object(game_ai_white.Board, "display_board") as mock_display:
        
        game_ai_white.previous()
    
    assert game_ai_white.current_historical_position == 1
    mock_restore.assert_called_with("state2")
    mock_display.assert_called_once()

def test_previous_at_start(game_ai_white, capfd):
    game_ai_white.game_states = ["state1", "state2"]
    game_ai_white.current_historical_position = 0
    game_ai_white.previous()
    out, _ = capfd.readouterr()
    assert "Already at the first move." in out

def test_next_move(game_ai_white):
    game_ai_white.game_states = ["state1", "state2", "state3"]
    game_ai_white.current_historical_position = 0
    
    with patch.object(game_ai_white, "restore_state") as mock_restore, \
         patch.object(game_ai_white.Board, "display_board") as mock_display:
        
        game_ai_white.next()
    
    assert game_ai_white.current_historical_position == 1
    mock_restore.assert_called_with("state2")
    mock_display.assert_called_once()

def test_next_at_end(game_ai_white, capfd):
    game_ai_white.game_states = ["state1", "state2"]
    game_ai_white.current_historical_position = 1
    game_ai_white.next()
    out, _ = capfd.readouterr()
    assert "Already at the last move." in out