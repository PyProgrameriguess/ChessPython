import board
import render
import logging
"""
Desítkově, Binárně (4 bity)
1, 0001
2 ,0010
3 ,0011
4 ,0100
5 ,0101
6 ,0110
7 ,0111
8 ,1000
9 ,1001
"""

boards = {
    "white": {
        "pawns": board.board(0x000000000000FF00),
        "bishops": board.board(0x0000000000000024),
        "rooks": board.board(0x0000000000000081),
        "queens": board.board(0x0000000000000010),
        "knights": board.board(0x0000000000000042),
        "king": board.board(0x0000000000000008),
    },
    "black": {
        "pawns": board.board(0x00FF000000000000),
        "bishops": board.board(0x2400000000000000),
        "rooks": board.board(0x8100000000000000),
        "queens": board.board(0x1000000000000000),
        "king": board.board(0x0800000000000000),
        "knights": board.board(0x4200000000000000),
    }
}
print(f"{boards}")  # Print the boards for verification
rr = render.Render(boards)  # Initialize the Render class with the white and black boards
rr.render()  # Start the rendering loop