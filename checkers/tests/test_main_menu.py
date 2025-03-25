import gi
from gi.repository import Gtk
from unittest.mock import patch, MagicMock
gi.require_version("Gtk", "3.0")

from checkers.src.MainMenu import MainMenu
from checkers.src.Config import Config
from checkers.src.GameGUI import GameGUI


def test_mainmenu_buttons_exist():
    """
    Test that all expected buttons exist in the main menu.
    """
    window = MainMenu()
    buttons = [child for child in window.get_children()[0].get_children()]
    labels = [btn.get_label() for btn in buttons]
    assert "New Game" in labels
    assert "Load Game" in labels
    assert "Help" in labels
    assert "Settings" in labels
    assert "Quit" in labels


@patch("checkers.src.MainMenu.GameGUI")  # Patch GameGUI to avoid launching a real game window
def test_on_new_game_clicked_creates_game(mock_game_gui):
    Config.size = 10
    Config.blitz = True
    Config.time = 15
    Config.ai_color = "W"

    window = MainMenu()
    window.on_new_game_clicked(widget=None) #simulate the 'New Game' button click

    # Assert: verify GameGUI is initialized with correct arguments and run is called
    mock_game_gui.assert_called_once_with(10, True, 15, True, "W")
    mock_game_gui.return_value.run.assert_called_once()


@patch("checkers.src.MainMenu.GUITools.load_game_from_file")
def test_on_load_game(mock_load_game_from_file):
    # Creates a mock GameGUI instance to be returned by GUITools.load_game_from_file
    mock_game_instance = MagicMock()
    mock_load_game_from_file.return_value = mock_game_instance

    window = MainMenu()
    window.on_load_game_clicked(widget=None)  # Simulate the 'Load Game' button click

    # Check that GUITools.load_game_from_file was called with the correct arguments
    mock_load_game_from_file.assert_called_once_with(window, GameGUI)

    # Check that the game instance returned by GUITools.load_game_from_file was run
    mock_game_instance.run.assert_called_once()
