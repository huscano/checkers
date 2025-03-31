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
    assert "  q  - Quit the game" in out
    assert "  h  - Display this help message" in out
    assert "  xx-xx - Play a move" in out
    assert "  s  - Save the game" in out
    assert "  history - Display the historical" in out
    assert "  sh - Save the historical" in out
    assert "  undo - Undo the last move" in out
    assert "  redo - Redo the last move" in out
    assert "  resign - Resign the game" in out
    assert "  restart - Restart the game" in out
    assert "  draw - Offer a draw" in out
    assert "  legal_moves - Display the legal moves" in out
    assert "  replay - Replay an old game" in out
    assert "  next - Next move in replay mode" in out
    assert "  previous - Previous move in replay mode" in out
    assert "  restartfrom - Restart the game from the current position in replay mode" in out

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

@patch('builtins.input', side_effect=[])
def test_process_command_legal_moves(mock_input, capfd):
    console = GameConsole(10, False, None, False, "black")
    console.process_command("legal_moves")
    
    out, err = capfd.readouterr()
    assert "Legal moves:" in out
    assert "[[34, 30], [33, 29], [32, 28], [31, 27], [35, 30], [34, 29], [33, 28], [32, 27], [31, 26]]" in out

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
    assert "Game restarted" in out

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

@patch('builtins.input', side_effect=['test_historical.txt'])
def test_process_command_replay_success(mock_input, capfd):
    console = GameConsole(10, False, None, False, "black")
    with patch.object(console, 'load_historical', return_value=True) as mock_load_historical, \
         patch.object(console.Board, 'reset_board') as mock_reset_board, \
         patch.object(console.Board, 'display_board') as mock_display_board:
        console.process_command("replay")
        mock_load_historical.assert_called_once_with('test_historical.txt')
        mock_reset_board.assert_called_once()
        mock_display_board.assert_called_once()
    out, err = capfd.readouterr()
    assert "You are going to replay an old game" in out
    assert "Historical file loaded successfully." in out

@patch('builtins.input', side_effect=['test_historical.txt'])
def test_process_command_replay_failure(mock_input, capfd):
    console = GameConsole(10, False, None, False, "black")
    with patch.object(console, 'load_historical', return_value=False) as mock_load_historical:
        console.process_command("replay")
        mock_load_historical.assert_called_once_with('test_historical.txt')
    out, err = capfd.readouterr()
    assert "You are going to replay an old game" in out
    assert "Failed to load historical file." in out

def test_process_command_next_in_replaymode(capfd):
    console = GameConsole(10, False, None, False, "black")
    console.replaymode = True
    with patch.object(console, 'next') as mock_next:
        console.process_command("next")
        mock_next.assert_called_once()

def test_process_command_previous_in_replaymode(capfd):
    console = GameConsole(10, False, None, False, "black")
    console.replaymode = True
    with patch.object(console, 'previous') as mock_previous:
        console.process_command("previous")
        mock_previous.assert_called_once()

def test_process_command_restartfrom_in_replaymode(capfd):
    console = GameConsole(10, False, None, False, "black")
    console.replaymode = True
    with patch.object(console.Board, 'display_board') as mock_display_board:
        console.process_command("restartfrom")
        assert not console.replaymode
        assert len(console.redo_stack) == 0
        assert len(console.undo_stack) == 0
        mock_display_board.assert_called_once()
    out, err = capfd.readouterr()
    assert "The game is restarting from this position" in out