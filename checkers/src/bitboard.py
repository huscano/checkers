def add_piece(bitboard: int, position: int) -> int:
    """
    Adds a piece to the given position in the bitboard.
    """
    return bitboard | (1 << position)

def remove_piece(bitboard: int, position: int) -> int:
    """
    Removes a piece from the given position in the bitboard.
    """
    return bitboard & ~(1 << position)

def move_piece(bitboard: int, from_pos: int, to_pos: int) -> int:
    """
    Moves a piece from one position to another.
    """
    bitboard = remove_piece(bitboard, from_pos)
    bitboard = add_piece(bitboard, to_pos)
    return bitboard