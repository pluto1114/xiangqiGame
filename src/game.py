import pygame
import threading
from .constants import *
from .board import Board
from .ai import AI

import copy

class Game:
    def __init__(self):
        self.reset()
        
    def reset(self):
        self.board = Board()
        self.turn = RED_SIDE
        self.selected_piece = None
        self.valid_moves = []
        self.game_over = False
        self.mode = None # "PVP" or "AI"
        self.difficulty = "Medium"
        self.ai = None
        self.state = "MENU" # MENU, PLAYING
        self.ai_thinking = False
        self.ai_thread = None # For threading
        self.ai_result = None # To store result from thread
        self.animating_piece = None # (piece, start_pos, end_pos, progress)
        self.language = "CN" # Default language
        self.player_side = RED_SIDE # Default player side in PvAI

    def toggle_language(self):
        self.language = "EN" if self.language == "CN" else "CN"

    def toggle_player_side(self):
        self.player_side = BLACK_SIDE if self.player_side == RED_SIDE else RED_SIDE

    def start_game(self, mode, difficulty="Medium"):
        self.mode = mode
        self.difficulty = difficulty
        if mode == "AI":
            self.ai = AI(difficulty)
        self.state = "PLAYING"
        self.turn = RED_SIDE # Red always goes first
        
        # If Player chose Black, AI (Red) moves immediately
        if self.mode == "AI" and self.player_side == BLACK_SIDE:
            # We don't block here, let main loop handle AI move
            pass

    def select(self, row, col):
        if self.state != "PLAYING" or self.game_over:
            return
        
        # Don't allow interaction during AI turn or Animation
        if self.animating_piece:
            return
            
        # In AI mode, if it's AI's turn, ignore clicks
        if self.mode == "AI":
            # AI side is opposite of player side
            ai_side = BLACK_SIDE if self.player_side == RED_SIDE else RED_SIDE
            if self.turn == ai_side:
                return 

        piece = self.board.get_piece(row, col)
        
        # If we have a selected piece, check if we clicked a valid move
        if self.selected_piece:
            if (row, col) in self.valid_moves:
                self._start_move_animation(self.selected_piece, (self.selected_piece.row, self.selected_piece.col), (row, col))
                return
            
        # Select new piece
        # Must be player's turn color
        if piece and piece.color == self.turn:
            # Extra check: In AI mode, can only select own pieces?
            # Actually self.turn check handles it if we block interaction during AI turn correctly.
            # But let's be explicit:
            if self.mode == "AI" and piece.color != self.player_side:
                return # Should not happen if we blocked input above, but safe to keep
                
            self.selected_piece = piece
            self.valid_moves = self.board.get_valid_moves(piece)
        else:
            self.selected_piece = None
            self.valid_moves = []

    def _start_move_animation(self, piece, start_pos, end_pos):
        self.animating_piece = [piece, start_pos, end_pos, 0.0] # List so we can modify progress
        # Clear selection immediately
        self.selected_piece = None
        self.valid_moves = []

    def update_animation(self):
        if self.animating_piece:
            # Increase progress
            self.animating_piece[3] += 0.15 # Speed of animation
            if self.animating_piece[3] >= 1.0:
                # Animation done, finalize move
                piece, start_pos, end_pos, _ = self.animating_piece
                self.animating_piece = None
                self._finalize_move(piece, end_pos[0], end_pos[1])

    def _finalize_move(self, piece, row, col):
        self.board.move(piece, row, col)
        self.change_turn()

    def change_turn(self):
        # Check if current player (who just moved) won by capturing King (handled in Board.move)
        if self.board.winner is not None:
            self.game_over = True
            return

        # Next turn
        next_turn = BLACK_SIDE if self.turn == RED_SIDE else RED_SIDE
        
        # Check conditions for next player
        if self.board.is_checkmate(next_turn):
            self.board.winner = self.turn # Previous player wins
            self.game_over = True
            return
            
        if self.board.is_stalemate(next_turn):
            self.board.winner = self.turn # Previous player wins (Xiangqi rule: no legal move = loss)
            self.game_over = True
            return

        self.turn = next_turn
        
        # If AI mode
        # We don't set ai_thinking here anymore because it is handled in main loop
        # But we need to make sure we don't block anything.
        pass

    def update(self):
        if self.mode == "AI" and self.turn == BLACK_SIDE and self.ai_thinking and not self.game_over:
            # Simple AI execution (blocking for a moment)
            # In a real game, we'd use a thread and a callback/queue
            # For this demo, let's block briefly.
            # To allow UI to draw "Thinking...", we can delay execution to next frame?
            # We'll call `ai_move` from main loop explicitly if needed.
            pass

    def ai_move(self):
        if self.game_over: return
        
        # Start Thread
        self.ai_result = None
        self.ai_thread = threading.Thread(target=self._run_ai_thread)
        self.ai_thread.daemon = True # Daemon thread dies when main thread dies
        self.ai_thread.start()

    def _run_ai_thread(self):
        # AI plays as the opposite of player_side
        ai_side = BLACK_SIDE if self.player_side == RED_SIDE else RED_SIDE
        
        # Use deepcopy to avoid race conditions with UI drawing
        # Although Board.move modifies piece objects, which are also referenced in lists.
        # deepcopy should handle everything.
        try:
            board_copy = copy.deepcopy(self.board)
            move = self.ai.get_best_move(board_copy, ai_side)
            self.ai_result = move
        except Exception as e:
            print(f"AI Thread Error: {e}")
            self.ai_result = None

    def check_ai_thread(self):
        if self.ai_thinking and self.ai_thread:
            if not self.ai_thread.is_alive():
                # Thread finished
                # Important: Capture result locally and clear thread FIRST
                result = self.ai_result
                self.ai_thread = None
                self._apply_ai_move(result)

    def _apply_ai_move(self, move):
        # Always clear ai_thinking flag when applying move (or failure)
        self.ai_thinking = False
        
        if move:
            # move is tuple (piece, (r, c)) or just (piece, (r, c))
            # AI returns (piece, (r, c))
            # But wait, did I unpack it correctly?
            # In ai.py: return best_move which is (piece, move)
            # In _run_ai_thread: self.ai_result = move
            # Here: move is (piece_copy, (r, c))
            
            try:
                piece_copy = move[0]
                target_pos = move[1]
                r, c = target_pos
            except:
                print(f"Error unpacking move: {move}")
                return

            # piece_copy is from the COPIED board. We need to find the real piece.
            # We can match by ID or position (row, col) BEFORE the move.
            # But wait, piece_copy has already been moved in the simulation?
            # No, get_best_move returns (piece, move), and it undoes its moves.
            # So piece_copy.row/col should be the START position.
            
            # Find the piece on the REAL board at (piece_copy.row, piece_copy.col)
            # The piece object in board_copy is DIFFERENT from self.board.
            # We must use coordinates to find the real piece.
            
            real_piece = self.board.get_piece(piece_copy.row, piece_copy.col)
            
            if real_piece:
                 # Ensure it's the correct piece (sanity check)
                 if real_piece.name_zh != piece_copy.name_zh:
                     print(f"Error: Piece mismatch! Expected {piece_copy.name_zh} at ({piece_copy.row},{piece_copy.col}), found {real_piece.name_zh}")
                     return

                 self._start_move_animation(real_piece, (real_piece.row, real_piece.col), (r, c))
            else:
                print(f"Error: AI moved a piece that doesn't exist on real board at ({piece_copy.row}, {piece_copy.col})?")
        else:
            # AI has no moves
            print("AI has no moves. Forcing Game Over.")
            self.board.winner = self.player_side # Player wins
            self.game_over = True

    def undo(self):
        if self.state != "PLAYING": return
        
        # If AI is thinking or animating, don't undo
        if self.ai_thinking or self.animating_piece: return

        # If Human vs AI, undo 2 moves (AI and Human)
        # Unless it's AI turn (Human just moved), then undo 1 (Human move)
        # But usually we undo when it's Human turn, so we undo AI then Human.
        
        if self.mode == "AI":
            ai_side = BLACK_SIDE if self.player_side == RED_SIDE else RED_SIDE
            
            # If it's Player's turn, undo both (AI move + Player move)
            if self.turn == self.player_side:
                if len(self.board.history) >= 2:
                    self.board.undo_move()
                    self.board.undo_move()
                elif len(self.board.history) == 1:
                     # This happens if Player=Black, AI(Red) moved once.
                     # Then Player wants to undo? But Player hasn't moved yet.
                     # Player can undo AI's first move? Sure.
                     self.board.undo_move()
                     self.turn = ai_side # Now it's AI turn (Red) again
            elif self.turn == ai_side: 
                # AI turn (AI hasn't moved yet, or Player just moved)
                # Player just moved, so undo 1 move
                if len(self.board.history) >= 1:
                    self.board.undo_move()
                    self.turn = self.player_side
        else:
            # PVP
            if self.board.history:
                self.board.undo_move()
                self.turn = RED_SIDE if self.turn == BLACK_SIDE else BLACK_SIDE
                
        self.game_over = False
        self.selected_piece = None
        self.valid_moves = []
