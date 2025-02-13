from checkers.src.bitboard import Bitboard
import pytest
from checkers.src.Board import Board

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

def test_make_move(board):
    """Test that a move is correctly applied to the board."""
    from_pos = 17
    to_pos = 24

    assert (not Bitboard.is_empty(board.white_pawns, from_pos)), "The piece is not at the starting position"
    assert (board.white_pawns & (1 << to_pos)) == 0, "The destination square is not empty before the move"

    board.make_move("white", from_pos, to_pos)
    assert (Bitboard.is_empty(board.white_pawns, from_pos)), "The piece was not removed from the old position"
    assert (board.white_pawns & (1 << to_pos)) != 0, "The piece was not added to the new position"

def test_valid_move_white(board):
    """Test a valid move where a white pawn moves forward."""
    from_pos = 17
    to_pos = 24

    assert board.is_legal_move("white", from_pos, to_pos) == True
    board.make_move("white", from_pos, to_pos)
    assert (board.white_pawns & (1 << to_pos)) != 0  # Check if the piece moved
    assert (board.white_pawns & (1 << from_pos)) == 0  # Check if the original position is empty

def test_valid_move_black(board):
    """Test a valid move where a white pawn moves forward."""
    from_pos = 40
    to_pos = 25

    assert board.is_legal_move("black", from_pos, to_pos) == True
    board.make_move("black", from_pos, to_pos)
    assert (board.black_pawns & (1 << to_pos)) != 0  # Check if the piece moved
    assert (board.black_pawns & (1 << from_pos)) == 0  # Check if the original position is empty

def test_invalid_move_to_occupied_position(board):
    """Test an invalid move where a white pawn moves to an occupied space."""
    from_pos = 8
    to_pos = 8  # Moving to the same position

    assert board.is_legal_move("white", from_pos, to_pos) == False

def test_invalid_move_from_empty_position_white(board):
    """Test an invalid move where a player tries to move from an empty square."""
    from_pos = 20  # No piece at this position
    to_pos = 29

    assert board.is_legal_move("white", from_pos, to_pos) == False

def test_invalid_move_from_empty_position_black(board):
    """Test an invalid move where a player tries to move from an empty square."""
    from_pos = 63  # No piece at this position
    to_pos = 29

    assert board.is_legal_move("black", from_pos, to_pos) == False

def test_invalid_player(board):
    """Test an invalid move attempt with an unknown player."""
    from_pos = 8
    to_pos = 16

    assert board.is_legal_move("red", from_pos, to_pos) == False  # "red" is not a valid player

def test_valid_move_black(board):
    """Test a valid move where a black pawn moves forward."""
    from_pos = 40  # A valid starting position for a black pawn
    to_pos = 33    # A valid empty position to move to

    assert board.is_legal_move("black", from_pos, to_pos) == True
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

    

   