# Chinese Chess (Xiangqi) - AI Powered

A modern Chinese Chess game built with Python and Pygame, featuring a powerful AI opponent, smooth animations, and a polished user interface.

![Screenshot](screenshot.png) *(Note: Please replace with an actual screenshot)*

## Features

### 🧠 Smart AI Opponent
- **Advanced Engine**: Uses Minimax algorithm with Alpha-Beta pruning.
- **Dynamic Evaluation**: Assesses board positions based on material, piece activity, and game phases (Opening/Midgame/Endgame).
- **Opening Book**: Incorporates classic openings (Central Cannon, Screen Horse, Elephant, etc.) for varied gameplay.
- **Search Optimization**: Includes Move Ordering (MVV-LVA) and Quiescence Search to prevent the horizon effect.
- **Difficulty Levels**:
  - **Easy**: 30% chance to use opening book, lower search depth.
  - **Medium**: 70% chance to use opening book, balanced depth.
  - **Hard**: 100% opening book usage, deeper search with full optimization.

### 🎨 Modern UI & Experience
- **Visuals**: Dark theme with wood-texture board, piece shadows, and high-contrast colors.
- **Animations**: Smooth piece movement and capture animations.
- **Feedback**: "AI Thinking..." indicator, valid move highlights, and last move markers.
- **Language Support**: Toggle between English and Chinese (中文) at any time.
- **Side Selection**: Choose to play as Red (First) or Black (Second).

### ⚖️ Robust Game Rules
- **Victory Conditions**: Checkmate (Jiangjun) and Stalemate (Kunbi) detection.
- **Draw Rules**: 3-fold repetition detection to prevent infinite loops.
- **Move Validation**: Full implementation of Xiangqi movement rules, including blocking legs (Ma) and eyes (Xiang).

## Getting Started

### Prerequisites
- Python 3.6+
- Pygame

### Installation

1.  Clone the repository:
    ```bash
    git clone https://github.com/yourusername/xiangqiGame.git
    cd xiangqiGame
    ```

2.  Install dependencies:
    ```bash
    pip install -r requirements.txt
    ```

### How to Run

**Windows (Recommended):**
Double-click `start_game.bat` to automatically install dependencies and launch the game.

**Manual Launch:**
```bash
python main.py
```

## Controls

- **Mouse Left Click**: Select and move pieces.
- **UI Buttons**:
  - **Restart**: Reset the board.
  - **Undo**: Revert the last move (undoes both AI and player moves in PvAI mode).
  - **Language**: Switch interface language.
  - **Side**: Switch player side (Red/Black).

## Development Log

For a detailed history of changes and implementations, please refer to the [Development Log](DEV_LOG.md).

## License

This project is open-source and available under the MIT License.
