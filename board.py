class board():
    def __init__(self, board = 0):
        self.board = board #64bit number
    def set_square(self, square:int):
        """set square on 1-63"""
        self.board |= (1 << square)
    def cleat_square(self, square:int):
        """clear square on 1-63"""
        self.board &= ~(1 << square)
    def get_square(self, square:int):
        """get square on 1-63"""
        return (self.board >> square) & 1
    def create_board(self, board_type:str):
        """create board from 64bit number"""
        if board_type == "black":
            self.board = 0x000000000000FFFF
            return self.board
        elif board_type == "white": 
            self.board = 0xFFFF000000000000
            return self.board
    def return_board(self):
        """print board"""
        final_text = ""
        for rank in range(7, -1, -1):
            row = []
            for file in range(8):
                square = rank * 8 + file
                row.append('1' if self.get_square(square) else '.')
            final_text += ' '.join(row) + "\n"
        return final_text
    def print_board(self):
        """print board"""
        for rank in range(7, -1, -1):
            row = []
            for file in range(8):
                square = rank * 8 + file
                row.append('1' if self.get_square(square) else '.')
            print(f"{rank + 1} " + ' '.join(row))
        print("  A B C D E F G H")
    