from .Game import Game


class GameConsole(Game):
    def __init__(self):
        return
    
    def manoury_to_bit_position(self, manoury_number):
        """
        Converts a Manoury number (1-50) to position in the bitboard (0 to size*size - 1).

        Args:
            manoury_number (int): Number in Manoury notation (1-50).

        Returns:
            int: Corresponding position in the bitboard.
        """
        if manoury_number < 1 or manoury_number > (self.size*self.size) / 2:
            print("The Manoury number must be between 1 and", (self.size*self.size) // 2)
            return
        
        # dynamic mapping calculation
        manoury_to_bit = {}
        current_manoury = 1
        total_cells = self.size * self.size  # Total cells in bitboard
        
        for row in range(self.size):  # Route of lines
            for col in range(self.size):  # Column traversal
                bit_position = total_cells - 1 - (row * self.size + col)  # Position in the bitboard
                if (row + col) % 2 == 1:  # Black box only
                    if current_manoury <= 50:
                        manoury_to_bit[current_manoury] = bit_position
                        current_manoury += 1

        return manoury_to_bit[manoury_number]
