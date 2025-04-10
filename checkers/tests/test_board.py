from checkers.src.bitboard import Bitboard
import pytest
from checkers.src.Board import Board
from checkers.src.Game import Game


@pytest.fixture
def board():
    """Fixture to initialize a new board before each test."""
    return Board(size=8)


@pytest.mark.parametrize(
    "size, expected_white_pawns, expected_black_pawns",
    [
        (8, 0xAA55AA, 0x55AA550000000000),
        (10, 0x556AA556AA, 0x556AA556AA000000000000000),
        (12, 0xAAA555AAA555AAA, 0x555AAA555AAA555000000000000000000000),
    ],
)
def test_initialize_board(size, expected_white_pawns, expected_black_pawns):
    """Test the initialization of the board bitboards."""
    board = Board(size=size)
    white_pawns, black_pawns, white_queens, black_queens = board.initialize_board()

    assert (
        white_pawns == expected_white_pawns
    ), f"Error initializing white pawns ({size}x{size}: {hex(white_pawns)} != {hex(expected_white_pawns)})"
    assert (
        black_pawns == expected_black_pawns
    ), f"Error initializing black pawns ({size}x{size})"
    assert (
        white_queens == 0
    ), f"White queens should be empty at initialization ({size}x{size})"
    assert (
        black_queens == 0
    ), f"Black queens should be empty at initialization ({size}x{size})"


@pytest.mark.parametrize(
    "size, expected_white_count, expected_black_count",
    [(8, 12, 12), (10, 20, 20), (12, 30, 30)],
)
def test_correct_pawn_count(size, expected_white_count, expected_black_count):
    """Test the correct number of pawns for each board size."""
    board = Board(size=size)
    actual_grid = board.generate_board_display()

    white_count = sum(row.count("o") for row in actual_grid)
    black_count = sum(row.count("x") for row in actual_grid)

    assert (
        white_count == expected_white_count
    ), f"Expected {expected_white_count} white pawns, found {white_count}"
    assert (
        black_count == expected_black_count
    ), f"Expected {expected_black_count} black pawns, found {black_count}"


def test_make_move(board):
    """Test that a move is correctly applied to the board."""
    from_pos = 17
    to_pos = 24

    assert not Bitboard.is_empty(
        board.white_pawns, from_pos
    ), "The piece is not at the starting position"
    assert (
        board.white_pawns & (1 << to_pos)
    ) == 0, "The destination square is not empty before the move"

    board.make_move("white", from_pos, to_pos, 0)
    assert Bitboard.is_empty(
        board.white_pawns, from_pos
    ), "The piece was not removed from the old position"
    assert (
        board.white_pawns & (1 << to_pos)
    ) != 0, "The piece was not added to the new position"

    game = Game.load_game("tests/Tests_save/test_queen.txt", Game)
    game.Board.make_move("white", 19, 37, 0)
    assert Bitboard.is_empty(
        game.Board.white_queens, 19
    ), "The piece was not removed from the old position"
    assert not Bitboard.is_empty(
        game.Board.white_queens, 37
    ), "The piece was added to the new position"

    game.Board.make_move("black", 99, 88, 0)
    assert Bitboard.is_empty(
        game.Board.black_queens, 99
    ), "The piece was not removed from the old position"
    assert not Bitboard.is_empty(
        game.Board.black_queens, 88
    ), "The piece was added to the new position"


def test_promote_pawn(board):
    """Test the promotion of a pawn to a queen."""

    # Test on a white pawn (promotion)
    from_pos = 17
    to_pos = 63

    board.make_move("white", from_pos, to_pos, 0)
    board.promote_pawn("white", to_pos)

    assert (board.white_pawns & (1 << to_pos)) == 0  # The pawn should be removed
    assert (board.white_queens & (1 << to_pos)) != 0  # The queen should be added

    board.promote_pawn("white", 1)
    assert (board.white_pawns & (1 << 1)) != 0  # The pawn shouldn't be removed
    assert (board.white_queens & (1 << 1)) == 0  # The queen shouldn't be added

    # Test on a black pawn (promotion)

    from_pos = 55
    to_pos = 0

    board.make_move("black", from_pos, to_pos, 0)
    board.promote_pawn("black", to_pos)

    assert (board.black_pawns & (1 << to_pos)) == 0  # The pawn should be removed
    assert (board.black_queens & (1 << to_pos)) != 0  # The queen should be added

    board.promote_pawn("black", 56)
    assert (board.black_pawns & (1 << 56)) != 0  # The pawn shouldn't be removed
    assert (board.black_queens & (1 << 56)) == 0  # The queen shouldn't be added


def test_legal_move_simple_move_pawn(board):
    """Test the generation of legal moves for a player."""

    # Test for white player
    legal_moves = board.legal_moves("white")
    expected_legal_moves = [
        ([17, 24], [0]),
        ([17, 26], [0]),
        ([19, 26], [0]),
        ([19, 28], [0]),
        ([21, 28], [0]),
        ([21, 30], [0]),
        ([23, 30], [0]),
    ]
    for move in expected_legal_moves:
        assert move in legal_moves, f"Move {move} is missing in the legal"
    # Test for black player
    legal_moves = board.legal_moves("black")
    expected_legal_moves = [
        ([40, 33], [0]),
        ([42, 33], [0]),
        ([42, 35], [0]),
        ([44, 35], [0]),
        ([44, 37], [0]),
        ([46, 37], [0]),
        ([46, 39], [0]),
    ]
    for move in expected_legal_moves:
        assert move in legal_moves, f"Move {move} is missing in the legal"


def test_legal_move_capture_pawn():
    game = Game.load_game("tests/Tests_save/legal_move/capture_pawn.txt", Game)
    # should have only one legal move for white that will capture 2 pieces
    legal_moves = game.Board.legal_moves("white")
    assert len(legal_moves) == 1
    assert legal_moves == [([30, 44, 62], [37, 53])]

    game.player_move(30, 62)
    game.current_player = game.Player1

    # should have only one legal move for white that will capture 1 piece
    legal_moves = game.Board.legal_moves("white")
    assert len(legal_moves) == 1
    assert legal_moves == [([26, 12], [19])]


def test_legal_move_simple_move_queen():
    game = Game.load_game("tests/Tests_save/legal_move/simple_move_queen.txt", Game)
    # the black queen should have 5 possible move and not go behind the 2 ennemie pieces or the ally piece
    legal_moves = game.Board.legal_moves("black")
    expected_legal_moves = [
        ([26, 8], [0]),
        ([26, 17], [0]),
        ([26, 33], [0]),
        ([26, 35], [0]),
        ([26, 40], [0]),
    ]
    assert len(legal_moves) == 7
    for move in expected_legal_moves:
        assert move in legal_moves, f"Move {move} is missing in the legal"


def test_legal_move_capture_queen():
    game = Game.load_game("tests/Tests_save/legal_move/capture_queen.txt", Game)
    # the black queen should have 1 possible move and capture 2 pieces with this move
    legal_moves = game.Board.legal_moves("black")
    assert len(legal_moves) == 2
    assert legal_moves == [([5, 33, 51], [19, 42]), ([5, 33, 60], [19, 42])]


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

    (
        expected_white_pawns,
        expected_black_pawns,
        expected_white_queens,
        expected_black_queens,
    ) = board.initialize_board()

    board.reset_board()

    assert (
        board.white_pawns == expected_white_pawns
    ), "White pawns were not reset correctly"
    assert (
        board.black_pawns == expected_black_pawns
    ), "Black pawns were not reset correctly"
    assert (
        board.white_queens == expected_white_queens
    ), "White queens were not reset correctly"
    assert (
        board.black_queens == expected_black_queens
    ), "Black queens were not reset correctly"
