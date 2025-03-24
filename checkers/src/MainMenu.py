from gi.repository import Gtk
import gi
from .GameGUI import GameGUI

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
        self.hide()
        game = GameGUI(8,False,0,False, None)
        self.destroy()
        Gtk.main_quit()
        game.run()
        

    def on_load_game_clicked(self, widget: Gtk.Widget):
        print("Load Game clicked")
        # Here you would implement the logic to load a game

    def on_help_clicked(self, widget: Gtk.Widget):
        print("Help clicked")
        # Here you would show the help information

    def on_settings_clicked(self, widget):
        print("Settings clicked")
        # Here you would show the settings window

    def on_quit_clicked(self, widget: Gtk.Widget):
        self.destroy()
        Gtk.main_quit()

if __name__ == "__main__":
    win = MainMenu()
    win.connect("destroy", Gtk.main_quit)
    win.show_all()
    Gtk.main()