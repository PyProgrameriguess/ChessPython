class MainLogic:
    def __init__(self, type: str = "pawn", board: any = 0):
        self.type = type
        self.board = board
    def movement(center: tuple, own_color: tuple, is_white: bool, boards:dict, )