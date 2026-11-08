import pygame as pg
import sys

class Render:
    def __init__(self, white_board, black_board, bg: tuple = (20, 20, 20)):
        pg.init()
        pg.display.set_caption("Chess - Bitboards")
        self.screen = pg.display.set_mode((640, 640))
        self.white_board = white_board
        self.black_board = black_board
        self.running = True
        self.bg = bg
        self.clock = pg.time.Clock()

    def render(self):
        square_size = 80  # 640 / 8 = 80 px

        while self.running:
            for event in pg.event.get():
                if event.type == pg.QUIT:
                    self.running = False

            self.screen.fill(self.bg)
            
            # Získáme textová/řetězcová reprezentace obou desek
            wb_text = self.white_board.return_board().replace(" ", "").replace("\n", "")
            bb_text = self.black_board.return_board().replace(" ", "").replace("\n", "")
            print(wb_text)
            print(bb_text)
            # Vykreslení šachovnice a figurek
            for index in range(64):
                row = index // 8
                col = index % 8
                x = col * square_size
                y = row * square_size

                # Základní barva políčka (šachovnicový vzor)
                is_light = (row + col) % 2 == 0
                color = (240, 217, 181) if is_light else (181, 136, 99)
                pg.draw.rect(self.screen, color, (x, y, square_size, square_size))
                # Zkontrolovat, zda je na políčku figurka
                print(f"Index: {index}, White: {wb_text[index]}, Black: {bb_text[index]}")
                if wb_text[index] == "1":
                    # Kreslit bílou figurku (např. kolečko nebo text)
                    pg.draw.circle(self.screen, (255, 255, 255), (x + 40, y + 40), 25)
                elif bb_text[index] == "1":
                    # Kreslit černou figurku
                    pg.draw.circle(self.screen, (50, 50, 50), (x + 40, y + 40), 25)

            pg.display.flip()
            self.clock.tick(60)

        pg.quit()
        sys.exit()
