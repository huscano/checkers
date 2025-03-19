from typing import Optional, Tuple

from .Game import Game
import gi
import os

gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
from gi.repository import Gtk, Gdk, GdkPixbuf

class GameGUI(Gtk.Window, Game):
    
    def __init__(self, size: int, blitz_mode: bool, timer: int, ai_mode: bool, ai_color: str):
        Game.__init__(self, size, blitz_mode, timer, ai_mode, ai_color)
        Gtk.Window.__init__(self, title="Checkers Game")

        self.move_data = {
            "from_row": None,
            "from_col": None
        }


        css_provider = Gtk.CssProvider()
        css_provider.load_from_data(b"""
            .white-cell { background-color: #ececec; }
            .black-cell { background-color: #323232; }
                                    
            button:hover {
                background: shade(@theme_bg_color, 0.9);
            }
        """)

        self.white_pawn_img = os.path.join(os.path.dirname(__file__), "../assets/white_pawn.png")
        self.black_pawn_img = os.path.join(os.path.dirname(__file__), "../assets/black_pawn.png")
        self.white_queen_img = os.path.join(os.path.dirname(__file__), "../assets/white_queen.png")
        self.black_queen_img = os.path.join(os.path.dirname(__file__), "../assets/black_queen.png")

        Gtk.StyleContext.add_provider_for_screen(
            Gdk.Screen.get_default(),
            css_provider,
            Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
        )

        self.hbox = Gtk.Box(spacing=10)

        self.vbox = Gtk.Box(spacing=1, orientation=Gtk.Orientation.VERTICAL)
        self.vbox.set_size_request(400, 100)

        self.hbox1 = Gtk.Box(spacing=5)

        self.undo_button = Gtk.Button(label="Undo")
        self.undo_button.set_size_request(70, 70)
        self.undo_button.connect("clicked", self.on_undo_clicked)

        self.redo_button = Gtk.Button(label="Redo")
        self.redo_button.set_size_request(70, 70)
        self.redo_button.connect("clicked", self.on_redo_clicked)


        self.hbox1.pack_start(self.undo_button, False, False, 0)
        self.hbox1.pack_start(self.redo_button, False, False, 0)

        self.connect("destroy", Gtk.main_quit)

        self.label_player_turn = Gtk.Label()
        self.label_player_turn.set_markup(f'<b>Player Turn : </b>  {self.current_player.color}')
        self.label_player_turn.set_xalign(0.1)
        self.label_player_turn.set_yalign(0.1)

        

        self.label_history = Gtk.Label()
        self.label_history.set_markup(f'<b>Game History : </b> \n')
        self.label_player_turn.set_xalign(0.1)
        self.label_player_turn.set_yalign(0.1)


        self.vbox.pack_start(self.label_player_turn, True, True, 0)
        self.vbox.pack_start(self.label_history, True, True, 0)
        self.vbox.pack_start(self.hbox1, False, False, 0)

        self.grid = Gtk.Grid() 

        self.hbox.pack_start(self.grid, True, True, 0)
        self.hbox.pack_start(self.vbox, True, True, 0)

        self.display_grid()

        self.add(self.hbox)
        self.dragged_piece = None 


        self.show_all()

    def run(self):
        """
        Use to show the graphic window
        """
        Gtk.main()


    def display_grid(self):
        """
        Display the grid depending on the current game state
        """
        cell_size = 60

        for row in range(self.Board.size):
            for col in range(self.Board.size):

                overlay = Gtk.Overlay()

                event_box = Gtk.EventBox() 
                event_box.set_size_request(cell_size, cell_size)

                if (row + col) % 2 == 0:
                    event_box.get_style_context().add_class("white-cell")
                else:
                    event_box.get_style_context().add_class("black-cell")
                      
                event_box.drag_dest_set(Gtk.DestDefaults.ALL, [Gtk.TargetEntry.new("image/png", Gtk.TargetFlags.SAME_APP, 0)], Gdk.DragAction.MOVE)
                event_box.connect("drag-drop", self.on_drop)        
                            

                overlay.add(event_box)

                self.grid.attach(overlay, col, row, 1, 1)  

        self.display_piece()

    def display_piece(self):  
        """
        Display pieces by reading bitboards, each pieces are symbolized using an image
        """ 
        bitboard_white_pawn = format(self.Board.white_pawns, f'0{self.Board.size*self.Board.size}b') 
        bitboard_black_pawn = format(self.Board.black_pawns, f'0{self.Board.size*self.Board.size}b') 
        bitboard_white_queen = format(self.Board.white_queens, f'0{self.Board.size*self.Board.size}b') 
        bitboard_black_queen = format(self.Board.black_queens, f'0{self.Board.size*self.Board.size}b') 

        for i in range(self.Board.size*self.Board.size):
            row = i // self.Board.size
            col = i % self.Board.size
            child = self.grid.get_child_at(col, row)
            
            
            if bitboard_white_pawn[i] == '1': 
                image = Gtk.Image.new_from_file(self.white_pawn_img)  
                child.add_overlay(self.make_draggable(image))

            if bitboard_black_pawn[i] == '1':    
                image = Gtk.Image.new_from_file(self.black_pawn_img)
                child.add_overlay(self.make_draggable(image))
            
            if bitboard_white_queen[i] == '1':       
                image = Gtk.Image.new_from_file(self.white_queen_img)                   
                child.add_overlay(self.make_draggable(image))
            
            if bitboard_black_queen[i] == '1':
                image = Gtk.Image.new_from_file(self.black_queen_img)                         
                child.add_overlay(self.make_draggable(image))

    def make_draggable(self, widget: Gtk.Widget) -> Gtk.EventBox:
        """
        Wraps a given widget inside a draggable Gtk.EventBox.

        :param widget: The widget to be made draggable
        :type widget: Gtk.Widget

        :return: A Gtk.EventBox containing the widget, now draggable.
        :rtype: Gtk.EventBox
        """
        event_box = Gtk.EventBox()
        event_box.add(widget)
        event_box.drag_source_set(
            Gdk.ModifierType.BUTTON1_MASK, 
            [Gtk.TargetEntry.new("image/png", Gtk.TargetFlags.SAME_APP, 0)], 
            Gdk.DragAction.MOVE
        )

        event_box.connect("drag-begin", self.on_drag_begin) 

        return event_box
    
    def get_widget_position(self, widget: Gtk.Widget) -> Optional[Tuple[int, int]]:
        """
        Recherche la position (row, col) d'un widget dans la grille.

        :param widget: Le widget dont on veut connaître la position.
        :type widget: Gtk.Widget
        :return: Un tuple (row, col) si trouvé, sinon None.
        :rtype: Tuple[int, int] | None
        """
        for row in range(self.Board.size):
            for col in range(self.Board.size):

                cell = self.grid.get_child_at(col, row)
                for child in cell.get_children():  # Parcourir tous les widgets de l'overlay
                    if isinstance(child, Gtk.EventBox) and child == widget:
                        return row, col
        return None


    def on_drag_begin(self, widget: Gtk.Widget, drag_context: Gdk.DragContext):
        """
        Method called when a drag operation starts.
        
        This method is triggered when the user begins dragging a draggable widget.
        It stores a reference to the widget being dragged so it can be moved
        to a new location upon drop.

        :param widget: The widget being dragged. In this case, it is the EventBox 
                    that contains the image of the piece being moved.
        :type widget: Gtk.Widget

        :param drag_context: The drag context that provides information about the drag operation. (mandatory parameter but not used in our case)
        :type drag_context: Gdk.DragContext
        """
        self.dragged_piece = widget
     
        row, col = self.get_widget_position(widget)
        self.move_data["from_row"] = row
        self.move_data["from_col"] = col

    def on_drop(self, widget: Gtk.Widget, drag_context: Gdk.DragContext, x: int, y: int, time: int):   
        """
        Method called when a drag-and-drop operation completes successfully.

        This method is triggered when a draggable widget is dropped onto a valid drop target.
        It moves the dragged piece from its original position to the new position.

        :param widget: The widget receiving the dropped piece. In this case, it is the target EventBox.
        :type widget: Gtk.Widget

        :param drag_context: The drag context that provides information about the drag operation. (mandatory parameter but not used in our case)
        :type drag_context: Gdk.DragContext

        :param x: The x-coordinate of the drop location relative to the widget. (mandatory parameter but not used in our case)
        :type x: int

        :param y: The y-coordinate of the drop location relative to the widget. (mandatory parameter but not used in our case)
        :type y: int

        :param time: The timestamp of the drop event. (mandatory parameter but not used in our case)
        :type time: int
        """          
        if self.dragged_piece:
            new_row, new_col = self.get_widget_position(widget)

            if not self.player_move(self.grid_numerotation_to_bit(self.move_data["from_row"], self.move_data["from_col"]), 
                                    self.grid_numerotation_to_bit(new_row, new_col)):
                self.dragged_piece = None   
                self.move_data["from_row"] = None
                self.move_data["from_col"] = None
                return
            
            self.refresh_display()            

            self.dragged_piece = None   
            self.move_data["from_row"] = None
            self.move_data["from_col"] = None

    def refresh_display(self):        
        """
        This function delete all piece on the board and called display_piece to display them again. 
        Use to refresh the board depending on bitboard
        """
        for row in range(self.Board.size):
            for col in range(self.Board.size):
                cell = self.grid.get_child_at(col, row)
                
                children = cell.get_children()
                for child in list(children)[1:]: #Start at 1 to save first event box
                    cell.remove(child)
        
        self.display_piece()
        self.handle_history()
        self.label_player_turn.set_markup(f'<b>Player Turn : </b>  {self.current_player.color}')
        self.show_all() 
            

    def grid_numerotation_to_bit(self, row: int, col:int)->int:
        """
        Convert a given row and col in manoury notation

        :param row: a row from the board
        :type row: int

        :param col: a col from the board
        :type col: int

        """
        return (self.Board.size * self.Board.size -1) - ((row * self.Board.size) + col )
    
    def handle_error(self, message: str):
        """
        Display an error message in the label_error
        """
        self.display_error_popup(message)

    def display_error_popup(self, message: str):
        """
        Display a popup dialog with an error message
        
        :param message: The error message to display
        :type message: str
        """
        dialog = Gtk.MessageDialog(
            transient_for=self,
            flags=0,
            message_type=Gtk.MessageType.ERROR,
            buttons=Gtk.ButtonsType.OK,
            text="Error"
        )
        dialog.format_secondary_markup(f'<span foreground="red"><b>❌ {message}</b></span>')

        dialog.run()
        dialog.destroy()
        
    def handle_history(self):
        """
        Display the game historical moves in the label_history
        """
        string_history = ""
        for move in self.historical:
            string_history += move + "\n"

        self.label_history.set_markup(f'<b>Game History : </b> \n {string_history}')
        self.label_history.show_all()
    
    def on_undo_clicked(self, widget: Gtk.Widget):
        """
        Handle the undo button click event
        """
        dialog = Gtk.MessageDialog(
            transient_for=self,
            flags=0,
            message_type=Gtk.MessageType.QUESTION,
            buttons=Gtk.ButtonsType.YES_NO,
            text="Confirm Undo"
        )
        dialog.format_secondary_text("Are you sure you want to undo your last move?")
        response = dialog.run()
        dialog.destroy()

        if response != Gtk.ResponseType.YES:
            return
        self.undo()
        self.refresh_display()


    def on_redo_clicked(self, widget: Gtk.Widget):
        """
        Handle the redo button click event
        """
        dialog = Gtk.MessageDialog(
            transient_for=self,
            flags=0,
            message_type=Gtk.MessageType.QUESTION,
            buttons=Gtk.ButtonsType.YES_NO,
            text="Confirm Redo"
        )
        dialog.format_secondary_text("Are you sure you want to redo your last move?")
        response = dialog.run()
        dialog.destroy()

        if response != Gtk.ResponseType.YES:
            return
        self.redo()
        self.refresh_display()
        