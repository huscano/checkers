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
        assert isinstance(widget, Gtk.Overlay)  
        assert isinstance(widget.get_child(), Gtk.EventBox)  

def test_make_draggable(game_gui):
    """Test if make_draggable returns a valid EventBox"""
    image = Gtk.Image()
    draggable = game_gui.make_draggable(image)
    
    assert isinstance(draggable, Gtk.EventBox)
    assert draggable.get_child() == image


def test_drag_and_drop(game_gui):
    """Test if the user can correctly move pieces"""
    source_event_box = Gtk.EventBox()
    game_gui.on_drag_begin(source_event_box, None)

    assert game_gui.dragged_piece == source_event_box #Check if the draggable piece is saved

    target_event_box = Gtk.EventBox()

    game_gui.on_drop(target_event_box, None, 0, 0, 0)

    assert game_gui.dragged_piece is None #Check if after the drop the draggable is set to None
    assert target_event_box.get_children() #Check if the target position have received the image (have a child) 
    assert target_event_box.get_child() == source_event_box # Check if the children is the source image