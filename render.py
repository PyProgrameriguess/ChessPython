import pygame as pg
import sys
import math


class Render:
    @staticmethod
    def get_distance(pos: tuple, center: tuple) -> float:
        return math.hypot(pos[0] - center[0], pos[1] - center[1])

    @staticmethod
    def draw_board(wb_text, bb_text, centers, circles_to_draw, square_size, radius):
        # Vymažeme stará data, aby se figurky a indikátory nedublovaly
        centers.clear()
        circles_to_draw.clear()

        for index in range(64):
            row = index // 8
            col = index % 8
            center = (col * square_size + square_size // 2, row * square_size + square_size // 2)

            if wb_text[index] == "1":
                centers.append(center)
                circles_to_draw[f"Whitecircle {index}"] = {
                    "Color": (255, 255, 255),
                    "Position": center,
                    "Radius": radius,
                }
            elif bb_text[index] == "1":
                centers.append(center)
                circles_to_draw[f"Blackcircle {index}"] = {
                    "Color": (0, 0, 0),
                    "Position": center,
                    "Radius": radius,
                }

    def __init__(self, boards=None, bg: tuple = (20, 20, 20)):
        if boards is None:
            boards = {}
        pg.init()
        pg.display.set_caption("Chess - Bitboards")
        self.screen = pg.display.set_mode((640, 640))
        self.white_board = boards["white_board"]
        self.black_board = boards["black_board"]
        self.running = True
        self.bg = bg
        self.clock = pg.time.Clock()

    def render(self):
        square_size = 80  # 640 / 8 = 80 px
        radius = 25
        wb_text = self.white_board.return_board().replace(" ", "").replace("\n", "")
        bb_text = self.black_board.return_board().replace(" ", "").replace("\n", "")

        selected_squares = ()
        is_whites_turn = True
        centers = []
        circles_to_draw = {}
        move_indicators = []

        # Mapování středu políčka na index (0–63) jednou před smyčkou
        pos_index = {}
        for index in range(64):
            row = index // 8
            col = index % 8
            square_center = (col * square_size + square_size // 2, row * square_size + square_size // 2)
            # Pokud má tvůj bitboard bit 0 vlevo nahoře, nech `index`.
            # Pokud má bit 0 vlevo dole (standard pro šachy), změň na `(7 - row) * 8 + col`.
            pos_index[index] = square_center

        # První načtení figurek
        self.draw_board(wb_text, bb_text, centers, circles_to_draw, square_size, radius)

        while self.running:
            for event in pg.event.get():
                if event.type == pg.QUIT:
                    self.running = False

                if event.type == pg.MOUSEBUTTONDOWN:
                    pos = pg.mouse.get_pos()
                    prev_selected = selected_squares  # Uložíme si předchozí výběr před smazáním
                    move_indicators.clear()
                    selected_squares = ()

                    for center in centers:
                        if self.get_distance(pos, center) <= radius:
                            own_color = self.screen.get_at(center)[:3]

                            # Kliknutí na šedý indikátor tahu (ani bílá, ani černá figurka)
                            if own_color != (255, 255, 255) and own_color != (0, 0, 0):
                                target_num = next((k for k, data in pos_index.items() if data == center), None)
                                from_num = next((k for k, data in pos_index.items() if data == prev_selected), None)

                                if target_num is not None:
                                    if is_whites_turn:
                                        self.white_board.set_square(target_num)
                                        # Pokud máš metodu na smazání starého políčka, odkomentuj:
                                        # if from_num is not None:
                                        #     self.white_board.clear_square(from_num)
                                        wb_text = self.white_board.return_board().replace(" ", "").replace("\n", "")
                                    else:
                                        self.black_board.set_square(target_num)
                                        # if from_num is not None:
                                        #     self.black_board.clear_square(from_num)
                                        bb_text = self.black_board.return_board().replace(" ", "").replace("\n", "")

                                    is_whites_turn = not is_whites_turn
                                    self.draw_board(wb_text, bb_text, centers, circles_to_draw, square_size, radius)
                                break

                            # Kontrola, zda hráč klikl na svou figurku
                            if (own_color == (255, 255, 255) and not is_whites_turn) or (
                                own_color == (0, 0, 0) and is_whites_turn
                            ):
                                break

                            selected_squares = center
                            for i in range(2):
                                target_x = center[0]
                                target_y = (
                                    center[1] - square_size * (i + 1)
                                    if is_whites_turn
                                    else center[1] + square_size * (i + 1)
                                )

                                # Kontrola, že cílové políčko je uvnitř okna (0 až 639)
                                if 0 <= target_y < 640:
                                    target_pos = (target_x, target_y)
                                    target_color = self.screen.get_at(target_pos)[:3]

                                    if target_color != own_color                                                                                                                                             :
                                        move_indicators.append({
                                            "Color": (165, 165, 165),
                                            "Position": target_pos,
                                            "Radius": 13,
                                        })
                                        centers.append(target_pos)
                                    else:
                                        break
                            break

            self.screen.fill(self.bg)

            # 1. Vykreslení šachovnice
            for index in range(64):
                row = index // 8
                col = index % 8
                x = col * square_size
                y = row * square_size
                square_center = (x + square_size // 2, y + square_size // 2)

                is_light = (row + col) % 2 == 0
                is_selected = square_center == selected_squares

                if is_selected:
                    color = (255, 255, 0)
                else:
                    color = (240, 217, 181) if is_light else (181, 136, 99)

                pg.draw.rect(self.screen, color, (x, y, square_size, square_size))

            # 2. Vykreslení figurek (až po šachovnici, jen 1× za snímek)
            for circle in circles_to_draw.values():
                pg.draw.circle(self.screen, circle["Color"], circle["Position"], circle["Radius"])

            # 3. Vykreslení indikátorů tahů
            for ind in move_indicators:
                pg.draw.circle(self.screen, ind["Color"], ind["Position"], ind["Radius"])

            pg.display.flip()
            self.clock.tick(60)

        pg.quit()
        sys.exit()