import pygame

EMPTY = " "
BLACK = "B"
WHITE = "W"
WEIGHT_MATRIX = [
    [ 100, -20, 10,  5,  5, 10, -20, 100],
    [ -20, -50, -2, -2, -2, -2, -50, -20],
    [  10,  -2,  1,  1,  1,  1,  -2,  10],
    [   5,  -2,  1,  0,  0,  1,  -2,   5],
    [   5,  -2,  1,  0,  0,  1,  -2,   5],
    [  10,  -2,  1,  1,  1,  1,  -2,  10],
    [ -20, -50, -2, -2, -2, -2, -50, -20],
    [ 100, -20, 10,  5,  5, 10, -20, 100],
]

class Game:
    def __init__(self, x, y): # should be 8x8
        self.board = []
        self.size = (x, y)
        self.current_turn = "White"
    def make_board(self):
        for i in range(self.size[0]):
            self.board.append([])
        for i in range (self.size[0]):
            for j in range(self.size[1]):
                self.board[i].append(EMPTY)
        self.board[3][3] = WHITE
        self.board[4][4] = WHITE
        self.board[3][4] = BLACK
        self.board[4][3] = BLACK
    def clone(self):
         new_model = self.board
         return new_model
    def get_flips(self, row, col, dr, dc):
        flips = []
        curr_row = row + dr
        curr_col = col + dc
        while self._in_bounds(curr_row, curr_col):
            cell = self.board[curr_row][curr_col]
            if cell == BLACK:
                pass
    def _in_bounds(self, r, c):
        return 0 <= r < 8 and 0 <= c < 8 

class MinimaxAI:
    def __init__(self):
        pass