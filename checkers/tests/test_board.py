from checkers.src.Board import Board


def test_pawn_positions():
    """Test if pawns are correctly placed on the board at initialization"""
    for size in [8, 10, 12]:
        board = Board(size)
        total_pawns = bin(board.white_pawns).count('1') + bin(board.black_pawns).count('1')
        expected_pawns = (size // 2 - 1) * (size // 2)
        assert total_pawns == expected_pawns * 2, f"Incorrect number of pawns for {size}x{size} board"


def test_board_size():
    """Ensure board size is correctly set"""
    for size in [8, 10, 12]:
        board = Board(size)
        assert board.size == size, f"Board size should be {size}, but got {board.size}"


def test_empty_queens():
    """Ensure no queens are initialized at the start"""
    for size in [8, 10, 12]:
        board = Board(size)
        assert board.white_queens == 0, f"White queens should be empty at the beginning for {size}x{size} board"
        assert board.black_queens == 0, f"Black queens should be empty at the beginning for {size}x{size} board"
