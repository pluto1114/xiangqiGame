import pygame
from .constants import *
from .locale import TEXTS

class UI:
    def __init__(self, screen):
        self.screen = screen
        self.font = pygame.font.SysFont("SimHei", 36) # SimHei supports Chinese
        self.small_font = pygame.font.SysFont("SimHei", 20)
        
        # Pre-calculate board offset
        self.board_x = BOARD_START_X
        self.board_y = BOARD_START_Y

    def draw(self, game):
        self.screen.fill(WINDOW_BG)
        if game.state == "MENU":
            self._draw_menu(game)
        else:
            self._draw_board()
            self._draw_pieces(game.board, game.animating_piece)
            
            # Animation
            if game.animating_piece:
                self._draw_animation(game)
            else:
                self._draw_highlights(game)
            
            self._draw_sidebar(game)
            
            if game.game_over:
                self._draw_game_over(game)

    def _draw_button(self, rect, text, hover=False, font=None):
        color = BUTTON_HOVER_COLOR if hover else BUTTON_COLOR
        # Draw shadow
        shadow_rect = rect.move(2, 2)
        pygame.draw.rect(self.screen, (0, 0, 0, 50), shadow_rect, border_radius=8)
        # Draw button
        pygame.draw.rect(self.screen, color, rect, border_radius=8)
        
        if font is None: font = self.small_font
        label = font.render(text, True, BUTTON_TEXT_COLOR)
        label_rect = label.get_rect(center=rect.center)
        self.screen.blit(label, label_rect)

    def _draw_menu(self, game):
        txt = TEXTS[game.language]
        
        # Title with shadow
        title_font = pygame.font.SysFont("SimHei", 60, bold=True)
        title_text = txt["title"]
        
        # Shadow
        title_shadow = title_font.render(title_text, True, (0, 0, 0))
        shadow_rect = title_shadow.get_rect(center=(SCREEN_WIDTH//2 + 2, 102))
        self.screen.blit(title_shadow, shadow_rect)
        
        # Main Title
        title = title_font.render(title_text, True, (240, 240, 240))
        rect = title.get_rect(center=(SCREEN_WIDTH//2, 100))
        self.screen.blit(title, rect)
        
        mouse_pos = pygame.mouse.get_pos()
        
        # Player Side Toggle
        side_text_str = txt["play_as"] + (txt["play_red"] if game.player_side == RED_SIDE else txt["play_black"])
        self.side_btn_rect = pygame.Rect(SCREEN_WIDTH//2 - 120, 180, 240, 50)
        self._draw_button(self.side_btn_rect, side_text_str, self.side_btn_rect.collidepoint(mouse_pos))

        # Buttons
        buttons = [
            (txt["pvp"], "PVP", "Medium"),
            (txt["pvai_easy"], "AI", "Easy"),
            (txt["pvai_medium"], "AI", "Medium"),
            (txt["pvai_hard"], "AI", "Hard")
        ]
        
        self.menu_buttons = []
        y = 260
        for text, mode, diff in buttons:
            btn_rect = pygame.Rect(SCREEN_WIDTH//2 - 150, y, 300, 55)
            self._draw_button(btn_rect, text, btn_rect.collidepoint(mouse_pos))
            
            self.menu_buttons.append((btn_rect, mode, diff))
            y += 75

        # Language Toggle Button (Top Right)
        self.lang_btn_rect = pygame.Rect(SCREEN_WIDTH - 130, 20, 110, 40)
        self._draw_button(self.lang_btn_rect, txt["lang_btn"], self.lang_btn_rect.collidepoint(mouse_pos))

    def _draw_animation(self, game):
        # Draw the moving piece at its current interpolated position
        piece, start_pos, end_pos, progress = game.animating_piece
        
        start_x = self.board_x + start_pos[1] * CELL_SIZE
        start_y = self.board_y + start_pos[0] * CELL_SIZE
        end_x = self.board_x + end_pos[1] * CELL_SIZE
        end_y = self.board_y + end_pos[0] * CELL_SIZE
        
        current_x = start_x + (end_x - start_x) * progress
        current_y = start_y + (end_y - start_y) * progress
        
        self._draw_piece_at(piece, current_x, current_y)

    def _draw_piece_at(self, piece, x, y):
        # Shadow
        shadow_offset = 3
        pygame.draw.circle(self.screen, PIECE_SHADOW, (x + shadow_offset, y + shadow_offset), 28)
        
        # Main body
        pygame.draw.circle(self.screen, PIECE_BG, (x, y), 28)
        
        # Border
        border_color = PIECE_BORDER_RED if piece.color == RED_SIDE else PIECE_BORDER_BLACK
        pygame.draw.circle(self.screen, border_color, (x, y), 28, 2)
        pygame.draw.circle(self.screen, border_color, (x, y), 24, 1) # Inner ring
        
        # Text with shadow
        text_color = RED if piece.color == RED_SIDE else BLACK
        # Small shadow for text
        text_shadow = self.font.render(piece.name_zh, True, (200, 200, 200) if piece.color == BLACK_SIDE else (255, 200, 200))
        # Actually standard xiangqi pieces don't have text shadow, but let's make it look engraved
        # Engraved effect: light shadow bottom-right for dark text? Or inner shadow?
        # Let's just draw crisp text.
        text = self.font.render(piece.name_zh, True, text_color)
        text_rect = text.get_rect(center=(x, y - 2)) # Slight offset for visual balance
        self.screen.blit(text, text_rect)

    def _draw_pieces(self, board, animating_info=None):
        skip_piece = None
        if animating_info:
            skip_piece = animating_info[0]

        for r in range(ROWS):
            for c in range(COLS):
                piece = board.get_piece(r, c)
                if piece and piece != skip_piece:
                    x = self.board_x + c * CELL_SIZE
                    y = self.board_y + r * CELL_SIZE
                    self._draw_piece_at(piece, x, y)
        title = self.font.render("Chinese Chess (Xiangqi)", True, BLACK)
        rect = title.get_rect(center=(SCREEN_WIDTH//2, 100))
    def _draw_board(self):
        # Draw grid lines
        # Horizontal
        for r in range(ROWS):
            start = (self.board_x, self.board_y + r * CELL_SIZE)
            end = (self.board_x + (COLS - 1) * CELL_SIZE, self.board_y + r * CELL_SIZE)
            pygame.draw.line(self.screen, LINE_COLOR, start, end, 2)

        # Vertical (interrupted by river)
        for c in range(COLS):
            # Top half
            start = (self.board_x + c * CELL_SIZE, self.board_y)
            end = (self.board_x + c * CELL_SIZE, self.board_y + 4 * CELL_SIZE)
            pygame.draw.line(self.screen, LINE_COLOR, start, end, 2)
            
            # Bottom half
            start = (self.board_x + c * CELL_SIZE, self.board_y + 5 * CELL_SIZE)
            end = (self.board_x + c * CELL_SIZE, self.board_y + (ROWS - 1) * CELL_SIZE)
            pygame.draw.line(self.screen, LINE_COLOR, start, end, 2)
            
        # Draw border lines (vertical lines 0 and 8 span the river)
        pygame.draw.line(self.screen, LINE_COLOR, 
                         (self.board_x, self.board_y + 4 * CELL_SIZE), 
                         (self.board_x, self.board_y + 5 * CELL_SIZE), 2)
        pygame.draw.line(self.screen, LINE_COLOR, 
                         (self.board_x + (COLS - 1) * CELL_SIZE, self.board_y + 4 * CELL_SIZE), 
                         (self.board_x + (COLS - 1) * CELL_SIZE, self.board_y + 5 * CELL_SIZE), 2)

        # Palaces (X shapes)
        # Top Palace
        pygame.draw.line(self.screen, LINE_COLOR, 
                         (self.board_x + 3 * CELL_SIZE, self.board_y), 
                         (self.board_x + 5 * CELL_SIZE, self.board_y + 2 * CELL_SIZE), 2)
        pygame.draw.line(self.screen, LINE_COLOR, 
                         (self.board_x + 5 * CELL_SIZE, self.board_y), 
                         (self.board_x + 3 * CELL_SIZE, self.board_y + 2 * CELL_SIZE), 2)
        
        # Bottom Palace
        pygame.draw.line(self.screen, LINE_COLOR, 
                         (self.board_x + 3 * CELL_SIZE, self.board_y + 7 * CELL_SIZE), 
                         (self.board_x + 5 * CELL_SIZE, self.board_y + 9 * CELL_SIZE), 2)
        pygame.draw.line(self.screen, LINE_COLOR, 
                         (self.board_x + 5 * CELL_SIZE, self.board_y + 7 * CELL_SIZE), 
                         (self.board_x + 3 * CELL_SIZE, self.board_y + 9 * CELL_SIZE), 2)
        
        # River Text
        river_text = self.font.render("楚 河           汉 界", True, LINE_COLOR)
        self.screen.blit(river_text, (self.board_x + CELL_SIZE, self.board_y + 4 * CELL_SIZE + 10))

        self.screen.blit(title, rect)
        
        # Buttons
        buttons = [
            ("PvP (Human vs Human)", "PVP", "Medium"),
            ("PvAI (Easy)", "AI", "Easy"),
            ("PvAI (Medium)", "AI", "Medium"),
            ("PvAI (Hard)", "AI", "Hard")
        ]
        
        self.menu_buttons = []
        y = 200
        for text, mode, diff in buttons:
            btn_rect = pygame.Rect(SCREEN_WIDTH//2 - 150, y, 300, 50)
            pygame.draw.rect(self.screen, BUTTON_COLOR, btn_rect)
            
            label = self.small_font.render(text, True, TEXT_COLOR)
            label_rect = label.get_rect(center=btn_rect.center)
            self.screen.blit(label, label_rect)
            
            self.menu_buttons.append((btn_rect, mode, diff))
            y += 70

    def _draw_board(self):
        # Draw Board Background
        board_rect = pygame.Rect(self.board_x - 20, self.board_y - 20, 
                                 (COLS - 1) * CELL_SIZE + 40, (ROWS - 1) * CELL_SIZE + 40)
        pygame.draw.rect(self.screen, BOARD_BG, board_rect)
        pygame.draw.rect(self.screen, BOARD_BORDER, board_rect, 4)

        # Draw grid lines
        # Horizontal
        for r in range(ROWS):
            start = (self.board_x, self.board_y + r * CELL_SIZE)
            end = (self.board_x + (COLS - 1) * CELL_SIZE, self.board_y + r * CELL_SIZE)
            pygame.draw.line(self.screen, LINE_COLOR, start, end, 2)

        # Vertical (interrupted by river)
        for c in range(COLS):
            # Top half
            start = (self.board_x + c * CELL_SIZE, self.board_y)
            end = (self.board_x + c * CELL_SIZE, self.board_y + 4 * CELL_SIZE)
            pygame.draw.line(self.screen, LINE_COLOR, start, end, 2)
            
            # Bottom half
            start = (self.board_x + c * CELL_SIZE, self.board_y + 5 * CELL_SIZE)
            end = (self.board_x + c * CELL_SIZE, self.board_y + (ROWS - 1) * CELL_SIZE)
            pygame.draw.line(self.screen, LINE_COLOR, start, end, 2)
            
        # Draw border lines (vertical lines 0 and 8 span the river)
        pygame.draw.line(self.screen, LINE_COLOR, 
                         (self.board_x, self.board_y + 4 * CELL_SIZE), 
                         (self.board_x, self.board_y + 5 * CELL_SIZE), 2)
        pygame.draw.line(self.screen, LINE_COLOR, 
                         (self.board_x + (COLS - 1) * CELL_SIZE, self.board_y + 4 * CELL_SIZE), 
                         (self.board_x + (COLS - 1) * CELL_SIZE, self.board_y + 5 * CELL_SIZE), 2)

        # Palaces (X shapes)
        # Top Palace
        pygame.draw.line(self.screen, LINE_COLOR, 
                         (self.board_x + 3 * CELL_SIZE, self.board_y), 
                         (self.board_x + 5 * CELL_SIZE, self.board_y + 2 * CELL_SIZE), 2)
        pygame.draw.line(self.screen, LINE_COLOR, 
                         (self.board_x + 5 * CELL_SIZE, self.board_y), 
                         (self.board_x + 3 * CELL_SIZE, self.board_y + 2 * CELL_SIZE), 2)
        
        # Bottom Palace
        pygame.draw.line(self.screen, LINE_COLOR, 
                         (self.board_x + 3 * CELL_SIZE, self.board_y + 7 * CELL_SIZE), 
                         (self.board_x + 5 * CELL_SIZE, self.board_y + 9 * CELL_SIZE), 2)
        pygame.draw.line(self.screen, LINE_COLOR, 
                         (self.board_x + 5 * CELL_SIZE, self.board_y + 7 * CELL_SIZE), 
                         (self.board_x + 3 * CELL_SIZE, self.board_y + 9 * CELL_SIZE), 2)
        
        # River Text
        # Use a better font if available, else stick to SimHei
        # Draw a rect for river background to clear lines? No, lines are already interrupted.
        river_text = self.font.render("楚 河           汉 界", True, LINE_COLOR)
        # Rotate text? Usually not needed for simple view.
        self.screen.blit(river_text, (self.board_x + CELL_SIZE, self.board_y + 4 * CELL_SIZE + 15))
        
        # Draw crosses (markings)
        self._draw_board_markings()

    def _draw_board_markings(self):
        # Positions for markings (Soldiers and Cannons)
        # (row, col)
        marks = [
            (2, 1), (2, 7), # Cannons Top
            (7, 1), (7, 7), # Cannons Bottom
            (3, 0), (3, 2), (3, 4), (3, 6), (3, 8), # Soldiers Top
            (6, 0), (6, 2), (6, 4), (6, 6), (6, 8)  # Soldiers Bottom
        ]
        
        offset = 5
        length = 10
        for r, c in marks:
            cx = self.board_x + c * CELL_SIZE
            cy = self.board_y + r * CELL_SIZE
            
            # Draw 4 corners
            # Top-Left
            if c > 0:
                pygame.draw.line(self.screen, LINE_COLOR, (cx - offset, cy - offset - length), (cx - offset, cy - offset), 2)
                pygame.draw.line(self.screen, LINE_COLOR, (cx - offset - length, cy - offset), (cx - offset, cy - offset), 2)
            # Top-Right
            if c < COLS - 1:
                pygame.draw.line(self.screen, LINE_COLOR, (cx + offset, cy - offset - length), (cx + offset, cy - offset), 2)
                pygame.draw.line(self.screen, LINE_COLOR, (cx + offset + length, cy - offset), (cx + offset, cy - offset), 2)
            # Bottom-Left
            if c > 0:
                pygame.draw.line(self.screen, LINE_COLOR, (cx - offset, cy + offset + length), (cx - offset, cy + offset), 2)
                pygame.draw.line(self.screen, LINE_COLOR, (cx - offset - length, cy + offset), (cx - offset, cy + offset), 2)
            # Bottom-Right
            if c < COLS - 1:
                pygame.draw.line(self.screen, LINE_COLOR, (cx + offset, cy + offset + length), (cx + offset, cy + offset), 2)
                pygame.draw.line(self.screen, LINE_COLOR, (cx + offset + length, cy + offset), (cx + offset, cy + offset), 2)

    def _draw_highlights(self, game):
        # Selected piece
        if game.selected_piece:
            x = self.board_x + game.selected_piece.col * CELL_SIZE
            y = self.board_y + game.selected_piece.row * CELL_SIZE
            
            # Glow effect
            s = pygame.Surface((CELL_SIZE*2, CELL_SIZE*2), pygame.SRCALPHA)
            pygame.draw.circle(s, HIGHLIGHT_COLOR, (CELL_SIZE, CELL_SIZE), 32)
            self.screen.blit(s, (x - CELL_SIZE, y - CELL_SIZE))
            
            # Valid moves
            for move in game.valid_moves:
                mr, mc = move
                mx = self.board_x + mc * CELL_SIZE
                my = self.board_y + mr * CELL_SIZE
                
                # Check if capture
                target = game.board.get_piece(mr, mc)
                color = CAPTURE_COLOR if target else VALID_MOVE_COLOR
                
                # Draw transparent circle
                s = pygame.Surface((CELL_SIZE, CELL_SIZE), pygame.SRCALPHA)
                pygame.draw.circle(s, color, (CELL_SIZE//2, CELL_SIZE//2), 10)
                self.screen.blit(s, (mx - CELL_SIZE//2, my - CELL_SIZE//2))

        # Last move
        if game.board.history:
            _, start_r, start_c, _ = game.board.history[-1]
            # Highlight start position of last move
            sx = self.board_x + start_c * CELL_SIZE
            sy = self.board_y + start_r * CELL_SIZE
            
            s = pygame.Surface((CELL_SIZE, CELL_SIZE), pygame.SRCALPHA)
            pygame.draw.rect(s, LAST_MOVE_COLOR, (0, 0, CELL_SIZE, CELL_SIZE), border_radius=5)
            self.screen.blit(s, (sx - CELL_SIZE//2, sy - CELL_SIZE//2))

    def _draw_sidebar(self, game):
        txt = TEXTS[game.language]
        # Draw sidebar background
        sidebar_rect = pygame.Rect(self.board_x + COLS * CELL_SIZE + 10, 20, 250, SCREEN_HEIGHT - 40)
        pygame.draw.rect(self.screen, (0, 0, 0, 30), sidebar_rect, border_radius=10)
        
        x = sidebar_rect.centerx
        y = 60
        
        # Turn indicator
        if game.ai_thinking:
            turn_label = "AI Thinking..." if game.language == "EN" else "AI 思考中..."
            color = (100, 100, 255) # Blueish for thinking
            
            # Draw simple spinner (3 dots cycling)
            ticks = pygame.time.get_ticks() // 300
            num_dots = ticks % 4
            turn_label += "." * num_dots
        else:
            turn_label = txt["red_turn"] if game.turn == RED_SIDE else txt["black_turn"]
            color = RED if game.turn == RED_SIDE else BLACK
            
        # Background pill for turn
        turn_bg_rect = pygame.Rect(0, 0, 200, 50)
        turn_bg_rect.center = (x, y)
        pygame.draw.rect(self.screen, (255, 255, 255), turn_bg_rect, border_radius=25)
        
        text = self.font.render(turn_label, True, color)
        text_rect = text.get_rect(center=(x, y))
        self.screen.blit(text, text_rect)
        
        # Game Mode
        y += 80
        mode_text = f"{txt['mode']}: {game.mode}"
        label = self.small_font.render(mode_text, True, TEXT_COLOR)
        label_rect = label.get_rect(center=(x, y))
        self.screen.blit(label, label_rect)
        
        # Difficulty
        if game.mode == "AI":
            y += 40
            diff_text = f"{txt['difficulty']}: {game.difficulty}"
            label = self.small_font.render(diff_text, True, TEXT_COLOR)
            label_rect = label.get_rect(center=(x, y))
            self.screen.blit(label, label_rect)

        # Buttons (Undo, Restart)
        mouse_pos = pygame.mouse.get_pos()
        
        y += 80
        self.undo_btn_rect = pygame.Rect(0, 0, 140, 45)
        self.undo_btn_rect.center = (x, y)
        self._draw_button(self.undo_btn_rect, txt["undo"], self.undo_btn_rect.collidepoint(mouse_pos))

        y += 60
        self.restart_btn_rect = pygame.Rect(0, 0, 140, 45)
        self.restart_btn_rect.center = (x, y)
        self._draw_button(self.restart_btn_rect, txt["restart"], self.restart_btn_rect.collidepoint(mouse_pos))

    def _draw_game_over(self, game):
        txt = TEXTS[game.language]
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(128)
        overlay.fill((255, 255, 255))
        self.screen.blit(overlay, (0, 0))
        
        if game.board.winner == RED_SIDE:
            msg = txt["red_win"]
            color = RED
        else:
            msg = txt["black_win"]
            color = BLACK
            
        text = self.font.render(msg, True, color)
        rect = text.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 - 50))
        self.screen.blit(text, rect)
        
        # Buttons: Restart, Exit
        self.game_over_buttons = []
        
        # Restart Button
        restart_rect = pygame.Rect(SCREEN_WIDTH//2 - 110, SCREEN_HEIGHT//2 + 20, 100, 50)
        pygame.draw.rect(self.screen, BUTTON_COLOR, restart_rect)
        restart_text = self.small_font.render(txt["restart"], True, TEXT_COLOR)
        restart_text_rect = restart_text.get_rect(center=restart_rect.center)
        self.screen.blit(restart_text, restart_text_rect)
        self.game_over_buttons.append((restart_rect, "RESTART"))
        
        # Exit Button
        exit_rect = pygame.Rect(SCREEN_WIDTH//2 + 10, SCREEN_HEIGHT//2 + 20, 100, 50)
        pygame.draw.rect(self.screen, BUTTON_COLOR, exit_rect)
        exit_text = self.small_font.render(txt["exit"], True, TEXT_COLOR)
        exit_text_rect = exit_text.get_rect(center=exit_rect.center)
        self.screen.blit(exit_text, exit_text_rect)
        self.game_over_buttons.append((exit_rect, "EXIT"))

    def handle_input(self, event, game):
        if event.type == pygame.MOUSEBUTTONDOWN:
            pos = pygame.mouse.get_pos()
            
            if game.game_over:
                if hasattr(self, 'game_over_buttons'):
                    for rect, action in self.game_over_buttons:
                        if rect.collidepoint(pos):
                            if action == "RESTART":
                                game.reset()
                            elif action == "EXIT":
                                pygame.quit()
                                import sys
                                sys.exit()
                return

            if game.state == "MENU":
                if hasattr(self, 'menu_buttons'):
                    for rect, mode, diff in self.menu_buttons:
                        if rect.collidepoint(pos):
                            game.start_game(mode, diff)
                
                # Check Language Button
                if hasattr(self, 'lang_btn_rect') and self.lang_btn_rect.collidepoint(pos):
                    game.toggle_language()
                    
                # Check Side Button
                if hasattr(self, 'side_btn_rect') and self.side_btn_rect.collidepoint(pos):
                    game.toggle_player_side()
                return

            # Check buttons
            if hasattr(self, 'undo_btn_rect') and self.undo_btn_rect.collidepoint(pos):
                game.undo()
                return
            if hasattr(self, 'restart_btn_rect') and self.restart_btn_rect.collidepoint(pos):
                game.reset()
                return

            # Check board
            # Convert pos to row/col
            # Radius is roughly 30 (cell size 60, dist to center 30)
            # Find nearest intersection
            c = round((pos[0] - self.board_x) / CELL_SIZE)
            r = round((pos[1] - self.board_y) / CELL_SIZE)
            
            if 0 <= r < ROWS and 0 <= c < COLS:
                # Check if click is close enough to intersection
                cx = self.board_x + c * CELL_SIZE
                cy = self.board_y + r * CELL_SIZE
                if (pos[0] - cx)**2 + (pos[1] - cy)**2 < 900: # 30^2
                    game.select(r, c)
