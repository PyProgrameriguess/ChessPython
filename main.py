import board
import render

bb = board.board()  # Create a black board
bb.create_board("black")  # Initialize the black board with pieces
wb = board.board()  # Create a white board
wb.create_board("white")  # Initialize the white board with pieces
print(f"{wb} : White board\n{bb} : Black board")  # Print the boards for verification
rr = render.Render(wb, bb)  # Initialize the Render class with the white and black boards
rr.render()  # Start the rendering loop