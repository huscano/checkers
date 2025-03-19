from checkers.src.GameGUI import GameGUI
import pytest
from unittest.mock import patch
from gi.repository import Gtk, Gdk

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

def test_button_clicks(game_gui):
    """Test button click handlers"""
    with patch.object(game_gui, 'undo') as mock_undo, \
         patch.object(Gtk.MessageDialog, 'run', return_value=Gtk.ResponseType.YES):
        game_gui.on_undo_clicked(None)
        mock_undo.assert_called_once()
    
    with patch.object(game_gui, 'redo') as mock_redo, \
         patch.object(Gtk.MessageDialog, 'run', return_value=Gtk.ResponseType.YES):
        game_gui.on_redo_clicked(None)
        mock_redo.assert_called_once()

def test_make_draggable(game_gui):
    """Test if make_draggable returns a valid EventBox"""
    image = Gtk.Image()
    draggable = game_gui.make_draggable(image)
    
    assert isinstance(draggable, Gtk.EventBox)
    assert draggable.get_child() == image

def test_drag_and_drop(game_gui):    
    """Test if the user can correctly move pieces and error handling"""
    # Test valid move
    overlay = game_gui.grid.get_child_at(6, 5)  
    assert isinstance(overlay, Gtk.Overlay)
    
    source_event_box = overlay.get_child()
    assert isinstance(source_event_box, Gtk.EventBox)

    game_gui.on_drag_begin(source_event_box, None)
    assert game_gui.dragged_piece == source_event_box

    overlay = game_gui.grid.get_child_at(7, 4)  
    assert isinstance(overlay, Gtk.Overlay)
    
    target_event_box = overlay.get_child()
    assert isinstance(target_event_box, Gtk.EventBox)

    game_gui.on_drop(target_event_box, None, 0, 0, 0)
    assert game_gui.dragged_piece is None
    
    # Test invalid move
    with patch.object(game_gui, 'display_error_popup') as mock_error:
        overlay = game_gui.grid.get_child_at(0, 0)  # White cell, no piece
        source_event_box = overlay.get_child()
        
        game_gui.on_drag_begin(source_event_box, None)
        assert game_gui.dragged_piece == source_event_box

        overlay = game_gui.grid.get_child_at(1, 1)  # Invalid destination
        target_event_box = overlay.get_child()
        
        game_gui.on_drop(target_event_box, None, 0, 0, 0)
        mock_error.assert_called_once()
        assert game_gui.dragged_piece is None


def test_grid_numerotation_to_bit(game_gui):
    assert game_gui.grid_numerotation_to_bit(0, 0) == 63
    assert game_gui.grid_numerotation_to_bit(7, 7) == 0
    assert game_gui.grid_numerotation_to_bit(4, 0) == 31
