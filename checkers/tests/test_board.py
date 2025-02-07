from checkers.src.Board import Board
import pytest

# Test the board initialization for each board size (8x8, 10x10, 12x12)
@pytest.mark.parametrize("size, expected_white_pawns, expected_black_pawns", [
    (8,  0x00000000000000AA55AA, 0xAA55AA0000000000),
    (10, 0x556AA556AA, 0xAA955AA955000000000000000),
    (12, 0xAAA555AAA555AAA, 0x1554AAB554AAB554000000000000000000000)
])
def test_initialize_board(size, expected_white_pawns, expected_black_pawns):
    board = Board(size=size)
    white_pawns, black_pawns, white_queens, black_queens = board.initialize_board()

    assert white_pawns == expected_white_pawns, f"Error initializing white pawns ({size}x{size})"
    assert black_pawns == expected_black_pawns, f"Error initializing black pawns ({size}x{size})"
    assert white_queens == 0, f"White queens should be empty at initialization ({size}x{size})"
    assert black_queens == 0, f"Black queens should be empty at initialization ({size}x{size})"

# Test the correct number of pawns for each board size (8x8, 10x10, 12x12)
@pytest.mark.parametrize("size, expected_white_count, expected_black_count", [
    (8, 12, 12),
    (10, 20, 20),
    (12, 30, 30)
])
def test_correct_pawn_count(size, expected_white_count, expected_black_count):
    board = Board(size=size)
    actual_grid = board.generate_board_display()

    white_count = sum(row.count("o") for row in actual_grid)
    black_count = sum(row.count("x") for row in actual_grid)

    assert white_count == expected_white_count, f"Expected {expected_white_count} white pawns, found {white_count}"
    assert black_count == expected_black_count, f"Expected {expected_black_count} black pawns, found {black_count}"

# Test the correct positions of pawns for each board size (8x8, 10x10, 12x12)
@pytest.mark.parametrize("size, expected_positions", [
    (8, [
        "x_x_x_x_",
        "_x_x_x_x",
        "x_x_x_x_",
        "________",
        "________",
        "o_o_o_o_",
        "_o_o_o_o",
        "o_o_o_o_"
    ]),
    (10, [
        "x_x_x_x_x_",
        "_x_x_x_x_x",
        "x_x_x_x_x_",
        "_x_x_x_x_x",
        "__________",
        "__________",
        "_o_o_o_o_o",
        "o_o_o_o_o_",
        "_o_o_o_o_o",
        "o_o_o_o_o_"
    ]),
    (12, [
        "x_x_x_x_x_x_",
        "_x_x_x_x_x_x",
        "x_x_x_x_x_x_",
        "_x_x_x_x_x_x",
        "x_x_x_x_x_x_",
        "____________",
        "____________",
        "o_o_o_o_o_o_",
        "_o_o_o_o_o_o",
        "o_o_o_o_o_o_",
        "_o_o_o_o_o_o",
        "o_o_o_o_o_o_"
    ])
])
def test_pawns_correct_positions(size, expected_positions):
    board = Board(size=size)
    actual_grid = board.generate_board_display()

    # Display the generated board for debugging
    print(f"\nGenerated board for size {size}:")
    for row in actual_grid:
        print("".join(row))

    for row_idx, row in enumerate(expected_positions):
        actual_row = "".join(actual_grid[row_idx])
        assert actual_row == row, f"Mismatch on row {row_idx} for size {size}. Expected: {row}, Found: {actual_row}"

def test_make_move():
    board = Board(size=8)
    from_pos = 12
    to_pos = 20

    initial_white_pawns = board.white_pawns

    # Ensure the piece is present at the initial position
    assert (initial_white_pawns & (1 << from_pos)) != 0, "ERROR: The piece is not at the starting position"

    # Ensure the destination position is empty
    assert (initial_white_pawns & (1 << to_pos)) == 0, "ERROR: The destination square is not empty before the move"

    board.make_move("white", from_pos, to_pos)

    updated_white_pawns = board.white_pawns # Get the updated white pawns bitboard

    # Ensure the piece was removed from the old position
    assert (updated_white_pawns & (1 << from_pos)) == 0, "ERROR: The piece was not removed from the old position"

    # Ensure the piece was added to the new position
    assert (updated_white_pawns & (1 << to_pos)) != 0, "ERROR: The piece was not added to the new position"