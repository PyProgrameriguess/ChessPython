import board
import render

boards = {
    "white": {
        "pawns": board.board(0x000000000000FF00),
        "bishops": board.board(0x0000000000000002),
    },
    "black": {
        "pawns": board.board(0x00FF000000000000),
        "bishops": board.board(0x0200000000000000),
    }
}
print(f"{boards}")  # Print the boards for verification
rr = render.Render(boards)  # Initialize the Render class with the white and black boards
rr.render()  # Start the rendering loop