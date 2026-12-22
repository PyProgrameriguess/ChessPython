class MainLogic:
    def __init__(self):
        self.moved_pawns = set()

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
        white_pawns = boards["white"]["pawns"]
        black_pawns = boards["black"]["pawns"]

        target_num = pos_index.get(center)
        from_num = pos_index.get(selected_circle)

        # 1. Kliknutí na šedý indikátor tahu (provedení tahu)
        if own_color == (165, 165, 165):
            print(f"target num: {target_num}, from num: {from_num}")

            if target_num is not None and from_num is not None:
                self.moved_pawns.discard(from_num)
                self.moved_pawns.add(target_num)

                if is_white:
                    if from_num + 7 == target_num or from_num + 9 == target_num:
                        print(f"Pawn {from_num} takes pawn {target_num}")
                        black_pawns.clear_square(target_num)
                    white_pawns.set_square(target_num)
                    white_pawns.clear_square(from_num)
                else:
                    if from_num - 7 == target_num or from_num - 9 == target_num:
                        print(f"Pawn {from_num} takes pawn {target_num}")
                        white_pawns.clear_square(target_num)
                    black_pawns.set_square(target_num)
                    black_pawns.clear_square(from_num)

                bbp_text = black_pawns.return_board().replace(" ", "").replace("\n", "")
                wbp_text = white_pawns.return_board().replace(" ", "").replace("\n", "")
                return bbp_text, wbp_text, True

            return None

        # 2. Kliknutí na figurku (zobrazení možných tahů)
        if (own_color == (255, 255, 255) and not is_white) or (
            own_color == (0, 0, 0) and is_white
        ):
            return None

        # Pohyb dopředu (o 1 nebo 2 políčka)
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

                # Kontrola přímo přes bitboard (spolehlivější než screen.get_at)
                if (
                    target_index is not None
                    and white_pawns.get_square(target_index) == 0
                    and black_pawns.get_square(target_index) == 0
                ):
                    move_indicators.append({
                        "Color": (165, 165, 165),
                        "Position": target_pos,
                        "Radius": 13,
                    })
                    centers.append(target_pos)
                else:
                    break

        # Kontrola braní šikmo s ochranou proti přetečení přes okraj desky
        index = pos_index.get(center)
        if index is not None:
            enemy_board = black_pawns if is_white else white_pawns
            offsets = (7, 9) if is_white else (-7, -9)
            from_col = index % 8

            for offset in offsets:
                check_index = index + offset
                check_pos = next((k for k, data in pos_index.items() if data == check_index), None)
                check_col = check_index % 8

                if (
                    check_pos is not None
                    and abs(check_col - from_col) == 1
                    and enemy_board.get_square(check_index) == 1
                ):
                    move_indicators.append({
                        "Color": (165, 165, 165),
                        "Position": check_pos,
                        "Radius": 13,
                    })
                    centers.append(check_pos)

        return None