class MainLogic:
    def __init__(self):
        self.moved_pawns = set()
        self.promotion_squares = [range(0, 8), range(56, 64)]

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
        # 1. Rovné a diagonální směry (věž, střelec, dáma, král, pěšec)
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
                    break  # Vlastní figurka kryje krále

                if self.has_piece(enemy_boards, target_index):
                    enemy_type = self.get_piece_type(enemy_boards, target_index)
                    if is_diagonal and enemy_type in ("bishop", "queen"):
                        return True
                    if not is_diagonal and enemy_type in ("rook", "queen"):
                        return True
                    if step == 1 and enemy_type == "king":
                        return True

                    # Pěšec ohrožuje šikmo o 1 políčko ze správného směru
                    pawn_dy = -1 if is_white else 1
                    if step == 1 and is_diagonal and dy == pawn_dy and enemy_type == "pawn":
                        return True
                    break  # Jiná soupeřova figurka blokuje další pohled

        # 2. Kontrola šachu od soupeřova jezdce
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

        # 1. Kliknutí na šedý indikátor tahu (provedení tahu)
        if own_color == (165, 165, 165):
            if target_num is None or from_num is None:
                return None

            if piece_type == "pawn":
                self.moved_pawns.discard(from_num)
                self.moved_pawns.add(target_num)

                # Braní šikmo pěšcem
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

            # Vrátíme aktualizované texty všech bitboardů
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

        # Kontrola, zda je vlastní král v šachu
        king_pos = None
        for pos_key, idx in pos_index.items():
            if own_boards["king"].get_square(idx) == 1:
                king_pos = pos_key
                break

        if king_pos is not None and self.is_check(
            king_pos, square_size, pos_index, own_boards, enemy_boards, is_white
        ):
            print("CHECK!")

        # 3. Výpočet možných tahů — PĚŠEC
        if piece_type == "pawn":
            has_moved = target_num in self.moved_pawns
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
                        move_indicators.append({
                            "Color": (165, 165, 165),
                            "Position": target_pos,
                            "Radius": 13,
                        })
                        centers.append(target_pos)
                    else:
                        break

            # Kontrola braní šikmo pro pěšce
            index = pos_index.get(center)
            if index is not None:
                offsets = (7, 9) if is_white else (-7, -9)
                from_col = index % 8

                for offset in offsets:
                    check_index = index + offset
                    check_pos = next((k for k, data in pos_index.items() if data == check_index), None)
                    check_col = check_index % 8

                    if (
                        check_pos is not None
                        and abs(check_col - from_col) == 1
                        and self.has_piece(enemy_boards, check_index)
                    ):
                        move_indicators.append({
                            "Color": (165, 165, 165),
                            "Position": check_pos,
                            "Radius": 13,
                        })
                        centers.append(check_pos)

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

                    move_indicators.append({
                        "Color": (165, 165, 165),
                        "Position": target_pos,
                        "Radius": 13,
                    })
                    centers.append(target_pos)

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

                move_indicators.append({
                    "Color": (165, 165, 165),
                    "Position": target_pos,
                    "Radius": 13,
                })
                centers.append(target_pos)

        # 6. Výpočet možných tahů — KRÁL
        elif piece_type == "king":
            directions = [
                (1, 0), (0, 1), (1, 1), (-1, 0),
                (0, -1), (-1, 1), (1, -1), (-1, -1),
            ]
            for dx, dy in directions:
                target_x = center[0] + dx * square_size
                target_y = center[1] + dy * square_size

                if not (0 <= target_x < 640 and 0 <= target_y < 640):
                    continue

                target_pos = (target_x, target_y)
                target_index = pos_index.get(target_pos)
                if target_index is None or self.has_piece(own_boards, target_index):
                    continue

                move_indicators.append({
                    "Color": (165, 165, 165),
                    "Position": target_pos,
                    "Radius": 13,
                })
                centers.append(target_pos)

        return None