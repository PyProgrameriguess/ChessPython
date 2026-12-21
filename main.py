import board
import render

bb = board.board(0xFFFF000000000000)  # Create a black board
wb = board.board(0x000000000000FFFF)  # Create a white board
print(f"{wb} : White board\n{bb} : Black board")  # Print the boards for verification
rr = render.Render({"white_board": wb,"black_board": bb})  # Initialize the Render class with the white and black boards
rr.render()  # Start the rendering loop