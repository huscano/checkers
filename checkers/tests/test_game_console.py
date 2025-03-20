from checkers.src.GameConsole import GameConsole
from checkers.src.bitboard import Bitboard
import pytest
from unittest.mock import patch



def test_process_command_quit():
    console = GameConsole(10, False, None, False, "black")

    with pytest.raises(SystemExit):  # On s'attend à ce que la commande "q" quitte le programme
        console.process_command("q")

def test_process_command_help(capfd):
    console = GameConsole(10, False, None, False, "black")
    
    console.process_command("h")
    
    # Capture la sortie du terminal
    out, err = capfd.readouterr()
    assert "Help:" in out
    assert "q  - Quit the game" in out
    assert "h - Display this help message" in out
    assert "xx-xx - Play a move" in out
    assert"  s - Save the game" in out
    assert "history - Display the historical" in out
    assert "sh - Save the historical" in out
    assert "undo - Undo the last move" in out
    assert "redo - Redo the last move" in out
    assert "resign - Resign the game" in out
    assert "restart - Restart the game" in out
    assert "draw - Offer a draw" in out

def test_process_command_unknown(capfd):
    console = GameConsole(10, False, None, False, "black")
    
    console.process_command("xyz")  # Commande inconnue
    
    out, err = capfd.readouterr()
    assert "Unknown command: xyz" in out

def test_is_manoury_format():
    game_console = GameConsole(8,False,None,False,"white")

    assert game_console.is_manoury_format("12-34") == True
    assert game_console.is_manoury_format("1-34") == False
    assert game_console.is_manoury_format("ab-cd") == False
    assert game_console.is_manoury_format("12_34") == False

def test_process_command_move():
    console = GameConsole(10, False, None, False, "black")
    console.current_player = console.Player2
    console.process_command("20-25") #Simulate entering a move command

    assert Bitboard.is_empty(Bitboard.merge_bitboards(console.Board.black_pawns, console.Board.black_queens), 61)
    assert not Bitboard.is_empty(Bitboard.merge_bitboards(console.Board.black_pawns, console.Board.black_queens), 50)

@patch('builtins.input', side_effect=['test_save.txt', 'y'])
def test_process_command_save_with_history(mock_input):
    console = GameConsole(10, False, None, False, "black")
    with patch.object(console, 'save_game') as mock_save_game:
        console.process_command("s")
        mock_save_game.assert_called_once_with('test_save.txt', True)

@patch('builtins.input', side_effect=['test_save.txt', 'n'])
def test_process_command_save_without_history(mock_input):
    console = GameConsole(10, False, None, False, "black")
    with patch.object(console, 'save_game') as mock_save_game:
        console.process_command("s")
        mock_save_game.assert_called_once_with('test_save.txt', False)

@patch('builtins.input', side_effect=[])
def test_process_command_history(mock_input, capfd):
    console = GameConsole(10, False, None, False, "black")
    console.historical = ["1. W 12-16", "2. B 23-19"]
    console.process_command("history")
    
    out, err = capfd.readouterr()
    assert "Game History:" in out
    assert "1. W 12-16" in out
    assert "2. B 23-19" in out

@patch('builtins.input', side_effect=['test_history.txt'])
def test_process_command_save_historical(mock_input):
    console = GameConsole(10, False, None, False, "black")
    with patch.object(console, 'save_historical') as mock_save_historical:
        console.process_command("sh")
        mock_save_historical.assert_called_once_with('test_history.txt')

@patch('builtins.input', side_effect=['y'])
def test_process_command_undo_accept(mock_input):
    console = GameConsole(10, False, None, False, "black")
    console.undo_stack.append(console.save_state())  
    with patch.object(console, 'undo') as mock_undo:
        console.process_command("undo")
        mock_undo.assert_called_once()
        assert mock_input.call_count == 1

@patch('builtins.input', side_effect=['n'])
def test_process_command_undo_reject(mock_input):
    console = GameConsole(10, False, None, False, "black")
    console.undo_stack.append(console.save_state()) 
    with patch.object(console, 'undo') as mock_undo:
        console.process_command("undo")
        mock_undo.assert_not_called()
        assert mock_input.call_count == 1

@patch('builtins.input', side_effect=['y'])
def test_process_command_redo_accept(mock_input):
    console = GameConsole(10, False, None, False, "black")
    console.redo_stack.append(console.save_state()) 
    with patch.object(console, 'redo') as mock_redo:
        console.process_command("redo")
        mock_redo.assert_called_once()
        assert mock_input.call_count == 1

@patch('builtins.input', side_effect=['n'])
def test_process_command_redo_reject(mock_input):
    console = GameConsole(10, False, None, False, "black")
    console.redo_stack.append(console.save_state())  
    with patch.object(console, 'redo') as mock_redo:
        console.process_command("redo")
        mock_redo.assert_not_called()
        assert mock_input.call_count == 1

@patch('builtins.input', side_effect=[])
def test_process_command_resign(mock_input, capfd):
    console = GameConsole(10, False, None, False, "black")
    console.current_player.color = "black"
    with pytest.raises(SystemExit): 
        console.process_command("resign")
    out, err = capfd.readouterr()
    assert "Player black loses by resignation, the game is going to end" in out

@patch('builtins.input', side_effect=[])
def test_process_command_restart(mock_input, capfd):
    console = GameConsole(10, False, None, False, "black")
    console.current_player.color = "black"
    with patch.object(console.Board, 'reset_board') as mock_reset_board, \
         patch.object(console.Board, 'display_board') as mock_display_board:
        console.process_command("restart")
        mock_reset_board.assert_called_once()
        mock_display_board.assert_called_once()
    out, err = capfd.readouterr()
    assert "Player black loses by resignation, the game will restart" in out
    assert "--> Game restarted" in out

@patch('builtins.input', side_effect=['y'])
def test_process_command_draw_accept(mock_input, capfd):
    console = GameConsole(10, False, None, False, "black")
    console.current_player.color = "black"
    
    with pytest.raises(SystemExit): 
        console.process_command("draw")
    
    out, err = capfd.readouterr()
    assert "Player black offers a draw" in out
    assert "Draw accepted, the game is going to end" in out

@patch('builtins.input', side_effect=['n'])
def test_process_command_draw_reject(mock_input, capfd):
    console = GameConsole(10, False, None, False, "black")
    console.current_player.color = "black"
    
    console.process_command("draw") 
    
    out, err = capfd.readouterr()
    assert "Player black offers a draw" in out
    assert "Draw refused" in out

def test_check_end_game_no_more_pieces(capfd):
    console = GameConsole(10, False, None, False, "black")
    with patch.object(console, 'no_more_pieces', return_value=True):
        assert console.check_end_game() is True
        out, err = capfd.readouterr()
        assert "Player white Loose because he has no more pieces" in out

def test_check_end_game_no_more_moves(capfd):
    console = GameConsole(10, False, None, False, "black")
    with patch.object(console, 'no_more_moves', return_value=True):
        assert console.check_end_game() is True
        out, err = capfd.readouterr()
        assert "Player white Loose because he has no more moves possible" in out

def test_check_end_game_threefold_repetition(capfd):
    console = GameConsole(10, False, None, False, "black")
    with patch.object(console, 'threefold_repetition', return_value=True):
        assert console.check_end_game() is True
        out, err = capfd.readouterr()
        assert "Player white Loose by threefold repetition rule" in out

def test_check_end_game_twenty_five_move_rule(capfd):
    console = GameConsole(10, False, None, False, "black")
    with patch.object(console, 'twenty_five_move_rule', return_value=True):
        assert console.check_end_game() is True
        out, err = capfd.readouterr()
        assert "Draw by fifty-move rule" in out

def test_check_end_game_insufficient_material_rule_1(capfd):
    console = GameConsole(10, False, None, False, "black")
    with patch.object(console, 'insufficient_material_rule_1', return_value=True):
        assert console.check_end_game() is True
        out, err = capfd.readouterr()
        assert "Draw by insufficient material first rule" in out

def test_check_end_game_insufficient_material_rule_2(capfd):
    console = GameConsole(10, False, None, False, "black")
    with patch.object(console, 'insufficient_material_rule_2', return_value=True):
        assert console.check_end_game() is True
        out, err = capfd.readouterr()
        assert "Draw by insufficient material second rule" in out

def test_check_end_game_no_more_time_player1(capfd):
    console = GameConsole(10, True, None, False, "black")
    with patch.object(console, 'no_more_time', return_value=1):
        assert console.check_end_game() is True
        out, err = capfd.readouterr()
        assert "Player white Loose because the timer ended" in out

def test_check_end_game_no_more_time_player2(capfd):
    console = GameConsole(10, True, None, False, "black")
    with patch.object(console, 'no_more_time', return_value=2):
        assert console.check_end_game() is True
        out, err = capfd.readouterr()
        assert "Player black Loose because the timer ended" in out

def test_no_more_moves():
    console = GameConsole(10, False, None, False, "black")
    with patch.object(console.Board, 'all_valid_moves', return_value=[]):
        assert console.no_more_moves() is True

def test_no_more_pieces():
    console = GameConsole(10, False, None, False, "white")
    console.Board.white_pawns = 0
    console.Board.white_queens = 0
    assert console.no_more_pieces() is True

def test_threefold_repetition():
    console = GameConsole(10, False, None, False, "black")
    state = (0b0010, 0b0100, 0b1000, 0b0001) 
    console.Board.white_pawns = state[0]
    console.Board.white_queens = state[1]
    console.Board.black_pawns = state[2]
    console.Board.black_queens = state[3]
    console.threefold_repetition()  
    console.threefold_repetition()  
    result = console.threefold_repetition() 
    assert result is True  

def test_twenty_five_move_rule():
    console = GameConsole(10, False, None, False, "black")
    state = (0b0010, 0b0100, 0b1000, 0b0001)  
    for _ in range(26):  
        console.Board.white_pawns = state[0]
        console.Board.white_queens = state[1]
        console.Board.black_pawns = state[2]
        console.Board.black_queens = state[3]
        console.twenty_five_move_rule()
    result = console.twenty_five_move_rule()
    assert result is True  

def test_insufficient_material_rule_1():
    console = GameConsole(10, False, None, False, "white")
    console.Board.black_pawns = 0
    console.Board.black_queens = 1
    console.Board.white_pawns = 2
    console.Board.white_queens = 1
    console.count_insufficient_material_rule_1 = 16
    console.insufficient_material_rule_1()
    assert console.insufficient_material_rule_1() is True  

def test_insufficient_material_rule_2():
    console = GameConsole(10, False, None, False, "black")
    console.Board.black_pawns = 0
    console.Board.black_queens = 2
    console.Board.white_pawns = 0
    console.Board.white_queens = 1
    assert console.insufficient_material_rule_2() is True

def test_no_more_time_player1():
    console = GameConsole(10, True, None, False, "black")
    console.Player1.timer = 0
    console.Player2.timer = 10
    assert console.no_more_time() == 1

def test_no_more_time_player2():
    console = GameConsole(10, True, None, False, "black")
    console.Player1.timer = 10
    console.Player2.timer = 0
    assert console.no_more_time() == 2