from .constants import RED_SIDE, BLACK_SIDE

def get_move_sequence(history):
    """
    Reconstructs the list of moves (sr, sc, er, ec) from the history stack.
    Handles the case where pieces move multiple times.
    """
    moves = []
    # Map piece object to its index in history where it last moved
    # Actually, we just need to look ahead to find if it moved again.
    
    for i, entry in enumerate(history):
        piece, sr, sc, _ = entry
        
        # Find if this piece moves again later in history
        er, ec = piece.row, piece.col # Default to current pos
        
        for j in range(i + 1, len(history)):
            next_entry = history[j]
            if next_entry[0] == piece:
                # Found next move of this piece. 
                # Its start pos in next move is the end pos of current move.
                er, ec = next_entry[1], next_entry[2]
                break
        
        moves.append((sr, sc, er, ec))
        
    return tuple(moves)

# Opening Book Data
# Key: Tuple of moves ((sr, sc, er, ec), ...)
# Value: List of candidate moves [(sr, sc, er, ec), ...]

# Note: We include both Left and Right symmetries for robustness.

BOOK_DATA = {
    # --- RED FIRST MOVE (Ply 0) ---
    (): [
        (7, 1, 7, 4), # Red Central Cannon (Left)
        (7, 7, 7, 4), # Red Central Cannon (Right)
        (9, 2, 7, 4), # Red Elephant (Left)
        (9, 6, 7, 4), # Red Elephant (Right)
        (9, 1, 7, 2), # Red Knight (Left)
        (9, 7, 7, 6), # Red Knight (Right)
        (6, 2, 5, 2), # Red Pawn 3 (Xian Ren Zhi Lu)
        (6, 6, 5, 6), # Red Pawn 7
    ],
    
    # --- BLACK RESPONSES (Ply 1) ---
    
    # VS Red Central Cannon (Left) (7, 1)->(7, 4)
    ((7, 1, 7, 4),): [
        (0, 7, 2, 6), # Screen Horse (Left) - Standard Defense
        (0, 1, 2, 2), # Screen Horse (Right)
        (2, 7, 2, 4), # Same Direction Cannon (Right) - Aggressive
        (2, 1, 2, 4), # Opposite Direction Cannon (Left)
        (0, 2, 2, 4), # Elephant (Xiang 3 Jin 5) - Solid
        (0, 6, 2, 4), # Elephant (Xiang 7 Jin 5)
    ],
    
    # VS Red Central Cannon (Right) (7, 7)->(7, 4)
    ((7, 7, 7, 4),): [
        (0, 1, 2, 2), # Screen Horse (Right)
        (0, 7, 2, 6), # Screen Horse (Left)
        (2, 1, 2, 4), # Same Direction Cannon
        (2, 7, 2, 4), # Opposite Direction Cannon
        (0, 6, 2, 4), # Elephant (Xiang 7 Jin 5)
        (0, 2, 2, 4), # Elephant (Xiang 3 Jin 5)
    ],
    
    # VS Red Elephant (Left) (9, 2)->(7, 4)
    ((9, 2, 7, 4),): [
        (2, 1, 2, 4), # Cross Palace Cannon (Pao 2 Ping 5)
        (0, 1, 2, 2), # Knight (Ma 2 Jin 3)
        (3, 4, 4, 4), # Central Pawn (Zu 5 Jin 1)
        (0, 2, 2, 4), # Elephant (Xiang 3 Jin 5)
    ],
    
    # VS Red Knight (Left) (9, 1)->(7, 2)
    ((9, 1, 7, 2),): [
        (3, 4, 4, 4), # Pawn (Zu 5 Jin 1)
        (2, 7, 2, 4), # Central Cannon
        (0, 7, 2, 6), # Knight
        (3, 6, 4, 6), # Pawn 7 (Zu 7 Jin 1) - Restrict Red Knight
        (3, 2, 4, 2), # Pawn 3 (Zu 3 Jin 1)
    ],

    # VS Red Pawn 3 (Xian Ren Zhi Lu) (6, 2)->(5, 2)
    ((6, 2, 5, 2),): [
        (3, 2, 4, 2), # Opposite Pawn (Zu 3 Jin 1)
        (2, 7, 2, 4), # Central Cannon (Pao 8 Ping 5)
        (0, 2, 2, 4), # Elephant (Xiang 3 Jin 5)
    ],

    # --- RED 2nd MOVE (Ply 2) ---
    
    # Central Cannon vs Screen Horse (Right)
    # R: (7,1)->(7,4), B: (0,7)->(2,6)
    ((7, 1, 7, 4), (0, 7, 2, 6)): [
        (9, 1, 7, 2), # Develop Knight (Ma 2 Jin 3) - Standard
        (9, 7, 7, 6), # Develop other Knight (Ma 8 Jin 7)
        (6, 2, 5, 2), # Pawn 3 (Bing 3 Jin 1)
        (6, 6, 5, 6), # Pawn 7 (Bing 7 Jin 1)
        (7, 4, 6, 4), # Patrol Cannon (Pao 5 Tui 1) - Advanced
    ],
    
    # Central Cannon vs Same Direction Cannon
    # R: (7,1)->(7,4), B: (2,7)->(2,4)
    ((7, 1, 7, 4), (2, 7, 2, 4)): [
        (9, 1, 7, 2), # Knight (Ma 2 Jin 3)
        (9, 7, 7, 6), # Knight (Ma 8 Jin 7)
    ],
    
    # --- BLACK 2nd MOVE (Ply 3) ---
    
    # Central Cannon -> Screen Horse -> Knight
    # R: (7,1)->(7,4), B: (0,7)->(2,6), R: (9,1)->(7,2)
    ((7, 1, 7, 4), (0, 7, 2, 6), (9, 1, 7, 2)): [
        (0, 8, 0, 7), # Ju 9 Ping 8
        (3, 2, 4, 2), # Pawn 3 (Zu 3 Jin 1)
        (3, 6, 4, 6), # Pawn 7 (Zu 7 Jin 1)
        (0, 1, 2, 2), # Other Knight (Ma 2 Jin 3) - Screen Horses Complete
    ]
}

def get_opening_move(board, history):
    sequence = get_move_sequence(history)
    
    # Exact match
    if sequence in BOOK_DATA:
        return BOOK_DATA[sequence]
        
    # TODO: Implement symmetry checking if exact match not found
    # But for now, we have explicitly listed some symmetric moves.
    
    return []
