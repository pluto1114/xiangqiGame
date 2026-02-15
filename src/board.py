from .constants import *
from .piece import Piece

class Board:
    def __init__(self):
        self.board = [[None for _ in range(COLS)] for _ in range(ROWS)]
        self.red_pieces = []
        self.black_pieces = []
        self.winner = None
        self._init_pieces()
        self.history = [] # Stack of (piece, start_pos, end_pos, captured_piece)

    def _init_pieces(self):
        # Black pieces (Top)
        self._create_piece(0, 0, BLACK_SIDE, "车")
        self._create_piece(0, 1, BLACK_SIDE, "马")
        self._create_piece(0, 2, BLACK_SIDE, "象")
        self._create_piece(0, 3, BLACK_SIDE, "士")
        self._create_piece(0, 4, BLACK_SIDE, "将")
        self._create_piece(0, 5, BLACK_SIDE, "士")
        self._create_piece(0, 6, BLACK_SIDE, "象")
        self._create_piece(0, 7, BLACK_SIDE, "马")
        self._create_piece(0, 8, BLACK_SIDE, "车")
        self._create_piece(2, 1, BLACK_SIDE, "炮")
        self._create_piece(2, 7, BLACK_SIDE, "炮")
        for c in range(0, 9, 2):
            self._create_piece(3, c, BLACK_SIDE, "卒")

        # Red pieces (Bottom)
        self._create_piece(9, 0, RED_SIDE, "车")
        self._create_piece(9, 1, RED_SIDE, "马")
        self._create_piece(9, 2, RED_SIDE, "相")
        self._create_piece(9, 3, RED_SIDE, "仕")
        self._create_piece(9, 4, RED_SIDE, "帅")
        self._create_piece(9, 5, RED_SIDE, "仕")
        self._create_piece(9, 6, RED_SIDE, "相")
        self._create_piece(9, 7, RED_SIDE, "马")
        self._create_piece(9, 8, RED_SIDE, "车")
        self._create_piece(7, 1, RED_SIDE, "炮")
        self._create_piece(7, 7, RED_SIDE, "炮")
        for c in range(0, 9, 2):
            self._create_piece(6, c, RED_SIDE, "兵")

    def _create_piece(self, row, col, color, name):
        # Correcting the typo in Red Elephant/Advisor naming in init if any
        # Red: 相 (Elephant), 仕 (Advisor)
        # Black: 象 (Elephant), 士 (Advisor)
        # My init code had some mix up in previous turn, fixing it here
        # Red row 9: 车 马 相 仕 帅 仕 相 马 车
        piece = Piece(row, col, color, name)
        self.board[row][col] = piece
        if color == RED_SIDE:
            self.red_pieces.append(piece)
        else:
            self.black_pieces.append(piece)

    def move(self, piece, row, col):
        # Record history for undo
        prev_row, prev_col = piece.row, piece.col
        target = self.board[row][col]
        
        self.history.append((piece, prev_row, prev_col, target))

        # Remove piece from old position
        self.board[prev_row][prev_col] = None
        
        # Capture
        if target:
            if target.color == RED_SIDE:
                if target in self.red_pieces: self.red_pieces.remove(target)
            else:
                if target in self.black_pieces: self.black_pieces.remove(target)
            
            if target.name_zh in ["将", "帅"]:
                self.winner = piece.color

        # Move piece
        piece.move(row, col)
        self.board[row][col] = piece

    def undo_move(self):
        if not self.history:
            return
        
        piece, prev_row, prev_col, captured_piece = self.history.pop()
        
        # Current pos
        curr_row, curr_col = piece.row, piece.col
        self.board[curr_row][curr_col] = None # Remove from current
        
        # Restore piece to old pos
        piece.move(prev_row, prev_col)
        self.board[prev_row][prev_col] = piece
        
        # Restore captured piece
        if captured_piece:
            self.board[curr_row][curr_col] = captured_piece
            if captured_piece.color == RED_SIDE:
                self.red_pieces.append(captured_piece)
            else:
                self.black_pieces.append(captured_piece)
            self.winner = None # Reset winner if we undid the winning move

    def get_piece(self, row, col):
        if 0 <= row < ROWS and 0 <= col < COLS:
            return self.board[row][col]
        return None
    
    def get_valid_moves(self, piece):
        moves = []
        r, c = piece.row, piece.col
        
        # Helper to check bounds and friendly fire
        def add_move(nr, nc):
            if 0 <= nr < ROWS and 0 <= nc < COLS:
                target = self.board[nr][nc]
                if target is None or target.color != piece.color:
                    moves.append((nr, nc))
                    return True # Continue sliding
                else:
                    return False # Blocked by friendly
            return False # Out of bounds

        name = piece.name_zh
        
        # --- Basic Move Generation ---
        potential_moves = []
        
        if name in ["车"]: # Rook
            directions = [(0, 1), (0, -1), (1, 0), (-1, 0)]
            for dr, dc in directions:
                nr, nc = r + dr, c + dc
                while 0 <= nr < ROWS and 0 <= nc < COLS:
                    target = self.board[nr][nc]
                    if target is None:
                        potential_moves.append((nr, nc))
                    else:
                        if target.color != piece.color:
                            potential_moves.append((nr, nc))
                        break
                    nr += dr
                    nc += dc
                    
        elif name in ["马"]: # Knight
            knight_moves = [
                (-2, -1, -1, 0), (-2, 1, -1, 0), # Up
                (2, -1, 1, 0), (2, 1, 1, 0),     # Down
                (-1, -2, 0, -1), (1, -2, 0, -1), # Left
                (-1, 2, 0, 1), (1, 2, 0, 1)      # Right
            ]
            for dr, dc, lr, lc in knight_moves:
                nr, nc = r + dr, c + dc
                leg_r, leg_c = r + lr, c + lc
                if 0 <= nr < ROWS and 0 <= nc < COLS:
                    if self.board[leg_r][leg_c] is None: # No leg blocking
                        target = self.board[nr][nc]
                        if target is None or target.color != piece.color:
                            potential_moves.append((nr, nc))

        elif name in ["相", "象"]: # Elephant
            directions = [(-2, -2), (-2, 2), (2, -2), (2, 2)]
            for dr, dc in directions:
                nr, nc = r + dr, c + dc
                eye_r, eye_c = r + dr//2, c + dc//2
                
                # Boundary check
                if piece.color == RED_SIDE and nr < 5: continue
                if piece.color == BLACK_SIDE and nr > 4: continue
                
                if 0 <= nr < ROWS and 0 <= nc < COLS:
                    if self.board[eye_r][eye_c] is None: # No eye blocking
                        target = self.board[nr][nc]
                        if target is None or target.color != piece.color:
                            potential_moves.append((nr, nc))

        elif name in ["士", "仕"]: # Advisor
            directions = [(-1, -1), (-1, 1), (1, -1), (1, 1)]
            for dr, dc in directions:
                nr, nc = r + dr, c + dc
                if 3 <= nc <= 5:
                    if (piece.color == BLACK_SIDE and 0 <= nr <= 2) or \
                       (piece.color == RED_SIDE and 7 <= nr <= 9):
                        target = self.board[nr][nc]
                        if target is None or target.color != piece.color:
                            potential_moves.append((nr, nc))

        elif name in ["将", "帅"]: # King
            directions = [(0, 1), (0, -1), (1, 0), (-1, 0)]
            for dr, dc in directions:
                nr, nc = r + dr, c + dc
                if 3 <= nc <= 5:
                    if (piece.color == BLACK_SIDE and 0 <= nr <= 2) or \
                       (piece.color == RED_SIDE and 7 <= nr <= 9):
                        target = self.board[nr][nc]
                        if target is None or target.color != piece.color:
                            potential_moves.append((nr, nc))

        elif name in ["炮"]: # Cannon
            directions = [(0, 1), (0, -1), (1, 0), (-1, 0)]
            for dr, dc in directions:
                nr, nc = r + dr, c + dc
                platform_found = False
                while 0 <= nr < ROWS and 0 <= nc < COLS:
                    target = self.board[nr][nc]
                    if not platform_found:
                        if target is None:
                            potential_moves.append((nr, nc))
                        else:
                            platform_found = True
                    else:
                        if target is not None:
                            if target.color != piece.color:
                                potential_moves.append((nr, nc))
                            break # Hit something after platform
                    nr += dr
                    nc += dc

        elif name in ["兵", "卒"]: # Pawn
            forward = -1 if piece.color == RED_SIDE else 1
            # Forward
            nr, nc = r + forward, c
            if 0 <= nr < ROWS and 0 <= nc < COLS:
                target = self.board[nr][nc]
                if target is None or target.color != piece.color:
                    potential_moves.append((nr, nc))
            
            # Sideways
            crossed_river = False
            if piece.color == RED_SIDE and r <= 4: crossed_river = True
            if piece.color == BLACK_SIDE and r >= 5: crossed_river = True
            
            if crossed_river:
                for side in [-1, 1]:
                    nr, nc = r, c + side
                    if 0 <= nr < ROWS and 0 <= nc < COLS:
                        target = self.board[nr][nc]
                        if target is None or target.color != piece.color:
                            potential_moves.append((nr, nc))

        # --- Check for Flying General and Self-Check ---
        # Filter moves that leave King in check or cause Flying General
        valid_moves = []
        for move in potential_moves:
            nr, nc = move
            
            # Simulate move
            # We can use undo_move, but we need to be careful not to mess up history stack if we are in AI search?
            # AI search uses board.move() which pushes to history.
            # Here we are just generating moves.
            # We can manually modify the board to simulate.
            
            original_target = self.board[nr][nc]
            self.board[r][c] = None
            self.board[nr][nc] = piece
            piece.row, piece.col = nr, nc
            
            # Temporarily remove captured piece from list if any
            captured = None
            if original_target:
                if original_target.color == RED_SIDE:
                    if original_target in self.red_pieces:
                        self.red_pieces.remove(original_target)
                        captured = (original_target, RED_SIDE)
                else:
                    if original_target in self.black_pieces:
                        self.black_pieces.remove(original_target)
                        captured = (original_target, BLACK_SIDE)

            if not self.is_flying_general() and not self.is_in_check(piece.color):
                valid_moves.append(move)

            # Restore
            if captured:
                p, col_side = captured
                if col_side == RED_SIDE: self.red_pieces.append(p)
                else: self.black_pieces.append(p)
            
            self.board[nr][nc] = original_target
            self.board[r][c] = piece
            piece.row, piece.col = r, c
            
        return valid_moves

    def find_king(self, color):
        pieces = self.red_pieces if color == RED_SIDE else self.black_pieces
        for p in pieces:
            if p.name_zh in ["将", "帅"]:
                return p
        return None

    def is_flying_general(self):
        # Check if Kings are on same column with no pieces in between
        red_king = self.find_king(RED_SIDE)
        black_king = self.find_king(BLACK_SIDE)
        
        if not red_king or not black_king:
            return False # Should not happen unless game over
            
        if red_king.col != black_king.col:
            return False
            
        # Check pieces in between
        # Red is at bottom (higher row index), Black at top (lower row index)
        # Iterate from Black row + 1 to Red row - 1
        start = min(red_king.row, black_king.row) + 1
        end = max(red_king.row, black_king.row)
        
        for r in range(start, end):
            if self.board[r][red_king.col] is not None:
                return False # Obstructed
                
        return True # Flying General!

    def is_in_check(self, color):
        # Check if 'color' King is under attack
        king = self.find_king(color)
        if not king: return True # Lost king = Checkmated effectively
        
        opponent_color = RED_SIDE if color == BLACK_SIDE else BLACK_SIDE
        opponent_pieces = self.red_pieces if opponent_color == RED_SIDE else self.black_pieces
        
        # We need to check if any opponent piece can attack the King
        # We can't use get_valid_moves recursively because it calls this function -> infinite loop
        # So we need a simplified "can_attack(piece, target_r, target_c)" function
        # Or just reimplement basic attack logic here
        
        kr, kc = king.row, king.col
        
        for p in opponent_pieces:
            # Check if p can move to (kr, kc)
            # Basic logic only (no self-check check)
            if self.can_attack(p, kr, kc):
                return True
        return False

    def can_attack(self, piece, tr, tc):
        # Simplified move logic checking if piece can hit (tr, tc)
        r, c = piece.row, piece.col
        name = piece.name_zh
        
        if name in ["车", "将", "帅"]: # Rook/King (King can help check in flying general, but here we mean normal move)
            # King normal move is 1 step, but for check logic, flying general is handled separately or by is_flying_general
            # But wait, is_in_check is called to prevent self-check.
            # Does opponent King attack my King? Only by Flying General.
            # Flying General is handled by is_flying_general().
            # So here we only check standard moves.
            # But wait, standard Xiangqi rules: King cannot face King.
            # So if I make a move that exposes my King to opponent King, it is illegal.
            # My logic: is_flying_general() returns True if they face each other.
            # And valid_moves filters out moves where is_flying_general() is True.
            # So we don't need to check King attack here?
            # Actually, standard "can this piece capture King" for other pieces.
            if name in ["将", "帅"]: return False # Handled by flying general check
            
            if r == tr: # Same row
                step = 1 if c < tc else -1
                for k in range(c + step, tc, step):
                    if self.board[r][k] is not None: return False
                return True
            if c == tc: # Same col
                step = 1 if r < tr else -1
                for k in range(r + step, tr, step):
                    if self.board[k][c] is not None: return False
                return True
                
        elif name in ["马"]:
            if abs(r - tr) == 2 and abs(c - tc) == 1:
                leg_r = r + (1 if tr > r else -1)
                if self.board[leg_r][c] is None: return True
            if abs(r - tr) == 1 and abs(c - tc) == 2:
                leg_c = c + (1 if tc > c else -1)
                if self.board[r][leg_c] is None: return True
                
        elif name in ["炮"]:
            if r == tr:
                count = 0
                step = 1 if c < tc else -1
                for k in range(c + step, tc, step):
                    if self.board[r][k] is not None: count += 1
                if count == 1: return True # Need 1 platform
            if c == tc:
                count = 0
                step = 1 if r < tr else -1
                for k in range(r + step, tr, step):
                    if self.board[k][c] is not None: count += 1
                if count == 1: return True

        elif name in ["兵", "卒"]:
            forward = -1 if piece.color == RED_SIDE else 1
            # Check if forward 1 step reaches target
            if r + forward == tr and c == tc: return True
            # Check side
            if r == tr and abs(c - tc) == 1:
                # Must have crossed river
                if piece.color == RED_SIDE and r <= 4: return True
                if piece.color == BLACK_SIDE and r >= 5: return True

        # Elephant/Advisor cannot attack King (King in palace) usually?
        # Elephant cannot cross river, King is in palace.
        # Advisor in palace. Can attack King?
        # If King is in palace, Advisor can attack if in same palace?
        # Yes.
        elif name in ["士", "仕"]:
             if abs(r - tr) == 1 and abs(c - tc) == 1:
                 # Palaces are fixed, boundaries checked implicitly by board setup
                 return True
                 
        return False
        
    def is_checkmate(self, color):
        # If in check, and no valid moves -> Checkmate
        if not self.is_in_check(color):
            return False # Not in check, so not checkmate (could be stalemate)
            
        pieces = self.red_pieces if color == RED_SIDE else self.black_pieces
        for p in pieces:
            if self.get_valid_moves(p):
                return False # Can move something
        return True

    def is_stalemate(self, color):
        # Not in check, but no valid moves
        if self.is_in_check(color):
            return False
            
        pieces = self.red_pieces if color == RED_SIDE else self.black_pieces
        for p in pieces:
            if self.get_valid_moves(p):
                return False
        return True

    def check_rules(self, color):
        """
        Check for 3-fold repetition or Long Catch (Perpetual Chase).
        Returns:
            0: Normal
            1: Repetition Draw
            2: Long Chase (Loss for current player 'color' if they are chasing)
        """
        if len(self.history) < 8: return 0
        
        # 1. Repetition Detection
        # Simple hash or state comparison
        # History stores (piece, sr, sc, target). 
        # We need to reconstruct board states or check move sequence patterns.
        # "Same position" means all pieces are in same place and same turn.
        # Checking last 8 moves for A-B-A-B pattern
        
        # A simple check: if last move reverses previous move by opponent? No.
        # Repetition is: A moves P1->X, B moves P2->Y, A moves P1->Z (or X), B moves P2->W (or Y)...
        # If the board state repeats 3 times.
        
        # Since we don't store full board hashes, we can check if recent moves are repetitive.
        # e.g. [A:P1->X, B:P2->Y, A:P1->old, B:P2->old] -> 2 reps
        
        # Let's look at last 8 moves (4 rounds)
        # moves[-1] is last move (by opponent of 'color').
        # moves[-2] is 'color's last move.
        # If moves[-1] == moves[-5] and moves[-2] == moves[-6] ...
        # Simplified 3-fold repetition check on moves (not full state, but close enough for single piece rep)
        
        last_move = self.history[-1] # Opponent
        my_last = self.history[-2]   # Me
        
        if len(self.history) >= 10:
            # Check pattern A B A B A
            # -1 vs -5 vs -9
            # -2 vs -6 vs -10
            
            m1 = self.history[-1]
            m5 = self.history[-5]
            m9 = self.history[-9]
            
            m2 = self.history[-2]
            m6 = self.history[-6]
            m10 = self.history[-10]
            
            def is_same_move(m_a, m_b):
                # (piece, sr, sc, target)
                # piece object is same, and start pos is same?
                # Actually, if A moves P->X, then next time A moves P->X, start pos must be same.
                # history records (piece, prev_r, prev_c, target).
                # To be same move, piece and prev_r/c and current r/c must match.
                # piece.row/col is current.
                # But in history, we only know where it came FROM.
                # Wait, if history[-1] and history[-5] are same move:
                # The piece must be the same object.
                # The FROM pos must be same.
                # The TO pos (where it is now, or was before next move) must be same.
                
                # Simplified: compare piece and from_pos. 
                # If piece matches and from_pos matches, it's likely same move if sequence repeats.
                return m_a[0] == m_b[0] and m_a[1] == m_b[1] and m_a[2] == m_b[2]

            if is_same_move(m1, m5) and is_same_move(m1, m9) and \
               is_same_move(m2, m6) and is_same_move(m2, m10):
                   
                # Repetition Detected!
                # Now distinguish Draw vs Long Chase.
                # "color" is the player about to move (or who just moved? this func called by game logic)
                # Usually we check after a move.
                
                # If we are checking for the player who JUST moved (to see if they caused repetition):
                # Let's say check_rules is called in change_turn for the player who finished turn.
                
                # Check for "Long Chase" (Perpetual Chase)
                # If 'color' (who just moved) was chasing an unprotected piece?
                # This is hard to detect perfectly without analyzing "is unprotected".
                # Simplified rule: 
                # If checking/chasing -> Loss. 
                # If idle -> Draw.
                
                # For now, return Draw (1) generally, unless we detect "Check".
                # If 'color' is constantly checking the King, it's "Long Check" -> Loss.
                
                if self.is_in_check(RED_SIDE if color == BLACK_SIDE else BLACK_SIDE):
                    return 2 # Long Check -> Loss for current player
                
                # TODO: Implement "Chase" detection (attacking a piece that moves away)
                # This requires analyzing if the move 'attacks' something.
                
                return 1 # Default to Draw for repetition

        return 0
