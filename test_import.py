try:
    import pygame
    from src.constants import *
    from src.piece import Piece
    from src.board import Board
    from src.game import Game
    from src.ui import UI
    from src.ai import AI
    print("Imports successful")
except Exception as e:
    print(f"Import failed: {e}")
    exit(1)

# Test basic logic
try:
    b = Board()
    print("Board initialized")
    p = b.get_piece(0, 0)
    print(f"Piece at 0,0: {p}")
    moves = b.get_valid_moves(p)
    print(f"Valid moves for {p}: {moves}")
    
    ai = AI("Easy")
    print("AI initialized")
    
    game = Game()
    game.start_game("AI", "Easy")
    print("Game started")
    
except Exception as e:
    print(f"Logic test failed: {e}")
    exit(1)
