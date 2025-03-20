from checkers.src.bitboard import Bitboard
import pytest
from checkers.src.Board import Board
from checkers.src.Game import Game

@pytest.fixture
def board():
    """Fixture to initialize a new board before each test."""
    return Board(size=8)

@pytest.mark.parametrize("size, expected_white_pawns, expected_black_pawns", [
    (8,  0xAA55AA, 0x55AA550000000000),
    (10, 0x556AA556AA, 0x556AA556AA000000000000000),
    (12, 0xAAA555AAA555AAA, 0x555AAA555AAA555000000000000000000000)
])
def test_initialize_board(size, expected_white_pawns, expected_black_pawns):
    """Test the initialization of the board bitboards."""
    board = Board(size=size)
    white_pawns, black_pawns, white_queens, black_queens = board.initialize_board()

    assert white_pawns == expected_white_pawns, f"Error initializing white pawns ({size}x{size}: {hex(white_pawns)} != {hex(expected_white_pawns)})"
    assert black_pawns == expected_black_pawns, f"Error initializing black pawns ({size}x{size})"
    assert white_queens == 0, f"White queens should be empty at initialization ({size}x{size})"
    assert black_queens == 0, f"Black queens should be empty at initialization ({size}x{size})"

@pytest.mark.parametrize("size, expected_white_count, expected_black_count", [
    (8, 12, 12),
    (10, 20, 20),
    (12, 30, 30)
])
def test_correct_pawn_count(size, expected_white_count, expected_black_count):
    """Test the correct number of pawns for each board size."""
    board = Board(size=size)
    actual_grid = board.generate_board_display()

    white_count = sum(row.count("o") for row in actual_grid)
    black_count = sum(row.count("x") for row in actual_grid)

    assert white_count == expected_white_count, f"Expected {expected_white_count} white pawns, found {white_count}"
    assert black_count == expected_black_count, f"Expected {expected_black_count} black pawns, found {black_count}"

def test_is_valid_move():
    """Test the validity of moves."""
    board = Board(size=10)

    assert board.display_all_valid_moves("white") == 0
    
    # Valid moves
    assert board.is_valid_move("white", 36, 47), "White pawn should move forward diagonally"
    assert board.is_valid_move("black", 69, 58), "Black pawn should move forward diagonally"

    # Invalid moves
    assert not board.is_valid_move("white", 47, 58), "White pawn should not move from empty position"
    assert not board.is_valid_move("black", 58, 47), "Black pawn should not move from empty position"

    assert not board.is_valid_move("white", 36, 34), "White pawn should not move horizontally"
    assert not board.is_valid_move("black", 69, 67), "Black pawn should not move horizontally"

    assert not board.is_valid_move("white", 36, 58), "White pawn should not move for more than 1 case without capturing"
    assert not board.is_valid_move("black", 69, 47), "Black pawn should not move for more than 1 case without capturing"

    assert not board.is_valid_move("white", 36, 101), "White pawn should not move when out of bounds"
    assert not board.is_valid_move("black", 69, -2), "Black pawn should not move when out of bounds"

    board.white_pawns = Bitboard.add_piece(board.white_pawns, 45)
    assert not board.is_valid_move("white", 34, 45), "move not possible because position occupied"

    board.make_move("white", 36, 47)
    assert not board.is_valid_move("white", 47, 36), "White pawn should not move backward"
    board.make_move("black", 69, 58)
    assert not board.is_valid_move("black", 58, 69), "Black pawn should not move backward"

    assert board.is_valid_move("white", 47, 69), "White pawn should be able to take the black pawn"

    board.make_move("white", 47, 69)
    assert not board.is_valid_move("white", 25, 58), "invalid move for a pawn (more than 2 case)"
    
    # check if it's a valid move for a queen
    game = Game.load_game("tests/Tests_save/test_queen.txt", Game)
    board = game.Board
    
    # Valid moves
    assert board.is_valid_move("white", 34, 56), "White queen should move forward diagonally"
    assert board.is_valid_move("black", 65, 76), "Black queen should move backward diagonally"
    
    # Invalid moves
    assert not board.is_valid_move("white", 34, 63), "White queen should not move in non-diagonal directions"
    assert not board.is_valid_move("black", 65, 52), "Black queen should not move in non-diagonal directions"
    
    # Test queen capturing
    assert board.is_valid_move("white", 34, 70), "White queen should be able to capture a black pawn"
    assert board.is_valid_move("black", 65, 29), "Black queen should be able to capture a white pawn"

    # Test queen moving through friendly pieces
    assert not board.is_valid_move("white", 34, 12), "White queen should not move through friendly pieces"
    
    # Test queen trying to jump over two pieces
    assert not board.is_valid_move("white", 34, 89), "White queen should not be able to jump over two pieces"
    assert not board.is_valid_move("black", 65, 10), "Black queen should not be able to jump over two pieces"

def test_all_valid_moves():
    """Test if all the valid moves of a piece are counted"""
    game = Game.load_game("tests/Tests_save/test_queen.txt", Game)
    board = game.Board

    assert board.all_valid_moves("white", 34) != []

    assert board.all_valid_moves("white", 23) == []

def test_all_valid_captures():
    """Test if all the valid moves of a piece are counted"""
    game = Game.load_game("tests/Tests_save/test_queen.txt", Game)
    board = game.Board

    assert board.all_valid_captures("white", 34) != []

    assert board.all_valid_captures("white", 23) == []

    assert board.display_all_valid_moves("white") != 0

def test_explore_capture_paths():
    """Test if all the valid moves of a piece are counted"""
    game = Game.load_game("tests/Tests_save/test_queen.txt", Game)
    board = game.Board

    assert board.explore_capture_paths("white", 34) != {}
    assert board.get_longest_capture_paths("white", 34) != []

    assert board.explore_capture_paths("white", 23) == {}
    assert board.get_longest_capture_paths("white", 23) == []

def test_is_valid_capture():
    """Test if capture move is valid"""

    # Pawn moves
    board = Board(size=10)

    board.make_move("white", 36, 47)
    board.make_move("black", 69, 58)
    assert board.is_valid_move("white", 47, 69), "White pawn should be able to take the black pawn"

    # Queen moves
    game = Game.load_game("tests/Tests_save/test_queen.txt", Game)
    board = game.Board

    # Valid queen capturing
    assert board.is_valid_move("white", 34, 70), "White queen should be able to capture a black pawn"
    assert board.is_valid_move("black", 65, 29), "Black queen should be able to capture a white pawn"

    # Test queen trying to jump over two pieces
    assert not board.is_valid_move("white", 34, 89), "White queen should not be able to jump over two pieces"
    assert not board.is_valid_move("black", 65, 10), "Black queen should not be able to jump over two pieces"

def test_execute_capture():
    """Test if capture move is valid"""

    # Pawn moves
    board = Board(size=10)

    board.make_move("white", 36, 47)
    board.make_move("black", 69, 58)
    board.execute_capture("white", 47, 69), "White pawn should be able to take the black pawn"
    assert Bitboard.is_empty(board.black_pawns, 58)
    
    # Queen moves
    game = Game.load_game("tests/Tests_save/test_queen.txt", Game)
    board = game.Board

    # Valid queen capturing
    board.execute_capture("white", 34, 70), "White queen should be able to capture a black pawn"
    assert Bitboard.is_empty(board.black_pawns, 61)
    board.execute_capture("black", 65, 29), "Black queen should be able to capture a white pawn"
    assert Bitboard.is_empty(board.white_pawns, 38)

def test_execute_capture_sequence():
    """Test if capture in sequence is valid"""
    
    # Queen moves
    game = Game.load_game("tests/Tests_save/test_queen.txt", Game)
    board = game.Board

    assert board.execute_capture_sequence("white", 34, 56)
    assert not board.execute_capture_sequence("white", 27, 18)

def test_make_move(board):
    """Test that a move is correctly applied to the board."""
    from_pos = 17
    to_pos = 24

    assert (not Bitboard.is_empty(board.white_pawns, from_pos)), "The piece is not at the starting position"
    assert (board.white_pawns & (1 << to_pos)) == 0, "The destination square is not empty before the move"

    board.make_move("white", from_pos, to_pos)
    assert (Bitboard.is_empty(board.white_pawns, from_pos)), "The piece was not removed from the old position"
    assert (board.white_pawns & (1 << to_pos)) != 0, "The piece was not added to the new position"

def test_invalid_player(board):
    """Test an invalid move attempt with an unknown player."""
    from_pos = 8
    to_pos = 16

    assert board.is_valid_move("red", from_pos, to_pos) == False  # "red" is not a valid player

def test_valid_move_black(board):
    """Test a valid move where a black pawn moves forward."""
    from_pos = 40  # A valid starting position for a black pawn
    to_pos = 33    # A valid empty position to move to

    assert board.is_valid_move("black", from_pos, to_pos) == True
    board.make_move("black", from_pos, to_pos)
    assert (board.black_pawns & (1 << to_pos)) != 0  # Check if the piece moved
    assert (board.black_pawns & (1 << from_pos)) == 0  # Check if the original position is empty

def test_promote_pawn(board):
    """Test the promotion of a pawn to a queen."""

     #Test on a white pawn (promotion)
    from_pos = 17
    to_pos = 63

    board.make_move("white", from_pos, to_pos)
    board.promote_pawn("white", to_pos)

    assert (board.white_pawns & (1 << to_pos)) == 0  # The pawn should be removed
    assert (board.white_queens & (1 << to_pos)) != 0  # The queen should be added

    board.promote_pawn("white", 1) 
    assert (board.white_pawns & (1 << 1)) != 0  # The pawn shouldn't be removed
    assert (board.white_queens & (1 << 1)) == 0  # The queen shouldn't be added

    #Test on a black pawn (promotion)

    from_pos = 55
    to_pos = 0

    board.make_move("black", from_pos, to_pos)
    board.promote_pawn("black", to_pos)

    assert (board.black_pawns & (1 << to_pos)) == 0  # The pawn should be removed
    assert (board.black_queens & (1 << to_pos)) != 0  # The queen should be added

    board.promote_pawn("black", 56) 
    assert (board.black_pawns & (1 << 56)) != 0  # The pawn shouldn't be removed
    assert (board.black_queens & (1 << 56)) == 0  # The queen shouldn't be added

def test_manoury_to_bit_position():
    board = Board(size=10)

    assert board.manoury_to_bit_position(1) == 98
    assert board.manoury_to_bit_position(50) == 1
    assert board.manoury_to_bit_position(0) is None
    assert board.manoury_to_bit_position(51) is None

def test_bit_position_to_manoury():
    board = Board(size=10)

    assert board.bit_position_to_manoury(98) == 1
    assert board.bit_position_to_manoury(1) == 50
    assert board.bit_position_to_manoury(105) is None
    assert board.bit_position_to_manoury(-50) is None

def test_reset_board():
    board = Board(size=8)

    board.white_pawns = 0
    board.black_pawns = 0
    board.white_queens = 0xFF
    board.black_queens = 0xFF

    expected_white_pawns, expected_black_pawns, expected_white_queens, expected_black_queens = board.initialize_board()

    board.reset_board()

    assert board.white_pawns == expected_white_pawns, "White pawns were not reset correctly"
    assert board.black_pawns == expected_black_pawns, "Black pawns were not reset correctly"
    assert board.white_queens == expected_white_queens, "White queens were not reset correctly"
    assert board.black_queens == expected_black_queens, "Black queens were not reset correctly"