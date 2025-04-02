from gi.repository import Gtk
from ..Config import Config

class LayoutBuilder:
    @staticmethod
    def create_menu(gui):
        """
        Create the menu bar
        """
        menubar = Gtk.MenuBar()

        # === File Menu ===
        file_menu = Gtk.Menu()
        file_item = Gtk.MenuItem(label=Config._("File"))
        file_item.set_submenu(file_menu)

        new_game_item = Gtk.MenuItem(label=Config._("New Game"))
        new_game_item.connect("activate", gui.on_new_game)
        file_menu.append(new_game_item)

        load_game_item = Gtk.MenuItem(label=Config._("Load Game"))
        load_game_item.connect("activate", gui.on_load_game)
        file_menu.append(load_game_item)

        save_game_item = Gtk.MenuItem(label=Config._("Save Game"))
        save_game_item.connect("activate", gui.on_save_game)
        file_menu.append(save_game_item)

        save_game_hist_item = Gtk.MenuItem(label=Config._("Save Game History"))
        save_game_hist_item.connect("activate", gui.on_save_game_hist)
        file_menu.append(save_game_hist_item)

        quit_game_item = Gtk.MenuItem(label=Config._("Quit"))
        quit_game_item.connect("activate", gui.on_menu_quit)
        file_menu.append(quit_game_item)

        # === Help Menu ===
        help_menu = Gtk.Menu()
        help_item = Gtk.MenuItem(label=Config._("Help"))
        help_item.set_submenu(help_menu)

        help_content_item = Gtk.MenuItem(label=Config._("Help"))
        help_content_item.connect("activate", gui.on_help)
        help_menu.append(help_content_item)

        # === Game Menu ===
        gui.game_menu = Gtk.Menu()
        game_item = Gtk.MenuItem(label=Config._("Game"))
        game_item.set_submenu(gui.game_menu)

        undo_item = Gtk.MenuItem(label=Config._("Undo"))
        undo_item.connect("activate", gui.on_undo_clicked)
        gui.game_menu.append(undo_item)

        redo_item = Gtk.MenuItem(label=Config._("Redo"))
        redo_item.connect("activate", gui.on_redo_clicked)
        gui.game_menu.append(redo_item)

        hint_item = Gtk.MenuItem(label=Config._("Hint"))
        hint_item.connect("activate", gui.on_hint_clicked)
        gui.game_menu.append(hint_item)

        draw_item = Gtk.MenuItem(label=Config._("Draw"))
        draw_item.connect("activate", gui.on_draw_clicked)
        gui.game_menu.append(draw_item)

        resign_item = Gtk.MenuItem(label=Config._("Resign"))
        resign_item.connect("activate", gui.on_resign_clicked)
        gui.game_menu.append(resign_item)

        # === About Menu ===
        about_menu = Gtk.Menu()
        about_item = Gtk.MenuItem(label=Config._("About"))
        about_item.set_submenu(about_menu)

        about_content_item = Gtk.MenuItem(label=Config._("About"))
        about_content_item.connect("activate", gui.on_about_clicked)
        about_menu.append(about_content_item)

        # Assemble all menus
        menubar.append(file_item)
        menubar.append(help_item)
        menubar.append(game_item)
        menubar.append(about_item)

        return menubar
