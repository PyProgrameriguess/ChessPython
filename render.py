import pygame as pg
import sys
import math
import logic


class Render:
    @staticmethod
    def get_distance(pos: tuple, center: tuple) -> float:
        return math.hypot(pos[0] - center[0], pos[1] - center[1])

    @staticmethod
    def load_image(path: str, size=(60, 60), manual_bg_strip=True):
        img = pg.image.load(path).convert_alpha()
        w, h = img.get_size()

        # Projde každý pixel a zprůhlední odstíny v daném rozsahu
        if manual_bg_strip:
            for x in range(w):
                for y in range(h):
                    r, g, b, a = img.get_at((x, y))
                    if 140 <= r <= 255 and 152 <= g <= 255 and 148 <= b <= 255:
                        img.set_at((x, y), (r, g, b, 0))  # alpha = 0 (průhledné)

        return pg.transform.smoothscale(img, size)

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

        # Font vytvoříme jen jednou při startu
        self.font = pg.font.SysFont("Arial", 48, bold=True)

        # Načtení a změna velikosti obrázků figurek
        self.images = {
            "wbp_text": self.load_image("Chess/images/white_pawn.png", manual_bg_strip=False, size=(110, 110)),
            "wbb_text": self.load_image("Chess/images/white_bishop.png", manual_bg_strip=False),
            "wbr_text": self.load_image("Chess/images/white_rook.png", manual_bg_strip=False, size=(110, 110)),
            "wbq_text": self.load_image("Chess/images/white_queen.png", manual_bg_strip=False),
            "wbkn_text": self.load_image("Chess/images/white_knight.png", manual_bg_strip=False),
            "wbki_text": self.load_image("Chess/images/white_king.png", manual_bg_strip=False),
            "bbp_text": self.load_image("Chess/images/black_pawn.png", size=(90, 90)),
            "bbb_text": self.load_image("Chess/images/black_bishop.png"),
            "bbr_text": self.load_image("Chess/images/black_rook.png", manual_bg_strip=True),
            "bbq_text": self.load_image("Chess/images/black_queen.png", manual_bg_strip=True),
            "bbkn_text": self.load_image("Chess/images/black_knight.png", manual_bg_strip=True),
            "bbki_text": self.load_image("Chess/images/black_king.png", manual_bg_strip=True),
        }

    def draw_text(self, text: str):
        text_surface = self.font.render(text, True, (255, 0, 0), (255, 255, 255))
        text_rect = text_surface.get_rect(center=(320, 320))
        self.screen.blit(text_surface, text_rect)

    def render(self):
        square_size = 80  # 640 / 8 = 80 px
        radius = 25
        wb_text = {
            "wbp_text": self.white_board["pawns"].return_board().replace(" ", "").replace("\n", ""),
            "wbb_text": self.white_board["bishops"].return_board().replace(" ", "").replace("\n", ""),
            "wbr_text": self.white_board["rooks"].return_board().replace(" ", "").replace("\n", ""),
            "wbq_text": self.white_board["queens"].return_board().replace(" ", "").replace("\n", ""),
            "wbkn_text": self.white_board["knights"].return_board().replace(" ", "").replace("\n", ""),
            "wbki_text": self.white_board["king"].return_board().replace(" ", "").replace("\n", ""),
        }
        bb_text = {
            "bbb_text": self.black_board["bishops"].return_board().replace(" ", "").replace("\n", ""),
            "bbp_text": self.black_board["pawns"].return_board().replace(" ", "").replace("\n", ""),
            "bbr_text": self.black_board["rooks"].return_board().replace(" ", "").replace("\n", ""),
            "bbq_text": self.black_board["queens"].return_board().replace(" ", "").replace("\n", ""),
            "bbkn_text": self.black_board["knights"].return_board().replace(" ", "").replace("\n", ""),
            "bbki_text": self.black_board["king"].return_board().replace(" ", "").replace("\n", ""),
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
                    prev_selected = selected_squares
                    prev_indicators = move_indicators.copy()
                    move_indicators.clear()
                    selected_squares = ()

                    for center in centers:
                        if self.get_distance(pos, center) <= square_size // 2:
                            is_indicator = any(ind["Position"] == center for ind in prev_indicators)
                            if is_indicator:
                                own_color = (165, 165, 165)
                            else:
                                piece = next((p for p in circles_to_draw.values() if p["Position"] == center), None)
                                own_color = piece["Color"] if piece else None

                            if own_color is None:
                                break

                            piece_type = "pawn"
                            board = self.white_board if is_whites_turn else self.black_board
                            check_pos = prev_selected if is_indicator else center
                            check_idx = pos_index.get(check_pos)

                            if check_idx is not None:
                                if board["pawns"].get_square(check_idx) == 1:
                                    piece_type = "pawn"
                                elif board["bishops"].get_square(check_idx) == 1:
                                    piece_type = "bishop"
                                elif board["rooks"].get_square(check_idx) == 1:
                                    piece_type = "rook"
                                elif board["queens"].get_square(check_idx) == 1:
                                    piece_type = "queen"
                                elif board["knights"].get_square(check_idx) == 1:
                                    piece_type = "knight"
                                elif board["king"].get_square(check_idx) == 1:
                                    piece_type = "king"

                            print(piece_type)
                            result = self.MainLogic.movement(
                                screen=self.screen,
                                piece_type=piece_type,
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
                                (
                                    bbp_text, bbb_text, wbp_text, wbb_text,
                                    wbr_text, wbq_text, wbki_text, wbkn_text,
                                    bbr_text, bbq_text, bbkn_text, bbki_text,
                                    move_done,
                                ) = result
                                bb_text["bbp_text"] = bbp_text
                                wb_text["wbp_text"] = wbp_text
                                wb_text["wbb_text"] = wbb_text
                                bb_text["bbb_text"] = bbb_text
                                wb_text["wbr_text"] = wbr_text
                                bb_text["bbr_text"] = bbr_text
                                wb_text["wbq_text"] = wbq_text
                                bb_text["bbq_text"] = bbq_text
                                wb_text["wbki_text"] = wbki_text
                                bb_text["bbki_text"] = bbki_text
                                wb_text["wbkn_text"] = wbkn_text
                                bb_text["bbkn_text"] = bbkn_text

                                if move_done:
                                    is_whites_turn = not is_whites_turn
                                self.draw_board(wb_text, bb_text, centers, circles_to_draw, square_size, radius)
                            else:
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
            boards = {"white": self.white_board, "black": self.black_board}   
            # 4. Vykreslení textu až úplně navrch
            if self.MainLogic.is_checkMate(is_whites_turn, boards, pos_index, square_size):
                self.draw_text(f"ŠACH MAT: {"White" if is_whites_turn else "Black"}")

            pg.display.flip()
            self.clock.tick(60)

        pg.quit()
        sys.exit()