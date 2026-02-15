import sys
import pygame
from src.constants import *
from src.game import Game
from src.ui import UI

def main():
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("Chinese Chess (Xiangqi)")
    clock = pygame.time.Clock()
    
    game = Game()
    ui = UI(screen)
    
    running = True
    while running:
        clock.tick(FPS)
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            
            # Pass events to UI/Game
            ui.handle_input(event, game)
            
        # AI Move
        # Logic: If Playing AI mode, and current turn is NOT player's side
        is_ai_turn = False
        if game.mode == "AI":
            ai_side = BLACK_SIDE if game.player_side == RED_SIDE else RED_SIDE
            if game.turn == ai_side:
                is_ai_turn = True

        if game.state == "PLAYING" and is_ai_turn and not game.game_over and not game.animating_piece:
            # Only start AI logic if not already thinking/animating
            if not game.ai_thinking:
                game.ai_thinking = True
                game.ai_move()
            else:
                # Check if AI thread finished
                game.check_ai_thread()
            
        # Update Animation
        if game.animating_piece:
            game.update_animation()

        ui.draw(game)
        pygame.display.flip()
        
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
