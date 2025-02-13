from checkers.src.GameConsole import GameConsole
import pytest
from unittest.mock import patch, MagicMock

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

def test_is_manoury_format_valid():
    game = GameConsole()
    assert game.is_manoury_format("12-34") is True
    assert game.is_manoury_format("01-45") is True

def test_is_manoury_format_invalid():
    game = GameConsole()
    assert game.is_manoury_format("123-45") is False
    assert game.is_manoury_format("a2-b3") is False
    assert game.is_manoury_format("12-3") is False
    assert game.is_manoury_format("12_34") is False
    assert game.is_manoury_format("12-xx") is False

def test_valid_move():
    game = GameConsole()
    game.make_move = MagicMock() 
    with patch('builtins.input', side_effect=['12-34', 'q']), patch('builtins.print') as mock_print:
        with pytest.raises(SystemExit):
            game.run()
        game.make_move.assert_called_once()
        mock_print.assert_any_call("Coup joué : %d -> %d", (12, 34))

def test_invalid_move_format():
    game = GameConsole()
    game.make_move = MagicMock()
    with patch('builtins.input', side_effect=['invalid', 'q']), patch('builtins.print') as mock_print:
        with pytest.raises(SystemExit):
            game.run()
        game.make_move.assert_not_called()
        mock_print.assert_any_call("Unknown command: invalid")



########################################################################################