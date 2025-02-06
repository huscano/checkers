#from checkers.src.GameConsole import GameConsole
#import pytest
#from unittest.mock import patch
#
#@pytest.fixture
#def game_console():
#    return GameConsole()
#


###############################     F25     ############################################

#def test_quit_command():
#    with patch('builtins.input', side_effect=['q']), patch('builtins.print') as mock_print:
#        with pytest.raises(SystemExit):
#            GameConsole()
#
#        mock_print.assert_any_call("Exiting the game.")
#
#def test_help_command():
#    with patch('builtins.input', side_effect=['h']), patch('builtins.print') as mock_print:
#        with pytest.raises(SystemExit):
#            GameConsole()
#
#        mock_print.assert_any_call("Help:")
#        mock_print.assert_any_call("  q  - Quit the game")
#        mock_print.assert_any_call("  h - Display this help message")
#
#def test_unknown_command():
#    """Test that an unknown command is handled correctly"""
#    with patch('builtins.input', side_effect=['unknown', 'q']), patch('builtins.print') as mock_print:
#        with pytest.raises(SystemExit):
#            GameConsole()
#
#        mock_print.assert_any_call("Unknown command: unknown")



###############################     F38     ############################################

#def test_resign_command():
#    with patch('builtins.input', side_effect=['r']), patch('builtins.print') as mock_print:
#        with pytest.raises(SystemExit):
#            GameConsole()
#
#        mock_print.assert_any_call("Game Over, Opponent Has Won !!")
#