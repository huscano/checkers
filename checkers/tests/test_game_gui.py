from checkers.src.GameGUI import GameGUI
import pytest
from unittest.mock import patch
from gi.repository import Gtk

@pytest.fixture
def game_gui():
    with patch.object(Gtk, "main"):  # Empêcher le lancement de la boucle GTK
        return GameGUI(size=8, blitz_mode=False, timer=0, ai_mode=False, ai_color=None)

def test_game_gui_creation(game_gui):
    """Test window creation"""
    assert isinstance(game_gui, Gtk.Window)
    assert game_gui.get_title() == "Checkers Game"

def test_game_gui_has_grid(game_gui):
    """Test grid display"""
    assert game_gui.grid is not None
    assert isinstance(game_gui.grid, Gtk.Grid)

def test_game_gui_display_grid(game_gui):
    """Test cases contained in the grid"""
    children = game_gui.grid.get_children()
    assert len(children) == 64  # 8x8 damier

    for widget in children:
        assert isinstance(widget, Gtk.Overlay)  # Vérifie que c'est bien un Overlay
        assert isinstance(widget.get_child(), Gtk.EventBox)  # Vérifie que l'Overlay contient un Frame

