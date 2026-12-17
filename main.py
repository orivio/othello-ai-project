import time


# -------------------------------------------------------------------------------------
# -------------------__-----------_____----____----____---_----------------------------
# ------------------/  \----/\-----/  _  \--|  _ \--|------| |---------------------------
# -----------------/ __ \__--//\\----| / \ |--| | \ |-|____--| |-----o---------------------
# ----------------/ /--\    /--\\---| \_/ |--| |_/ |-|------| |___------------------------
# ---------------/ /----\__---\\--\_____/--|____/--|____--|_____|-o---------------------
# -------------------------------------------------------------------------------------

class OthelloModel:
    p1 = "B"
    p2 = "W"
    mt = " "

    DIRECTIONS = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1),]

    def __init__(self, size=8):
        self.size = size
        self.grid = [[self.mt for i in range(size)] for j in range(size)]
        self.grid[size//2 -1][size//2 - 1] = self.p2
        self.grid[size//2][size//2] = self.p2
        self.grid[size//2-1][size//2] = self.p1
        self.grid[size//2][size//2-1] = self.p1
        self.current_player = self.p1

    def get_opponent(self, player):
        return self.p2 if player == self.p1 else self.p1

    def _flips_in_direction(self, r, c, dr, dc, player):
        opponent = self.get_opponent(player)
        flips = []
        curr_r = r + dr
        curr_c = c + dc
        while (0 <= curr_r < self.size and 0 <= curr_c < self.size):
            cell = self.grid[curr_r][curr_c]
            if cell == opponent:
                flips.append((curr_r, curr_c))
            elif cell == player:
                return flips
            else:
                return []
            curr_r += dr
            curr_c += dc
        return []

    def get_flips(self,r,c,player=None):
        if player is None:
            player = self.current_player
        if not (0 <= r < self.size and 0 <= c < self.size) or self.grid[r][c] != self.mt:
            return []
        all_flips = []
        for dr, dc in self.DIRECTIONS:
            all_flips.extend(self._flips_in_direction(r, c, dr, dc, player))
        return all_flips

    def get_valid_moves(self, player=None):
        if player is None:
            player = self.current_player
        moves = []
        for r in range(self.size):
            for c in range(self.size):
                if self.grid[r][c] == self.mt and self.get_flips(r, c, player):
                    moves.append((r, c))
        return moves

    def make_move(self, r, c):
        flips = self.get_flips(r, c, self.current_player)
        if not flips:
            return False
        self.grid[r][c] = self.current_player
        for fr, fc in flips:
            self.grid[fr][fc] = self.current_player
        self.current_player = self.get_opponent(self.current_player)
        return True

    def pass_turn(self):
        self.current_player = self.get_opponent(self.current_player)

    def is_game_over(self):
        return not self.get_valid_moves(self.p1) and not self.get_valid_moves(self.p2)

    def get_scores(self):
        return {self.p1: sum(row.count(self.p1) for row in self.grid), self.p2: sum(row.count(self.p2) for row in self.grid)}

    def get_winner(self):
        scores = self.get_scores()
        if scores[self.p1] > scores[self.p2]:
            return self.p1
        if scores[self.p2] > scores[self.p1]:
            return self.p2
        return None

    def clone(self): # use to plug in other bot?
        copy_model = OthelloModel(self.size)
        copy_model.grid = [row[:] for row in self.grid]
        copy_model.current_player = self.current_player
        return copy_model


# -------------------------------------------------------------------------------------
# -----------------\\------//-________-____-\\----------//-----------------------------
# ------------------\\----//----||----|------\\--------//------------------------------
# -------------------\\--//-----||----|____---\\--/\--//---o---------------------------
# --------------------\\//------||----|--------\\//\\//--------------------------------
# ---------------------\/----___||___-|____-----\/--\/-----o---------------------------
# -------------------------------------------------------------------------------------

class ConsoleView:
    def render_board(self, grid, valid_moves=None, scores=None, current_player=None):
        size = len(grid)
        valid_set = set(valid_moves) if valid_moves else set()

        print()
        header="    " + "   ".join(str(c) for c in range(size))
        border="  +" + "---+" * size
        print(header)
        print(border)

        for r in range(size):
            row_cells = []
            for c in range(size):
                cell = grid[r][c]
                if cell == " " and (r, c) in valid_set:
                    row_cells.append("*")
                else:
                    row_cells.append(cell)
            print(f"{r} | "+ " | ".join(row_cells) +" |")
            print(border)
        if scores is not None:
            print(f"Score -> B: {scores['B']}  |  W: {scores['W']}")
        if current_player is not None:
            print(f"Current turn: {current_player} (* = valid move)")

    def prompt_move(self, player, valid_moves):
        valid_set = set(valid_moves)
        while True:
            try:
                raw = input(f"Player {player}, enter move as 'row col' (e.g. 2 3): ").strip()
            except (EOFError, KeyboardInterrupt):
                print("\nInput interrupted. Exiting.")
                raise SystemExit(0)
            parts = raw.replace(",", " ").split()
            if len(parts) == 2 and parts[0].isdigit() and parts[1].isdigit():
                move = (int(parts[0]), int(parts[1]))
                if move in valid_set:
                    return move
            print(f"Invalid move. Legal moves: {valid_moves}")

    def show_message(self, message):
        print(message)

    def show_game_over(self, scores, winner):
        print("\n=== GAME OVER ===")
        print(f"Final Score -> B: {scores['B']}  |  W: {scores['W']}")
        if winner is None:
            print("Result: Draw!")
        else:
            print(f"Winner: {winner}!")


# -------------------------------------------------------------------------------------
# -------------_____-------------------------------------------------------------------
# ------------/-------_____---------_______---____----_____----------------------------
# ------------/------/  _  \--|\--|----|-----|  _ \--/  _  \-||----o-------------------
# -----------|-------| / \ |--|-\-|----|-----| |_//--| / \ |-||--------------'---------
# ------------\------| \_/ |--|--\|----|-----| | \\--| \_/ |-||----o-------------------
# -------------\____-\_____/--|---\----|-----|_|  \\-\_____/-|____---------------------

class HumanAgent:
    def __init__(self, view):
        self.view = view

    def get_move(self, model):
        valid_moves = model.get_valid_moves()
        if not valid_moves:
            return None
        return self.view.prompt_move(model.current_player, valid_moves)

#can copy paste class below (the agent) and it works by itself

class _SearchTimeout(Exception):
    pass

class OthelloAgent:
    """
    64-bit int bitboards
    alpha-beta pruning (of minimax)
    + the stretegic corner weights update if the corner is taken
    """

    WIN_SCORE = 1000
    LOSS_SCORE = -1000
    FULL_MASK = (1<<64)-1

    _popcount = staticmethod(
        int.bit_count if hasattr(int, "bit_count") else lambda x: bin(x).count("1")
    )
    def __init__(self, depth=6, time_limit=None, player=None):
        self.depth = depth
        self.time_limit = time_limit
        self.player = player
        self._deadline = None
        self._check_tick = 0
        self._build_masks()

    def _build_masks(self):
        col_0 = 0
        col_7 = 0
        for r in range(8):
            col_0 |= 1 << (r*8+0)
            col_7 |= 1 << (r*8+7)

        not_col_0 = self.FULL_MASK ^ col_0
        not_col_7 = self.FULL_MASK ^ col_7

        #bit shift (mask applied before the shift)
        # (+1 E, +8 S, +9 SE, +7 SW)
        self._left_dirs = (
            (1, not_col_7),
            (8, self.FULL_MASK),
            (9, not_col_7),
            (7, not_col_0),
        )
        # (-1 W, -8 N, -7 NE, -9 NW)
        self._right_dirs = (
            (1, not_col_0),
            (8, self.FULL_MASK),
            (7, not_col_7),
            (9, not_col_0),
        )

        # base masks: (20), sides (2), middle (1)
        self._corner_mask = 0
        self._side_mask = 0
        self._middle_mask = 0
        for r in range(8):
            for c in range(8):
                bit = 1 << (r*8+c)
                r_edge = r in (0, 7)
                c_edge = c in (0, 7)
                if r_edge and c_edge:
                    self._corner_mask |= bit
                elif r_edge or c_edge:
                    self._side_mask |= bit
                else:
                    self._middle_mask |= bit

        # corner zones: (corner_bit, adjacent_ring_mask, second_ring_mask)
        self._corner_zones = []
        for cr, cc in ((0, 0), (0, 7), (7, 0), (7, 7)):
            corner_bit = 1 << (cr*8+cc)
            ring1 = 0
            ring2 = 0
            for r in range(8):
                for c in range(8):
                    dist = max(abs(r-cr), abs(c-cc))
                    if dist == 1:
                        ring1 |= 1 << (r*8+c)
                    elif dist == 2:
                        ring2 |= 1 << (r*8+c)
            self._corner_zones.append((corner_bit, ring1, ring2))

# board reading:

    def _extract_state(self, state, player=None):
        if hasattr(state, "grid"):
            grid = state.grid
        elif hasattr(state, "board"):
            grid = state.board
        else:
            grid = state

        if player is None:
            if hasattr(state, "current_player"):
                player = state.current_player
            elif hasattr(state, "turn"):
                player = state.turn
            else:
                player = self.player

        return grid, player

    def _board_to_bitboards(self, grid, my_piece):
        my_bits = 0
        opp_bits = 0
        mt_tokens = (" ", "", ".", 0, None)

        for r in range(8):
            row = grid[r]
            base = r*8
            for c in range(8):
                cell = row[c]
                if cell == my_piece:
                    my_bits |= 1 << (base + c)
                elif cell not in mt_tokens:
                    opp_bits |= 1 << (base + c)

        return my_bits, opp_bits

    @staticmethod
    def _bit_to_coord(bit):
        idx = bit.bit_length() - 1
        return (idx // 8, idx % 8)

#bitboard operations:

    def _get_valid_moves_mask(self, me, opp): # 64 bit mask with legal moves
        mt = (~(me | opp)) & self.FULL_MASK
        moves = 0

        for shift, mask in self._left_dirs: #opponent pieces i need to check towards
            candidates = ((me & mask) << shift) & opp
            while candidates:
                step = ((candidates & mask) << shift) & self.FULL_MASK
                moves |= step & mt
                candidates = step & opp

        for shift, mask in self._right_dirs:
            candidates = ((me & mask) >> shift) & opp
            while candidates:
                step = (candidates & mask) >> shift
                moves |= step & mt
                candidates = step & opp

        return moves

    def _apply_move(self, me, opp, move_bit):
        flips = 0

        for shift, mask in self._left_dirs:
            line = 0
            curr = ((move_bit & mask) << shift) & self.FULL_MASK
            while curr and (curr & opp):
                line |= curr
                curr = ((curr & mask) << shift) & self.FULL_MASK
            if curr & me:
                flips |= line

        for shift, mask in self._right_dirs:
            line = 0
            curr = (move_bit & mask) >> shift
            while curr and (curr & opp):
                line |= curr
                curr = (curr & mask) >> shift
            if curr & me:
                flips |= line

        return (me | move_bit | flips), (opp ^ flips)

    def _order_moves(self, moves_mask, occupied, preferred_move=0):
        uncaptured_r1 = 0
        uncaptured_r2 = 0
        for c_bit, r1, r2 in self._corner_zones:
            if not (occupied & c_bit):
                uncaptured_r1 |= r1
                uncaptured_r2 |= r2

        scored = []
        m = moves_mask
        while m:
            bit = m & -m
            m ^= bit

            if bit == preferred_move:
                priority = 1000
            elif bit & self._corner_mask:
                priority = 20
            elif bit & uncaptured_r1:
                priority = -10
            elif bit & uncaptured_r2:
                priority = 6
            elif bit & self._side_mask:
                priority = 2
            else:
                priority = 1

            scored.append((priority, bit))

        scored.sort(key=lambda item: item[0], reverse=True)
        return [bit for _, bit in scored]

    #         hueristic eval, and scoring

    def _terminal_score(self, my_bits, opp_bits):
        my_count = self._popcount(my_bits)
        opp_count = self._popcount(opp_bits)
        if my_count > opp_count:
            return self.WIN_SCORE
        if my_count < opp_count:
            return self.LOSS_SCORE
        return 0

    def _evaluate(self, my_bits, opp_bits):
        #   Corner captured: corners = 20, sides = 2, middle = 1
        #   Corner uncaptured:
        #       adjacent ring (distance 1) score -= 10
        #       next ring (distance 2)      score += 4

        pop = self._popcount

        score = (
            20*(pop(my_bits & self._corner_mask) - pop(opp_bits & self._corner_mask))
            +2*(pop(my_bits & self._side_mask) - pop(opp_bits & self._side_mask))
            +1*(pop(my_bits & self._middle_mask) - pop(opp_bits & self._middle_mask))
        )

        occupied = my_bits | opp_bits
        for corner_bit, ring1, ring2 in self._corner_zones:
            if not (occupied & corner_bit):
                score -= 10 * (pop(my_bits & ring1) - pop(opp_bits & ring1))
                score += 4 * (pop(my_bits & ring2) - pop(opp_bits & ring2))

        return score

# alpha beta
    def _check_time(self):
        if self._deadline is not None:
            self._check_tick += 1
            if (self._check_tick & 1023) == 0 and time.perf_counter() >= self._deadline:
                raise _SearchTimeout()

    def _alphabeta(self, my_bits, opp_bits, depth, alpha, beta, is_maximizing):
        self._check_time()

        occupied = my_bits | opp_bits
        if occupied == self.FULL_MASK or my_bits == 0 or opp_bits == 0:
            return self._terminal_score(my_bits, opp_bits)

        if depth == 0:
            return self._evaluate(my_bits, opp_bits)

        if is_maximizing:
            moves_mask = self._get_valid_moves_mask(my_bits, opp_bits)
            if moves_mask == 0:
                if self._get_valid_moves_mask(opp_bits, my_bits) == 0:
                    return self._terminal_score(my_bits, opp_bits)
                # if a pass is forced keep alpha/beta unchanged
                return self._alphabeta(my_bits, opp_bits, depth-1, alpha, beta, False)

            best_score = -float("inf")
            for move_bit in self._order_moves(moves_mask, occupied):
                new_me, new_opp = self._apply_move(my_bits, opp_bits, move_bit)
                score = self._alphabeta(new_me, new_opp, depth-1, alpha, beta, False)
                if score > best_score:
                    best_score = score
                if best_score > alpha:
                    alpha = best_score
                if beta <= alpha:
                    break
            return best_score

        else:
            moves_mask = self._get_valid_moves_mask(opp_bits, my_bits)
            if moves_mask == 0:
                if self._get_valid_moves_mask(my_bits, opp_bits) == 0:
                    return self._terminal_score(my_bits, opp_bits)
                # if forced pass keep alpha+beta unchanged
                return self._alphabeta(my_bits, opp_bits, depth - 1, alpha, beta, True)

            best_score = float("inf")
            for move_bit in self._order_moves(moves_mask, occupied):
                new_opp, new_me = self._apply_move(opp_bits, my_bits, move_bit)
                score = self._alphabeta(new_me, new_opp, depth - 1, alpha, beta, True)
                if score < best_score:
                    best_score = score
                if best_score < beta:
                    beta = best_score
                if beta <= alpha:
                    break
            return best_score

    def get_move(self, state, player=None):
        # will taken something like OthelloModel or a raw 8x8 list 
        # returns (row, col) or None if no legal move

        grid, my_piece = self._extract_state(state, player)
        my_bits, opp_bits = self._board_to_bitboards(grid, my_piece)

        moves_mask = self._get_valid_moves_mask(my_bits, opp_bits)
        if moves_mask == 0:
            return None

        if (moves_mask & (moves_mask - 1)) == 0:
            return self._bit_to_coord(moves_mask)

        self._check_tick = 0
        if self.time_limit is not None:
            buffer = 0.05 if self.time_limit > 0.15 else self.time_limit * 0.1
            self._deadline = time.perf_counter() + max(0.005, self.time_limit - buffer)
        else:
            self._deadline = None

        occupied = my_bits | opp_bits
        ordered_moves = self._order_moves(moves_mask, occupied)
        best_move = ordered_moves[0]

        try:
            for current_depth in range(1, self.depth + 1):
                root_moves = self._order_moves(moves_mask, occupied, preferred_move=best_move)
                alpha = -float("inf")
                beta = float("inf")
                depth_best_score = -float("inf")
                depth_best_move = root_moves[0]

                for move_bit in root_moves:
                    new_me, new_opp = self._apply_move(my_bits, opp_bits, move_bit)
                    score = self._alphabeta(
                        new_me, new_opp, current_depth - 1, alpha, beta, False
                    )
                    if score > depth_best_score:
                        depth_best_score = score
                        depth_best_move = move_bit
                    if depth_best_score > alpha:
                        alpha = depth_best_score

                best_move = depth_best_move
                if depth_best_score >= self.WIN_SCORE:
                    break
        except _SearchTimeout:
            pass

        return self._bit_to_coord(best_move)


#control
class OthelloController:
    def __init__(self, model, view, agents):
        self.model = model
        self.view = view
        self.agents = agents

    def run(self):
        while not self.model.is_game_over():
            player = self.model.current_player
            valid_moves = self.model.get_valid_moves(player)

            self.view.render_board(
                self.model.grid,
                valid_moves=valid_moves,
                scores=self.model.get_scores(),
                current_player=player,
            )

            if not valid_moves:
                self.view.show_message(f"No legal moves for {player}. Passing turn.")
                self.model.pass_turn()
                continue

            move = self.agents[player].get_move(self.model)
            if move is None or not self.model.make_move(*move):
                self.view.show_message(f"Player {player} returned illegal move {move}. Forfeiting turn.")
                self.model.pass_turn()
            else:
                self.view.show_message(f"Player {player} played {move}")

        self.view.render_board(self.model.grid, scores=self.model.get_scores())
        self.view.show_game_over(self.model.get_scores(), self.model.get_winner())


# run

def main():
    AI_DEPTH = 10
    AI_TIME_LIMIT = 2.0  # Set to None to always finish the exact AI_DEPTH

    model = OthelloModel()
    view = ConsoleView()

    print("Othello Console")
    print("1. Human (B) vs AI (W)")
    print("2. AI (B) vs Human (W)")
    print("3. AI (B) vs AI (W)")
    try:
        choice = input("Choose mode (1/2/3): ").strip()
    except (EOFError, KeyboardInterrupt):
        print("\nInput interrupted. Exiting.")
        return

    if choice == "2":
        agents = {
            "B": OthelloAgent(depth=AI_DEPTH, time_limit=AI_TIME_LIMIT, player="B"),
            "W": HumanAgent(view),
        }
    elif choice == "3":
        agents = {
            "B": OthelloAgent(depth=AI_DEPTH, time_limit=AI_TIME_LIMIT, player="B"),
            "W": OthelloAgent(depth=AI_DEPTH, time_limit=AI_TIME_LIMIT, player="W"),
        }
    else:
        agents = {
            "B": HumanAgent(view),
            "W": OthelloAgent(depth=AI_DEPTH, time_limit=AI_TIME_LIMIT, player="W"),
        }

    controller = OthelloController(model, view, agents)
    controller.run()


if __name__ == "__main__":
    main()
