import pygame as pg
import sys
import math
import logic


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

            for name, board_text in wb_text.items():
                if board_text[index] == "1":
                    centers.append(center)
                    circles_to_draw[f"White_{name}_{index}"] = {
                        "Color": (255, 255, 255),
                        "Position": center,
                        "Radius": radius,
                        "Type": name,
                    }
                    break

            for name, board_text in bb_text.items():
                if board_text[index] == "1":
                    centers.append(center)
                    circles_to_draw[f"Black_{name}_{index}"] = {
                        "Color": (0, 0, 0),
                        "Position": center,
                        "Radius": radius,
                        "Type": name,
                    }
                    break

    def __init__(self, boards=None, bg: tuple = (20, 20, 20)):
        if boards is None:
            boards = {}
        pg.init()
        pg.display.set_caption("Chess - Bitboards")
        self.screen = pg.display.set_mode((640, 640))
        self.white_board = boards["white"]
        self.black_board = boards["black"]
        self.running = True
        self.bg = bg
        self.clock = pg.time.Clock()
        self.MainLogic = logic.MainLogic()

        # Načtení a změna velikosti obrázků figurek (uprav cesty podle svých souborů)
        self.images = {
            "wbp_text": pg.transform.smoothscale(pg.image.load("Chess/images/white_pawn.png").convert_alpha(), (60, 60)),
            "wbb_text": pg.transform.smoothscale(pg.image.load("Chess/images/white_bishop.png").convert_alpha(), (60, 60)),
            "bbp_text": pg.transform.smoothscale(pg.image.load("Chess/images/black_pawn.png").convert_alpha(), (60, 60)),
            "bbb_text": pg.transform.smoothscale(pg.image.load("Chess/images/black_bishop.png").convert_alpha(), (60, 60)),
        }

    def render(self):
        square_size = 80  # 640 / 8 = 80 px
        radius = 25
        wb_text = {
            "wbp_text": self.white_board["pawns"].return_board().replace(" ", "").replace("\n", ""),
            "wbb_text": self.white_board["bishops"].return_board().replace(" ", "").replace("\n", ""),
        }
        bb_text = {
            "bbb_text": self.black_board["bishops"].return_board().replace(" ", "").replace("\n", ""),
            "bbp_text": self.black_board["pawns"].return_board().replace(" ", "").replace("\n", ""),
        }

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
            bit_index = (7 - row) * 8 + col
            pos_index[square_center] = bit_index

        # První načtení figurek
        self.draw_board(wb_text, bb_text, centers, circles_to_draw, square_size, radius)

        while self.running:
            for event in pg.event.get():
                if event.type == pg.QUIT:
                    self.running = False

                if event.type == pg.MOUSEBUTTONDOWN:
                    pos = pg.mouse.get_pos()
                    prev_selected = selected_squares  # Uložíme si předchozí výběr před smazáním
                    prev_indicators = move_indicators.copy()  # Záloha indikátorů před smazáním
                    move_indicators.clear()
                    selected_squares = ()

                    for center in centers:
                        if self.get_distance(pos, center) <= radius:
                            # Zjistíme, zda hráč klikl na šedý indikátor nebo na figurku (bez screen.get_at!)
                            is_indicator = any(ind["Position"] == center for ind in prev_indicators)
                            if is_indicator:
                                own_color = (165, 165, 165)
                            else:
                                piece = next((p for p in circles_to_draw.values() if p["Position"] == center), None)
                                own_color = piece["Color"] if piece else None

                            if own_color is None:
                                break

                            result = self.MainLogic.movement(
                                screen=self.screen,
                                piece_type="pawn",
                                center=center,
                                own_color=own_color,
                                is_white=is_whites_turn,
                                boards={
                                    "white": self.white_board,
                                    "black": self.black_board,
                                },
                                pos_index=pos_index,
                                selected_circle=prev_selected,
                                square_size=square_size,
                                move_indicators=move_indicators,
                                centers=centers,
                            )

                            if result is not None:
                                # Proběhl tah — aktualizujeme texty desek, přepneme hráče a překreslíme
                                bbp_text, wbp_text, move_done = result
                                bb_text["bbp_text"] = bbp_text
                                wb_text["wbp_text"] = wbp_text
                                if move_done:
                                    is_whites_turn = not is_whites_turn
                                self.draw_board(wb_text, bb_text, centers, circles_to_draw, square_size, radius)
                            else:
                                # Vybrali jsme svou figurku pro zobrazení tahů
                                if (own_color == (255, 255, 255) and is_whites_turn) or (
                                    own_color == (0, 0, 0) and not is_whites_turn
                                ):
                                    selected_squares = center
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

            # 2. Vykreslení obrázků figurek
            for piece in circles_to_draw.values():
                img = self.images[piece["Type"]]
                rect = img.get_rect(center=piece["Position"])
                self.screen.blit(img, rect)

            # 3. Vykreslení indikátorů tahů
            for ind in move_indicators:
                pg.draw.circle(self.screen, ind["Color"], ind["Position"], ind["Radius"])

            pg.display.flip()
            self.clock.tick(60)

        pg.quit()
        sys.exit()