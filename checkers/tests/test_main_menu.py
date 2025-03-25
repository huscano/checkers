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


@patch("checkers.src.MainMenu.Game.load_game")  # Patch the load_game method to control its return value
@patch("checkers.src.MainMenu.Gtk.FileChooserDialog")  # Patch the file chooser dialog to simulate user interaction
def test_on_load_game_clicked_loads_game(mock_file_chooser_dialog_class, mock_load_game):
    # Create a fake game instance returned by Game.load_game
    mock_game_instance = MagicMock()
    mock_load_game.return_value = mock_game_instance

    # Simulate the file chooser dialog behavior
    mock_dialog_instance = MagicMock()
    mock_dialog_instance.run.return_value = Gtk.ResponseType.OK  # Simulate clicking 'Open'
    mock_dialog_instance.get_filename.return_value = "saves/test_game.txt"  # Simulated selected file
    mock_file_chooser_dialog_class.return_value = mock_dialog_instance

    window = MainMenu()
    window.on_load_game_clicked(widget=None) #simulate the 'Load Game' button click

    mock_load_game.assert_called_once_with("saves/test_game.txt", GameGUI) #check that the game was loaded with the selected file and correct GUI class
    mock_game_instance.run.assert_called_once() #check that the loaded game's run method was called
    mock_dialog_instance.destroy.assert_called_once() #check that the dialog was destroyed
