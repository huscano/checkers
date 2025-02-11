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


def test_valid_manoury_move():
    """Test a valid move in Manoury notation"""
    with patch('builtins.input', side_effect=['12-34', 'q']), patch('builtins.print') as mock_print:
        with pytest.raises(SystemExit):
            GameConsole()

        mock_print.assert_any_call("Coup joué")


def test_invalid_manoury_move():
    """Test an invalid move format"""
    with patch('builtins.input', side_effect=['12-XYZ', 'q']), patch('builtins.print') as mock_print:
        with pytest.raises(SystemExit):
            GameConsole()

        mock_print.assert_any_call("Unknown command: 12-XYZ")


def test_multiple_commands():
    """Test multiple commands in sequence"""
    with patch('builtins.input', side_effect=['h', '12-34', 'unknown', 'q']), patch('builtins.print') as mock_print:
        with pytest.raises(SystemExit):
            GameConsole()

        mock_print.assert_any_call("Help:")
        mock_print.assert_any_call("Coup joué")
        mock_print.assert_any_call("Unknown command: unknown")



########################################################################################