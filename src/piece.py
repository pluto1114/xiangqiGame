from .constants import *

class Piece:
    def __init__(self, row, col, color, name_zh):
        self.row = row
        self.col = col
        self.color = color  # RED_SIDE or BLACK_SIDE
        self.name_zh = name_zh  # Chinese character
        self.selected = False
        
    def move(self, row, col):
        self.row = row
        self.col = col

    def __repr__(self):
        return f"{'Red' if self.color == RED_SIDE else 'Black'} {self.name_zh} ({self.col}, {self.row})"
