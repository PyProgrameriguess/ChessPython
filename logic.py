import board

YELLOW = "\033[93m"
RESET = "\033[0m"

def warn(message):
    print(f"{YELLOW}{message}{RESET}")
class MainLogic:
    def __init__(self):
        self.moved_pawns = set()
        self.promotion_squares = [range(0, 8), range(56, 64)]
        self.moved_rooks = []
        self.peace_that_can_move = []
        self.king_moved = False

    @staticmethod
    def clear_all(side_boards: dict, square_idx: int):
        """Vymaže figurku z daného políčka na všech bitboardech jedné barvy."""
        for board in side_boards.values():
            board.clear_square(square_idx)

    @staticmethod
    def has_piece(side_boards: dict, square_idx: int) -> bool:
        """Zjistí, zda na políčku stojí jakákoliv figurka dané barvy."""
        return any(board.get_square(square_idx) == 1 for board in side_boards.values())

    @staticmethod
    def get_piece_type(board: dict, index: int):
        """Vrátí typ figurky na daném indexu nebo None."""
        if board["pawns"].get_square(index) == 1:
            return "pawn"
        elif board["bishops"].get_square(index) == 1:
            return "bishop"
        elif board["rooks"].get_square(index) == 1:
            return "rook"
        elif board["queens"].get_square(index) == 1:
            return "queen"
        elif board["knights"].get_square(index) == 1:
            return "knight"
        elif board["king"].get_square(index) == 1:
            return "king"
        return None

    def is_check(
        self,
        king_pos: tuple,
        square_size: int,
        pos_index: dict,
        own_boards: dict,
        enemy_boards: dict,
        is_white: bool,
    ) -> bool:
        """Zkontroluje, zda je král dané barvy v šachu."""
        directions = [
            (1, 0), (-1, 0), (0, 1), (0, -1),    # rovné
            (1, 1), (1, -1), (-1, 1), (-1, -1),  # diagonály
        ]

        for dx, dy in directions:
            is_diagonal = dx != 0 and dy != 0
            for step in range(1, 8):
                target_x = king_pos[0] + dx * square_size * step
                target_y = king_pos[1] + dy * square_size * step

                if not (0 <= target_x < 640 and 0 <= target_y < 640):
                    break

                target_pos = (target_x, target_y)
                target_index = pos_index.get(target_pos)
                if target_index is None:
                    break

                if self.has_piece(own_boards, target_index):
                    break

                if self.has_piece(enemy_boards, target_index):
                    enemy_type = self.get_piece_type(enemy_boards, target_index)
                    if is_diagonal and enemy_type in ("bishop", "queen"):
                        return True
                    if not is_diagonal and enemy_type in ("rook", "queen"):
                        return True
                    if step == 1 and enemy_type == "king":
                        return True

                    pawn_dy = -1 if is_white else 1
                    if step == 1 and is_diagonal and dy == pawn_dy and enemy_type == "pawn":
                        return True
                    break

        knight_moves = [
            (2, 1), (2, -1), (-2, 1), (-2, -1),
            (1, 2), (1, -2), (-1, 2), (-1, -2),
        ]
        for dx, dy in knight_moves:
            target_x = king_pos[0] + dx * square_size
            target_y = king_pos[1] + dy * square_size
            if not (0 <= target_x < 640 and 0 <= target_y < 640):
                continue

            target_index = pos_index.get((target_x, target_y))
            if target_index is not None and enemy_boards["knights"].get_square(target_index) == 1:
                return True

        return False
    def can_castle(self) -> tuple[list[str], bool]:
        posible_castle_types = ["right", "left"]
        if self.king_moved:
            return [], False

        if 0 in self.moved_rooks:
            posible_castle_types.remove("left")
        if 7 in self.moved_rooks:
            posible_castle_types.remove("right")

        return posible_castle_types, len(posible_castle_types) > 0    
    @staticmethod
    def castle(king_pos: tuple, rook_pos: tuple, pos_index: dict, board: dict, is_white: bool, castle_type: str) -> dict | None:
        if castle_type not in ("left", "right"):
            warn("Castle:")
            warn(f"  castle_type is not valid: {castle_type}")
            return board
        king_index = pos_index.get(king_pos)
        rook_index = pos_index.get(rook_pos)
        if king_index is None or rook_index is None:
            warn("Castle:")
            warn("  king_index or rook_index is None")
            return board
        color = "white" if is_white else "black"
        board[color]["rooks"].clear_square(rook_index)
        target_index = king_index - 1 if castle_type == "left" else king_index + 1
        board[color]["rooks"].set_square(target_index)
        return board

    @staticmethod
    def return_castle(king_pos: tuple, rook_pos: tuple, pos_index: dict, board: dict, is_white: bool, castle_type: str) -> tuple | None:
        if castle_type not in ("left", "right"):
            warn("Castle:")
            warn(f"  castle_type is not valid: {castle_type}")
            return None
        king_index = pos_index.get(king_pos)
        rook_index = pos_index.get(rook_pos)
        if king_index is None or rook_index is None:
            warn("Castle:")
            warn("  king_index or rook_index is None")
            return None
        # Vlevo (směrem k A1/A8) se index zmenšuje (-), vpravo (směrem k H1/H8) zvětšuje (+)
        castle_king_index = king_index - 2 if castle_type == "left" else king_index + 2
        castle_rook_index = king_index - 1 if castle_type == "left" else king_index + 1
        king_castle_pos = next((k for k, data in pos_index.items() if data == castle_king_index), None)
        rook_castle_pos = next((k for k, data in pos_index.items() if data == castle_rook_index), None)
        if king_castle_pos is None or rook_castle_pos is None:
            warn("Castle:")
            warn("  important values are nil")
            return None
        return king_castle_pos, rook_castle_pos
    
    def is_legal_move(
        self,
        piece_key: str,
        from_idx: int,
        target_idx: int,
        target_pos: tuple,
        king_pos: tuple,
        square_size: int,
        pos_index: dict,
        own_boards: dict,
        enemy_boards: dict,
        is_white: bool,
    ) -> bool:
        """Nasimuluje tah, zkontroluje šach a vrátí bitboardy do původního stavu."""
        # 1. Zapamatujeme si, jestli na cílovém políčku stojí soupeřova figurka
        captured_key = None
        for key, board in enemy_boards.items():
            if board.get_square(target_idx) == 1:
                captured_key = key
                board.clear_square(target_idx)
                break

        # 2. Dočasně posuneme vlastní figurku
        own_boards[piece_key].clear_square(from_idx)
        own_boards[piece_key].set_square(target_idx)

        # Pokud se hýbe král, kontrolujeme jeho novou pozici
        check_king_pos = target_pos if piece_key == "king" else king_pos
        still_in_check = False
        if check_king_pos is not None:
            still_in_check = self.is_check(
                check_king_pos, square_size, pos_index, own_boards, enemy_boards, is_white
            )

        # 3. Vrátíme desku do původního stavu
        own_boards[piece_key].clear_square(target_idx)
        own_boards[piece_key].set_square(from_idx)
        if captured_key is not None:
            enemy_boards[captured_key].set_square(target_idx)

        return not still_in_check

    def is_checkMate(
        self,
        is_white: bool,
        boards: dict,
        pos_index: dict,
        square_size: int,
    ) -> bool:
        """Vrátí True, pokud je hráč na tahu v šachmatu."""
        own_boards = boards["white"] if is_white else boards["black"]
        enemy_boards = boards["black"] if is_white else boards["white"]

        # 1. Najdeme pozici krále
        king_pos = None
        for pos_key, idx in pos_index.items():
            if own_boards["king"].get_square(idx) == 1:
                king_pos = pos_key
                break

        if king_pos is None:
            return False

        # 2. Pokud král vůbec není v šachu, nemůže to být šachmat
        if not self.is_check(king_pos, square_size, pos_index, own_boards, enemy_boards, is_white):
            return False

        # 3. Projdi všechny vlastní figurky — pokud existuje jediný legální tah, není to mat
        for center, from_idx in pos_index.items():
            piece_type = self.get_piece_type(own_boards, from_idx)
            if piece_type is None:
                continue

            board_key_map = {
                "pawn": "pawns",
                "bishop": "bishops",
                "rook": "rooks",
                "queen": "queens",
                "knight": "knights",
                "king": "king",
            }
            piece_key = board_key_map[piece_type]

            # Zkusíme tahy pro danou figurku
            candidates = []

            if piece_type == "pawn":
                has_moved = from_idx in self.moved_pawns
                moves = 2 if not has_moved else 1
                for i in range(moves):
                    tx = center[0]
                    ty = center[1] - square_size * (i + 1) if is_white else center[1] + square_size * (i + 1)
                    if 0 <= ty < 640:
                        t_idx = pos_index.get((tx, ty))
                        if (
                            t_idx is not None
                            and not self.has_piece(boards["white"], t_idx)
                            and not self.has_piece(boards["black"], t_idx)
                        ):
                            candidates.append(((tx, ty), t_idx))
                        else:
                            break
                offsets = (7, 9) if is_white else (-7, -9)
                from_col = from_idx % 8
                for offset in offsets:
                    c_idx = from_idx + offset
                    c_pos = next((k for k, d in pos_index.items() if d == c_idx), None)
                    if c_pos is not None and abs((c_idx % 8) - from_col) == 1 and self.has_piece(enemy_boards, c_idx):
                        candidates.append((c_pos, c_idx))

            elif piece_type in ("bishop", "rook", "queen"):
                if piece_type == "bishop":
                    directions = [(1, 1), (1, -1), (-1, 1), (-1, -1)]
                elif piece_type == "rook":
                    directions = [(1, 0), (0, 1), (-1, 0), (0, -1)]
                else:
                    directions = [(1, 0), (0, 1), (1, 1), (-1, 0), (0, -1), (1, -1), (-1, 1), (-1, -1)]

                for dx, dy in directions:
                    for step in range(1, 8):
                        tx = center[0] + dx * square_size * step
                        ty = center[1] + dy * square_size * step
                        if not (0 <= tx < 640 and 0 <= ty < 640):
                            break
                        t_idx = pos_index.get((tx, ty))
                        if t_idx is None or self.has_piece(own_boards, t_idx):
                            break
                        candidates.append(((tx, ty), t_idx))
                        
                        if self.has_piece(enemy_boards, t_idx):
                            break

            elif piece_type == "knight":
                for dx, dy in [(2, 1), (2, -1), (-2, 1), (-2, -1), (1, 2), (1, -2), (-1, 2), (-1, -2)]:
                    tx = center[0] + dx * square_size
                    ty = center[1] + dy * square_size
                    if 0 <= tx < 640 and 0 <= ty < 640:
                        t_idx = pos_index.get((tx, ty))
                        if t_idx is not None and not self.has_piece(own_boards, t_idx):
                            candidates.append(((tx, ty), t_idx))

            elif piece_type == "king":
                for dx, dy in [(1, 0), (0, 1), (1, 1), (-1, 0), (0, -1), (-1, 1), (1, -1), (-1, -1)]:
                    tx = center[0] + dx * square_size
                    ty = center[1] + dy * square_size
                    if 0 <= tx < 640 and 0 <= ty < 640:
                        t_idx = pos_index.get((tx, ty))
                        if t_idx is not None and not self.has_piece(own_boards, t_idx):
                            candidates.append(((tx, ty), t_idx))

            for target_pos, target_idx in candidates:
                if self.is_legal_move(
                    piece_key, from_idx, target_idx, target_pos, king_pos,
                    square_size, pos_index, own_boards, enemy_boards, is_white
                ):
                    return False  # Našli jsme únik, takže to není mat

        return True
    def movement(
        self,
        screen,
        piece_type: str,
        center: tuple,
        own_color: tuple,
        is_white: bool,
        boards: dict,
        pos_index: dict,
        selected_circle,
        square_size: int,
        move_indicators: list,
        centers: list,
    ):
        white_boards = boards["white"]
        black_boards = boards["black"]
        own_boards = white_boards if is_white else black_boards
        enemy_boards = black_boards if is_white else white_boards

        board_key_map = {
            "pawn": "pawns",
            "bishop": "bishops",
            "rook": "rooks",
            "queen": "queens",
            "knight": "knights",
            "king": "king",
        }

        target_num = pos_index.get(center)
        from_num = pos_index.get(selected_circle)
        rook_pos = [(0, 625), (625, 625), (0, 25), (625, 25)]
        # 1. Kliknutí na šedý indikátor tahu (provedení tahu)
        if own_color == (165, 165, 165):
            if target_num is None or from_num is None:
                return None

            if piece_type == "pawn":
                self.moved_pawns.discard(from_num)
                self.moved_pawns.add(target_num)

                capture_offsets = (7, 9) if is_white else (-7, -9)
                if target_num - from_num in capture_offsets:
                    self.clear_all(enemy_boards, target_num)

                own_boards["pawns"].set_square(target_num)
                own_boards["pawns"].clear_square(from_num)

            elif piece_type in board_key_map:
                key = board_key_map[piece_type]
                self.clear_all(enemy_boards, target_num)
                own_boards[key].set_square(target_num)
                own_boards[key].clear_square(from_num)

            wbp_text = white_boards["pawns"].return_board().replace(" ", "").replace("\n", "")
            wbb_text = white_boards["bishops"].return_board().replace(" ", "").replace("\n", "")
            wbr_text = white_boards["rooks"].return_board().replace(" ", "").replace("\n", "")
            wbq_text = white_boards["queens"].return_board().replace(" ", "").replace("\n", "")
            wbkn_text = white_boards["knights"].return_board().replace(" ", "").replace("\n", "")
            wbki_text = white_boards["king"].return_board().replace(" ", "").replace("\n", "")

            bbp_text = black_boards["pawns"].return_board().replace(" ", "").replace("\n", "")
            bbb_text = black_boards["bishops"].return_board().replace(" ", "").replace("\n", "")
            bbr_text = black_boards["rooks"].return_board().replace(" ", "").replace("\n", "")
            bbq_text = black_boards["queens"].return_board().replace(" ", "").replace("\n", "")
            bbkn_text = black_boards["knights"].return_board().replace(" ", "").replace("\n", "")
            bbki_text = black_boards["king"].return_board().replace(" ", "").replace("\n", "")

            return (
                bbp_text, bbb_text, wbp_text, wbb_text,
                wbr_text, wbq_text, wbki_text, wbkn_text,
                bbr_text, bbq_text, bbkn_text, bbki_text,
                True,
            )

        # 2. Kliknutí na soupeřovu figurku -> ignoruj
        if (own_color == (255, 255, 255) and not is_white) or (
            own_color == (0, 0, 0) and is_white
        ):
            return None

        # Najdeme pozici vlastního krále
        king_pos = None
        for pos_key, idx in pos_index.items():
            if own_boards["king"].get_square(idx) == 1:
                king_pos = pos_key
                break

        piece_key = board_key_map.get(piece_type)
        from_idx = pos_index.get(center)
        if piece_key is None or from_idx is None:
            return None

        def add_if_legal(target_pos, target_idx):
            if self.is_legal_move(
                piece_key, from_idx, target_idx, target_pos, king_pos,
                square_size, pos_index, own_boards, enemy_boards, is_white
            ):
                move_indicators.append({
                    "Color": (165, 165, 165),
                    "Position": target_pos,
                    "Radius": 13,
                })
                centers.append(target_pos)
                self.peace_that_can_move.append(target_pos)


        # 3. Výpočet možných tahů — PĚŠEC
        if piece_type == "pawn":
            has_moved = from_idx in self.moved_pawns
            moves = 2 if not has_moved else 1

            for i in range(moves):
                target_x = center[0]
                target_y = (
                    center[1] - square_size * (i + 1)
                    if is_white
                    else center[1] + square_size * (i + 1)
                )

                if 0 <= target_y < 640:
                    target_pos = (target_x, target_y)
                    target_index = pos_index.get(target_pos)

                    if (
                        target_index is not None
                        and not self.has_piece(white_boards, target_index)
                        and not self.has_piece(black_boards, target_index)
                    ):
                        add_if_legal(target_pos, target_index)
                    else:
                        break

            # Kontrola braní šikmo pro pěšce
            offsets = (7, 9) if is_white else (-7, -9)
            from_col = from_idx % 8

            for offset in offsets:
                check_index = from_idx + offset
                check_pos = next((k for k, data in pos_index.items() if data == check_index), None)
                check_col = check_index % 8

                if (
                    check_pos is not None
                    and abs(check_col - from_col) == 1
                    and self.has_piece(enemy_boards, check_index)
                ):
                    add_if_legal(check_pos, check_index)

        # 4. Výpočet možných tahů — STŘELEC, VĚŽ a DÁMA
        elif piece_type in ("bishop", "rook", "queen"):
            if piece_type == "bishop":
                directions = [(1, 1), (1, -1), (-1, 1), (-1, -1)]
            elif piece_type == "rook":
                directions = [(1, 0), (0, 1), (-1, 0), (0, -1)]
            else:
                directions = [
                    (1, 0), (0, 1), (1, 1), (-1, 0),
                    (0, -1), (1, -1), (-1, 1), (-1, -1),
                ]

            for dx, dy in directions:
                for step in range(1, 8):
                    target_x = center[0] + dx * square_size * step
                    target_y = center[1] + dy * square_size * step

                    if not (0 <= target_x < 640 and 0 <= target_y < 640):
                        break

                    target_pos = (target_x, target_y)
                    target_index = pos_index.get(target_pos)
                    if target_index is None:
                        break

                    if self.has_piece(own_boards, target_index):
                        break

                    add_if_legal(target_pos, target_index)

                    if (piece_type == "rook"
                        and (from_idx == 8 or from_idx == 0) 
                        and from_idx not in self.moved_rooks):
                            self.moved_rooks.append(from_idx)
                    if self.has_piece(enemy_boards, target_index):
                        break

        # 5. Výpočet možných tahů — JEZDEC
        elif piece_type == "knight":
            knight_moves = [
                (2, 1), (2, -1), (-2, 1), (-2, -1),
                (1, 2), (1, -2), (-1, 2), (-1, -2),
            ]
            for dx, dy in knight_moves:
                target_x = center[0] + dx * square_size
                target_y = center[1] + dy * square_size

                if not (0 <= target_x < 640 and 0 <= target_y < 640):
                    continue

                target_pos = (target_x, target_y)
                target_index = pos_index.get(target_pos)
                if target_index is None or self.has_piece(own_boards, target_index):
                        continue

                add_if_legal(target_pos, target_index)

        # 6. Výpočet možných tahů — KRÁL
        elif piece_type == "king":
            directions = [
                (1, 0), (0, 1), (1, 1), (-1, 0),
                (0, -1), (-1, 1), (1, -1), (-1, -1),
            ]
            castle_result = self.can_castle()
            if castle_result:
                posible_castle_types, posible = castle_result 
            for dx, dy in directions:
                target_x = center[0] + dx * square_size
                target_y = center[1] + dy * square_size

                if not (0 <= target_x < 640 and 0 <= target_y < 640):
                    continue

                target_pos = (target_x, target_y)
                target_index = pos_index.get(target_pos)
                if posible:
                    if "left":
                        castle_pos_result = self.return_castle(king_pos, rook_pos[0], pos_index, boards, is_white, "left")
                        if castle_pos_result is not None:
                            castle_king_pos, rook_pos = castle_pos_result
                            target_pos = castle_king_pos
                    if "right":
                        castle_pos_result = self.return_castle(king_pos, rook_pos[0], pos_index, boards, is_white, "right")
                        if castle_pos_result is not None:
                            castle_king_pos, rook_pos = castle_pos_result
                            target_pos = castle_king_pos
                if target_index is None or self.has_piece(own_boards, target_index):
                    continue
                
                add_if_legal(target_pos, target_index)
                self.king_moved = True

        return None