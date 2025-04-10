"""
MainMenu.py
This module contains the MainMenu class, which represents the main menu of the Checkers game.
It provides options to start a new game, load a game, access help, settings, and quit the game.
"""

from gi.repository import Gtk
import gi
from .GameGUI import GameGUI
from .GUITools import GUITools
from .Config import Config

gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")


class MainMenu(Gtk.Window):
    """
    Main menu for the Checkers game.
    This class creates the main menu window with buttons for starting a new game,
    loading a game, accessing help, settings, and quitting the game.
    """

    def __init__(self):
        Gtk.Window.__init__(self, title=Config._("Checkers Game"))
        self.set_border_width(20)
        self.set_default_size(700, 600)
        self.set_position(Gtk.WindowPosition.CENTER)
        self.set_resizable(False)

        main_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=20)
        main_box.set_hexpand(True)
        main_box.set_vexpand(True)
        main_box.set_margin_top(50)
        main_box.set_margin_bottom(50)
        main_box.set_margin_start(100)
        main_box.set_margin_end(100)

        title = Gtk.Label()
        title.set_markup(
            f"<span size='30000'><b> {Config._('Welcome to Checkers!')} </b></span>"
        )
        title.set_justify(Gtk.Justification.CENTER)
        title.set_margin_bottom(30)
        main_box.pack_start(title, False, False, 0)

        # Button list
        buttons = [
            ("New Game", self.on_new_game_clicked),
            ("Load Game", self.on_load_game_clicked),
            ("Settings", self.on_settings_clicked),
            ("Help", self.on_help_clicked),
            ("Quit", self.on_quit_clicked),
        ]

        for label, handler in buttons:
            button = Gtk.Button()
            button_label = Gtk.Label()
            button_label.set_markup(
                f"<span size='16000'><b>{Config._(label)}</b></span>"
            )
            button.add(button_label)
            button.set_size_request(200, 55)
            button.connect("clicked", handler)
            main_box.pack_start(button, False, False, 0)

        self.connect("destroy", Gtk.main_quit)
        self.add(main_box)
        self.show_all()

    def run(self):
        """
        Run the main menu.
        This method is called to start the main menu loop.
        It initializes the GTK main loop and waits for user interactions.
        """
        Gtk.main()

    def refresh_labels(self):
        """Refresh the labels of the main menu buttons."""
        for child in self.get_children():
            child.destroy()

        main_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=20)
        main_box.set_hexpand(True)
        main_box.set_vexpand(True)
        main_box.set_margin_top(50)
        main_box.set_margin_bottom(50)
        main_box.set_margin_start(100)
        main_box.set_margin_end(100)

        title = Gtk.Label()
        title.set_markup(
            f"<span size='30000'><b> {Config._('Welcome to Checkers!')} </b></span>"
        )
        title.set_justify(Gtk.Justification.CENTER)
        title.set_margin_bottom(30)
        main_box.pack_start(title, False, False, 0)

        buttons = [
            ("New Game", self.on_new_game_clicked),
            ("Load Game", self.on_load_game_clicked),
            ("Settings", self.on_settings_clicked),
            ("Help", self.on_help_clicked),
            ("Quit", self.on_quit_clicked),
        ]

        for label, handler in buttons:
            button = Gtk.Button()
            button_label = Gtk.Label()
            button_label.set_markup(
                f"<span size='16000'><b>{Config._(label)}</b></span>"
            )
            button.add(button_label)
            button.set_size_request(200, 55)
            button.connect("clicked", handler)
            main_box.pack_start(button, False, False, 0)

        self.add(main_box)
        self.show_all()

    def on_new_game_clicked(self, _widget: Gtk.Widget):
        """
        Start a new game.
        This method is called when the "New Game" button is clicked.
        It creates a new instance of the GameGUI class and starts the game.
        """
        GUITools.new_game(self, GameGUI)

    def on_load_game_clicked(self, _widget: Gtk.Widget):
        """
        Load a game from a file.
        This method is called when the "Load Game" button is clicked.
        It opens a file chooser dialog to select a game file and loads the game.
        """
        game = GUITools.load_game_from_file(self, GameGUI)
        if game:
            self.hide()
            self.delete_window()
            game.run()
        else:
            error_dialog = Gtk.MessageDialog(
                transient_for=self,
                flags=0,
                message_type=Gtk.MessageType.ERROR,
                buttons=Gtk.ButtonsType.CLOSE,
                text=Config._("Failed to load game"),
            )
            error_dialog.format_secondary_text(
                Config._("The selected file could not be loaded.")
            )
            error_dialog.run()
            error_dialog.destroy()

    def on_help_clicked(self, _widget: Gtk.Widget):
        """
        Show help information.
        This method is called when the "Help" button is clicked.
        It opens a help dialog with information about the game.
        """
        GUITools.help_game(self)

    def on_settings_clicked(self, _widget):
        """
        Open the settings menu.
        This method is called when the "Settings" button is clicked.
        It opens a settings dialog to configure game settings.
        """
        GUITools.settings_game(self)
        self.refresh_labels()

    def on_quit_clicked(self, _widget: Gtk.Widget):
        """
        Quit the game.
        This method is called when the "Quit" button is clicked.
        It closes the main menu window and exits the application.
        """
        self.delete_window()

    def delete_window(self):
        """
        Delete the main menu window.
        This method is called when the main menu window is closed.
        It destroys the window and quits the GTK main loop.
        """
        self.destroy()
        Gtk.main_quit()
