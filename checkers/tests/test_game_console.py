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

def test_manoury_to_bit_position():
    game_console = GameConsole(10,False,None,False,"black")

    assert game_console.manoury_to_bit_position(1) == 98
    assert game_console.manoury_to_bit_position(50) == 1
    assert game_console.manoury_to_bit_position(0) is None
    assert game_console.manoury_to_bit_position(51) is None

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
