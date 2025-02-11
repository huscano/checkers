from checkers.src.GameConsole import GameConsole
import pytest
from unittest.mock import patch

@pytest.fixture
def game_console():
    return GameConsole()



###############################     F25     ############################################

def test_quit_command():
    with patch('builtins.input', side_effect=['q']), patch('builtins.print') as mock_print:
        with pytest.raises(SystemExit):
            GameConsole()
        mock_print.assert_any_call("Exiting the game.")

def test_help_command():
    with patch('builtins.input', side_effect=['h', 'q']), patch('builtins.print') as mock_print:
        with pytest.raises(SystemExit):
            GameConsole()
        mock_print.assert_any_call("Help:")
        mock_print.assert_any_call("  q  - Quit the game")
        mock_print.assert_any_call("  h - Display this help message")

def test_unknown_command():
    with patch('builtins.input', side_effect=['unknown', 'q']), patch('builtins.print') as mock_print:
        with pytest.raises(SystemExit):
            GameConsole()
        mock_print.assert_any_call("Unknown command: unknown")

def test_valid_move():
    with patch('builtins.input', side_effect=['12-34', 'q']), patch('builtins.print') as mock_print, patch.object(GameConsole, 'make_move') as mock_make_move:
        with pytest.raises(SystemExit):
            GameConsole()
        mock_make_move.assert_called_with(GameConsole, GameConsole().currentplayer.color, 12, 34)
        mock_print.assert_any_call("Coup joué : 12 -> 34")

def test_invalid_move_format():
    with patch('builtins.input', side_effect=['12--34', 'q']), patch('builtins.print') as mock_print:
        with pytest.raises(SystemExit):
            GameConsole()
        mock_print.assert_any_call("Unknown command: 12--34")

def test_non_numeric_move():
    with patch('builtins.input', side_effect=['ab-cd', 'q']), patch('builtins.print') as mock_print:
        with pytest.raises(SystemExit):
            GameConsole()
        mock_print.assert_any_call("Unknown command: ab-cd")



########################################################################################