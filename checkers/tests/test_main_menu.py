import gi
from gi.repository import Gtk
from unittest.mock import patch, MagicMock

gi.require_version("Gtk", "3.0")

from checkers.src.MainMenu import MainMenu
from checkers.src.Config import Config
from checkers.src.GameGUI import GameGUI
from checkers.src.GUITools import GUITools


def test_mainmenu_buttons_exist():
    """
    Test that all expected buttons exist in the main menu.
    """
    window = MainMenu()
    main_box = window.get_children()[0]  # Get the main box
    buttons = [child for child in main_box.get_children() if isinstance(child, Gtk.Button)]
    labels = [
        Gtk.Label.get_text(btn.get_children()[0])  # Extract plain text from the label
        for btn in buttons
    ]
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


@patch("checkers.src.MainMenu.Gtk.MessageDialog")
def test_on_help_clicked_shows_help(mock_message_dialog):
    window = MainMenu()
    window.on_help_clicked(widget=None)  # Simulate the 'Help' button click

    # Check that Gtk.MessageDialog was instantiated correctly
    mock_message_dialog.assert_called_once_with(
        transient_for=window,
        flags=0,
        message_type=Gtk.MessageType.INFO,
        buttons=Gtk.ButtonsType.CLOSE,
        text="Help",
    )

    # Check that the secondary text was set correctly
    instance = mock_message_dialog.return_value
    instance.format_secondary_text.assert_called_once_with(
        "How to play Checkers:\n\n"
        "1. Click on a square to select a piece.\n"
        "2. Click on the square where you want to move the piece.\n"
        "3. To capture an opponent's piece, jump over it to an empty square.\n"
        "4. The game ends when one player has no pieces left or cannot make a move etc..\n"
        "5. Queens can move and capture in both directions.\n"
        "6. You can find the official rules at the link below.\n"
    )

    # Check that the dialog was run and destroyed
    instance.run.assert_called_once()
    instance.destroy.assert_called_once()

    @patch("src.GUITools.Gtk.Dialog.run", return_value=Gtk.ResponseType.OK)
    @patch("src.GUITools.Gtk.ComboBoxText.get_active_text")
    def test_settings_game(self, mock_get_active_text, mock_dialog_run):
        # Mock the return values for the combo boxes
        mock_get_active_text.side_effect = ["8", "True", "20", "W"]

        # Create a mock parent window
        parent_window = MagicMock()

        # Call the settings_game function
        GUITools.settings_game(parent_window)

        # Check if the Config values were updated correctly
        self.assertEqual(Config.size, 8)
        self.assertTrue(Config.blitz)
        self.assertEqual(Config.time, 20)
        self.assertEqual(Config.ai_color, "W")

        # Ensure the dialog was run
        mock_dialog_run.assert_called_once()

        # Ensure the combo boxes were queried for their active text
        self.assertEqual(mock_get_active_text.call_count, 4)
