from gi.repository import Gtk
import gi
from .GameGUI import GameGUI
from .Config import Config
from .Game import Game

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
        self.hide()
        game = GameGUI(
            Config.size,
            Config.blitz,
            Config.time,
            Config.ai_color is not None,
            Config.ai_color
        )
        self.delete_window()
        game.run()
        

    def on_load_game_clicked(self, widget: Gtk.Widget):
        """
        Opens a file chooser dialog to let the user select a saved game file.
        If a valid file is selected and loaded successfully, the game is launched in GUI mode.
        Otherwise, an error dialog is shown to notify the user of the failure.
        """
        dialog = Gtk.FileChooserDialog(
            title="Select a save file",
            parent=self,
            action=Gtk.FileChooserAction.OPEN,
            buttons=(
                Gtk.STOCK_CANCEL,
                Gtk.ResponseType.CANCEL,
                Gtk.STOCK_OPEN,
                Gtk.ResponseType.OK,
            ),
        )
    
        dialog.set_current_folder("saves")
        filter_text = Gtk.FileFilter()
        filter_text.set_name("Text files")
        filter_text.add_pattern("*.txt")
        dialog.add_filter(filter_text)
    
        response = dialog.run()
        if response == Gtk.ResponseType.OK:
            filename = dialog.get_filename()
            game = Game.load_game(filename, GameGUI)
            if game is not None:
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
    
        dialog.destroy()



    def on_help_clicked(self, widget: Gtk.Widget):
        print("Help clicked")
        # Here you would show the help information

    def on_settings_clicked(self, widget):
        print("Settings clicked")
        # Here you would show the settings window

    def on_quit_clicked(self, widget: Gtk.Widget):
        self.delete_window()
        

    def delete_window(self):
        self.destroy()
        Gtk.main_quit()
