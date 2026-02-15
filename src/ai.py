import copy
import random
from .constants import *
from .opening_book import get_opening_move

# Piece values (Refined)
# Multiplied by 100 for precision.
# Pawn=100, Advisor/Elephant=200, Horse=400, Cannon=450, Chariot=900
PIECE_VALUES = {
    "车": 900, "马": 400, "炮": 450, "象": 200, "相": 200, "士": 200, "仕": 200, "兵": 100, "卒": 100, "将": 10000, "帅": 10000
}

# Piece-Square Tables (Simple Version)
# Values are for Red side (bottom). For Black, we flip the board vertically.
# 9x10 board. Rows 0-9, Cols 0-8.
# High values = Good position.

# Pawn (Soldier)
# Before river (Rows 5-9): Low value. After river (Rows 0-4): High value.
# Enhanced bonuses for crossing river and approaching palace.
PAWN_PST = [
    [0,  10, 20, 30, 40, 30, 20, 10, 0],  # Row 0 (Baseline)
    [20, 40, 60, 80, 100, 80, 60, 40, 20], # Row 1 (Palace Top)
    [20, 40, 60, 80, 100, 80, 60, 40, 20], # Row 2 (Palace Bot)
    [20, 30, 50, 70, 80, 70, 50, 30, 20],  # Row 3 (Throat)
    [10, 20, 30, 40, 50, 40, 30, 20, 10],  # Row 4 (River Bank - Opponent)
    [0,  0,  0,  0,  0,  0,  0,  0,  0],   # Row 5 (River Bank - My Side)
    [0,  0,  0,  0,  0,  0,  0,  0,  0],
    [0,  0,  0,  0,  0,  0,  0,  0,  0],
    [0,  0,  0,  0,  0,  0,  0,  0,  0],
    [0,  0,  0,  0,  0,  0,  0,  0,  0]   # Row 9 (My Baseline)
]

# Rook (Chariot)
# Flexible, control open lines.
ROOK_PST = [
    [14, 14, 12, 18, 16, 18, 12, 14, 14],
    [16, 20, 18, 24, 26, 24, 18, 20, 16],
    [12, 12, 12, 18, 18, 18, 12, 12, 12],
    [12, 18, 16, 22, 22, 22, 16, 18, 12],
    [12, 14, 12, 18, 18, 18, 12, 14, 12],
    [12, 16, 14, 20, 20, 20, 14, 16, 12],
    [6,  10, 8,  14, 14, 14, 8,  10, 6],
    [4,  8,  6,  14, 12, 14, 6,  8,  4],
    [8,  4,  8,  16, 8,  16, 8,  4,  8],
    [-2, 10, 6,  14, 12, 14, 6,  10, -2]
]

# Knight (Horse)
# Central is better. Avoid corners/edges.
KNIGHT_PST = [
    [4,  8,  16, 12, 4,  12, 16, 8,  4],
    [4,  10, 28, 16, 8,  16, 28, 10, 4],
    [12, 14, 16, 20, 18, 20, 16, 14, 12],
    [8,  24, 18, 24, 20, 24, 18, 24, 8],
    [6,  16, 14, 18, 16, 18, 14, 16, 6],
    [4,  12, 16, 14, 12, 14, 16, 12, 4],
    [2,  6,  8,  6,  10, 6,  8,  6,  2],
    [4,  2,  8,  8,  4,  8,  8,  2,  4],
    [0,  2,  4,  4,  -2, 4,  4,  2,  0],
    [0,  -4, 0,  0,  0,  0,  0,  -4, 0]
]

# Cannon
# Good at home for defense, good at river for control.
CANNON_PST = [
    [6,  4,  0,  -10, -12, -10, 0,  4,  6],
    [2,  2,  0,  -4,  -14, -4,  0,  2,  2],
    [2,  2,  0,  -10, -8,  -10, 0,  2,  2],
    [0,  0,  -2, 4,   10,  4,   -2, 0,  0],
    [0,  0,  0,  2,   8,   2,   0,  0,  0],
    [-2, 0,  4,  2,   6,   2,   4,  0,  -2],
    [0,  0,  0,  2,   4,   2,   0,  0,  0],
    [4,  0,  8,  6,   10,  6,   8,  0,  4],
    [0,  2,  4,  6,   6,   6,   4,  2,  0],
    [0,  0,  2,  6,   6,   6,   2,  0,  0]
]

# Elephant/Advisor/King usually stay home, simple values or just rely on material.
# We can add small bonuses for central positions or standard defensive shapes.
# For simplicity, we assume their material value + staying alive is enough, 
# or use a flat small PST for them.

class AI:
    def __init__(self, difficulty):
        self.difficulty = difficulty
        if difficulty == "Easy":
            self.depth = 1
        elif difficulty == "Medium":
            self.depth = 2
        else: # Hard
            # Depth 4 is too slow for Python without heavy optimization. 
            # Depth 3 with better evaluation or move ordering is preferred.
            # Let's stick to 3 but maybe enable more aggressive ordering or iterative deepening later.
            self.depth = 3 

    def get_best_move(self, board, color):
        # 1. Try Opening Book first
        # Use book with probability based on difficulty
        use_book_prob = 0.0
        if self.difficulty == "Easy": use_book_prob = 0.3
        elif self.difficulty == "Medium": use_book_prob = 0.7
        elif self.difficulty == "Hard": use_book_prob = 1.0
        
        if random.random() < use_book_prob:
            book_moves = get_opening_move(board, board.history)
            if book_moves:
                # book_moves is list of (sr, sc, er, ec)
                # We need to convert to (piece, (er, ec))
                
                # Filter moves that are actually valid and match our side
                valid_candidates = []
                for (sr, sc, er, ec) in book_moves:
                    p = board.get_piece(sr, sc)
                    if p and p.color == color:
                        # Check if valid
                        if (er, ec) in board.get_valid_moves(p):
                            valid_candidates.append((p, (er, ec)))
                            
                if valid_candidates:
                    print(f"Using Opening Book move from {len(valid_candidates)} candidates")
                    return random.choice(valid_candidates)

        # 2. Minimax with Alpha-Beta
        
        best_score = float('-inf')
        best_move = None
        
        # Get all valid moves for the color
        pieces = board.red_pieces if color == RED_SIDE else board.black_pieces
        
        all_moves = []
        for piece in pieces:
            moves = board.get_valid_moves(piece)
            for move in moves:
                all_moves.append((piece, move))
        
        # Move Ordering: Prioritize captures to improve pruning
        # Sort moves by estimated value (e.g., MVV-LVA: Most Valuable Victim - Least Valuable Aggressor)
        # Simple version: just check if target is not None
        def move_priority(item):
            piece, (r, c) = item
            target = board.board[r][c]
            if target:
                return 1000 + PIECE_VALUES.get(target.name_zh, 0)
            return 0
            
        all_moves.sort(key=move_priority, reverse=True)
        
        if not all_moves:
            return None
        
        alpha = float('-inf')
        beta = float('inf')
        
        for piece, move in all_moves:
            # Simulate move
            nr, nc = move
            board.move(piece, nr, nc)
            
            score = self._minimax(board, self.depth - 1, alpha, beta, False, color)
            
            board.undo_move()
            
            if score > best_score:
                best_score = score
                best_move = (piece, move)
                
            alpha = max(alpha, score)
            
        # Fallback if something went wrong (shouldn't happen if all_moves is not empty)
        if best_move is None and all_moves:
             best_move = all_moves[0][0], all_moves[0][1] # (piece, move)
             
        return best_move

    def _minimax(self, board, depth, alpha, beta, maximizing_player, my_color):
        if board.winner is not None:
            return self._evaluate(board, my_color)

        if depth == 0:
            # Instead of returning static eval immediately, use Quiescence Search
            return self._quiescence(board, alpha, beta, maximizing_player, my_color)
            
        opponent_color = RED_SIDE if my_color == BLACK_SIDE else BLACK_SIDE
        
        if maximizing_player:
            max_eval = float('-inf')
            pieces = board.red_pieces if my_color == RED_SIDE else board.black_pieces
            
            # Generate and Order Moves
            all_moves = []
            for piece in pieces:
                moves = board.get_valid_moves(piece)
                for move in moves:
                    all_moves.append((piece, move))
            
            # Simple ordering: captures first
            all_moves.sort(key=lambda x: 1000 if board.board[x[1][0]][x[1][1]] else 0, reverse=True)
            
            if not all_moves: # No moves? Stalemate/Checkmate
                return self._evaluate(board, my_color)

            for piece, move in all_moves:
                board.move(piece, move[0], move[1])
                eval = self._minimax(board, depth - 1, alpha, beta, False, my_color)
                board.undo_move()
                max_eval = max(max_eval, eval)
                alpha = max(alpha, eval)
                if beta <= alpha:
                    break
            return max_eval
        else:
            min_eval = float('inf')
            pieces = board.red_pieces if opponent_color == RED_SIDE else board.black_pieces
            
            all_moves = []
            for piece in pieces:
                moves = board.get_valid_moves(piece)
                for move in moves:
                    all_moves.append((piece, move))
            
            all_moves.sort(key=lambda x: 1000 if board.board[x[1][0]][x[1][1]] else 0, reverse=True)
            
            if not all_moves:
                return self._evaluate(board, my_color)

            for piece, move in all_moves:
                board.move(piece, move[0], move[1])
                eval = self._minimax(board, depth - 1, alpha, beta, True, my_color)
                board.undo_move()
                min_eval = min(min_eval, eval)
                beta = min(beta, eval)
                if beta <= alpha:
                    break
            return min_eval

    def _quiescence(self, board, alpha, beta, maximizing_player, my_color):
        # Quiescence Search: Only search capture moves to settle "horizon effect"
        # This prevents the AI from stopping search in the middle of an exchange sequence.
        
        stand_pat = self._evaluate(board, my_color)
        
        if maximizing_player:
            if stand_pat >= beta:
                return beta
            alpha = max(alpha, stand_pat)
            
            pieces = board.red_pieces if my_color == RED_SIDE else board.black_pieces
            # Generate only captures
            capture_moves = []
            for piece in pieces:
                moves = board.get_valid_moves(piece)
                for move in moves:
                    if board.board[move[0]][move[1]]: # Is capture
                        capture_moves.append((piece, move))
            
            # Order captures by MVV-LVA (Most Valuable Victim - Least Valuable Aggressor)
            # Simplified: just by victim value
            capture_moves.sort(key=lambda x: PIECE_VALUES.get(board.board[x[1][0]][x[1][1]].name_zh, 0), reverse=True)
            
            for piece, move in capture_moves:
                board.move(piece, move[0], move[1])
                score = self._quiescence(board, alpha, beta, False, my_color)
                board.undo_move()
                
                if score >= beta:
                    return beta
                alpha = max(alpha, score)
            return alpha
        else:
            if stand_pat <= alpha:
                return alpha
            beta = min(beta, stand_pat)
            
            opponent_color = RED_SIDE if my_color == BLACK_SIDE else BLACK_SIDE
            pieces = board.red_pieces if opponent_color == RED_SIDE else board.black_pieces
            
            capture_moves = []
            for piece in pieces:
                moves = board.get_valid_moves(piece)
                for move in moves:
                    if board.board[move[0]][move[1]]:
                        capture_moves.append((piece, move))
            
            capture_moves.sort(key=lambda x: PIECE_VALUES.get(board.board[x[1][0]][x[1][1]].name_zh, 0), reverse=True)
            
            for piece, move in capture_moves:
                board.move(piece, move[0], move[1])
                score = self._quiescence(board, alpha, beta, True, my_color)
                board.undo_move()
                
                if score <= alpha:
                    return alpha
                beta = min(beta, score)
            return beta

    def _evaluate(self, board, color):
        if board.winner == color:
            return 100000
        elif board.winner is not None:
            return -100000
            
        score = 0
        
        # Detect Game Phase (Opening/Midgame vs Endgame)
        # Based on total material (excluding Kings)
        total_material = 0
        all_pieces = board.red_pieces + board.black_pieces
        for p in all_pieces:
            if p.name_zh not in ["将", "帅"]:
                total_material += PIECE_VALUES.get(p.name_zh, 0)
        
        # Threshold: Full board is roughly 2* (900*2 + 450*2 + 400*2 + 200*4 + 100*5) = 2*(1800+900+800+800+500) = 2*4800 = 9600.
        # Let's say Endgame is when < 4000 material left (e.g. 1 Car + 1 Ma each side approx).
        is_endgame = total_material < 4000
        
        # Dynamic bonuses
        # Endgame: Horse > Cannon (Cannon needs mounts).
        # Opening/Mid: Cannon is strong.
        MA_BONUS = 100 if is_endgame else 0
        PAO_BONUS = -50 if is_endgame else 50
        
        # Helper to get PST value
        def get_pst_val(piece, r, c):
            if piece.name_zh in ["兵", "卒"]:
                table = PAWN_PST
            elif piece.name_zh in ["车"]:
                table = ROOK_PST
            elif piece.name_zh in ["马"]:
                table = KNIGHT_PST
            elif piece.name_zh in ["炮"]:
                table = CANNON_PST
            else:
                return 0
            
            if piece.color == RED_SIDE:
                return table[r][c]
            else:
                # Mirror row and col? 
                # Vertical mirror: row becomes 9-row.
                # Horizontal mirror: col usually mirrors too for symmetry but tables are symmetric?
                # Let's assume symmetric tables horizontally.
                # Just mirror row: 9-r
                return table[9-r][c]

        # Material count + Position + Dynamic Bonus
        for piece in board.red_pieces:
            val = PIECE_VALUES.get(piece.name_zh, 0)
            pos_val = get_pst_val(piece, piece.row, piece.col)
            
            # Dynamic adjustments
            if piece.name_zh in ["马"]: val += MA_BONUS
            if piece.name_zh in ["炮"]: val += PAO_BONUS
            
            if color == RED_SIDE: score += (val + pos_val)
            else: score -= (val + pos_val)
            
        for piece in board.black_pieces:
            val = PIECE_VALUES.get(piece.name_zh, 0)
            pos_val = get_pst_val(piece, piece.row, piece.col)
            
            # Dynamic adjustments
            if piece.name_zh in ["马"]: val += MA_BONUS
            if piece.name_zh in ["炮"]: val += PAO_BONUS
            
            if color == BLACK_SIDE: score += (val + pos_val)
            else: score -= (val + pos_val)
            
        return score
