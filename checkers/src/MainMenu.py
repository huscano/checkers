from gi.repository import Gtk
import gi
from .GameGUI import GameGUI
from .GUITools import GUITools
from .Config import Config

gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")

class MainMenu(Gtk.Window):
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
        title.set_markup("<span size='30000'><b> %s </b></span>" % (Config._("Welcome to Checkers!")))
        title.set_justify(Gtk.Justification.CENTER)
        title.set_margin_bottom(30)
        main_box.pack_start(title, False, False, 0)

        # Button list
        buttons = [
            ("New Game", self.on_new_game_clicked),
            ("Load Game", self.on_load_game_clicked),
            ("Help", self.on_help_clicked),
            ("Settings", self.on_settings_clicked),
            ("Quit", self.on_quit_clicked)
        ]

        for label, handler in buttons:
            button = Gtk.Button()
            button_label = Gtk.Label()
            button_label.set_markup(f"<span size='16000'><b>{Config._(label)}</b></span>")
            button.add(button_label)
            button.set_size_request(200, 55)
            button.connect("clicked", handler)
            main_box.pack_start(button, False, False, 0)

        self.connect("destroy", Gtk.main_quit)
        self.add(main_box)
        self.show_all()

    def run(self):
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
        title.set_markup("<span size='30000'><b> %s </b></span>" % (Config._("Welcome to Checkers!")))
        title.set_justify(Gtk.Justification.CENTER)
        title.set_margin_bottom(30)
        main_box.pack_start(title, False, False, 0)

        buttons = [
            ("New Game", self.on_new_game_clicked),
            ("Load Game", self.on_load_game_clicked),
            ("Help", self.on_help_clicked),
            ("Settings", self.on_settings_clicked),
            ("Quit", self.on_quit_clicked)
        ]

        for label, handler in buttons:
            button = Gtk.Button()
            button_label = Gtk.Label()
            button_label.set_markup(f"<span size='16000'><b>{Config._(label)}</b></span>")
            button.add(button_label)
            button.set_size_request(200, 55)
            button.connect("clicked", handler)
            main_box.pack_start(button, False, False, 0)

        self.add(main_box)
        self.show_all()

    def on_new_game_clicked(self, widget: Gtk.Widget):
        GUITools.new_game(self, GameGUI)

    def on_load_game_clicked(self, widget: Gtk.Widget):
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
            error_dialog.format_secondary_text(Config._("The selected file could not be loaded."))
            error_dialog.run()
            error_dialog.destroy()

    def on_help_clicked(self, widget: Gtk.Widget):
        GUITools.help_game(self)

    def on_settings_clicked(self, widget):
        GUITools.settings_game(self)
        self.refresh_labels()

    def on_quit_clicked(self, widget: Gtk.Widget):
        self.delete_window()

    def delete_window(self):
        self.destroy()
        Gtk.main_quit()