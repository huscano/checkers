from checkers.src.Board import Board
import pytest


def test_initialize_board_8x8():
    board = Board(size=8)
    white_pawns, black_pawns, white_queens, black_queens = board.initialize_board()

    assert white_pawns == 0x00000000000000AA55AA, "Error initializing white pawns (8x8)"
    assert black_pawns == 0xAA55AA0000000000, "Error initializing black pawns (8x8)"
    assert white_queens == 0, "White queens should be empty at initialization"
    assert black_queens == 0, "Black queens should be empty at initialization"


def test_initialize_board_10x10():
    board = Board(size=10)
    white_pawns, black_pawns, white_queens, black_queens = board.initialize_board()

    assert white_pawns == 0x556AA556AA, "Error initializing white pawns (10x10)"
    assert black_pawns == 0xAA955AA955000000000000000, "Error initializing black pawns (10x10)"
    assert white_queens == 0, "White queens should be empty at initialization"
    assert black_queens == 0, "Black queens should be empty at initialization"


def test_initialize_board_12x12():
    board = Board(size=12)
    white_pawns, black_pawns, white_queens, black_queens = board.initialize_board()

    assert white_pawns == 0xAAA555AAA555AAA, "Error initializing white pawns (12x12)"
    assert black_pawns == 0x1554AAB554AAB554000000000000000000000, "Error initializing black pawns (12x12)"
    assert white_queens == 0, "White queens should be empty at initialization"
    assert black_queens == 0, "Black queens should be empty at initialization"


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

# repeat the test for each board size (8x8, 10x10, 12x12)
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
