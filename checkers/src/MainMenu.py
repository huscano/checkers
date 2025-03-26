from gi.repository import Gtk
import gi
from .GameGUI import GameGUI
from .GUITools import GUITools
import webbrowser

gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")

class MainMenu(Gtk.Window):
    def __init__(self):
        Gtk.Window.__init__(self, title="Checkers Game")
        self.set_border_width(10)
        self.set_default_size(500, 400)
        self.set_position(Gtk.WindowPosition.CENTER)

        vbox = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        self.add(vbox)

        new_game_button = Gtk.Button(label="New Game")
        new_game_button.connect("clicked", self.on_new_game_clicked)
        vbox.pack_start(new_game_button, True, True, 0)

        load_game_button = Gtk.Button(label="Load Game")
        load_game_button.connect("clicked", self.on_load_game_clicked)
        vbox.pack_start(load_game_button, True, True, 0)

        help_button = Gtk.Button(label="Help")
        help_button.connect("clicked", self.on_help_clicked)
        vbox.pack_start(help_button, True, True, 0)

        settings_button = Gtk.Button(label="Settings")
        settings_button.connect("clicked", self.on_settings_clicked)
        vbox.pack_start(settings_button, True, True, 0)

        quit_button = Gtk.Button(label="Quit")
        self.connect("destroy", Gtk.main_quit)
        quit_button.connect("clicked", self.on_quit_clicked)
        vbox.pack_start(quit_button, True, True, 0)

        self.show_all()

    def run(self):
        """
        Displays the GUI window
        """
        Gtk.main()

    def on_new_game_clicked(self, widget: Gtk.Widget):
        """
        Starts a new game using the current configuration values.
        These values are either loaded from .checkersrc or set via command-line arguments.
        The method hides the main menu, creates a GameGUI instance, and launches the game.
        """
        GUITools.new_game(self, GameGUI)  

    def on_load_game_clicked(self, widget: Gtk.Widget):
        """
        Opens a file chooser dialog to let the user select a saved game file.
        If a valid file is selected and loaded successfully, the game is launched in GUI mode.
        Otherwise, an error dialog is shown to notify the user of the failure.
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
                text="Failed to load game",
            )
            error_dialog.format_secondary_text("The selected file could not be loaded.")
            error_dialog.run()
            error_dialog.destroy()

    def on_help_clicked(self, widget: Gtk.Widget):
        help_text = (
            "How to play Checkers:\n\n"
            "1. Click on a square to select a piece.\n"
            "2. Click on the square where you want to move the piece.\n"
            "3. To capture an opponent's piece, jump over it to an empty square.\n"
            "4. The game ends when one player has no pieces left or cannot make a move etc..\n"
            "5. Queens can move and capture in both directions.\n"
            "6. You can find the official rules at the link below.\n"
        )

        help_dialog = Gtk.MessageDialog(
            transient_for=self,
            flags=0,
            message_type=Gtk.MessageType.INFO,
            buttons=Gtk.ButtonsType.CLOSE,
            text="Help",
        )
        help_dialog.format_secondary_text(help_text)
        help_dialog.add_button("Open Rules", Gtk.ResponseType.OK)

        response = help_dialog.run()
        if response == Gtk.ResponseType.OK:
            webbrowser.open("http://www.ffjd.fr/Web/index.php?page=reglesdujeu")

        help_dialog.destroy()

    def on_settings_clicked(self, widget):
        print("Settings clicked")
        # Here you would show the settings window

    def on_quit_clicked(self, widget: Gtk.Widget):
        self.delete_window()

    def delete_window(self):
        self.destroy()
        Gtk.main_quit()