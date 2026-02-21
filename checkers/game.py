import pygame
from .constants import RED, WHITE, ROWS, COLS, BLUE, SQUARE_SIZE, GREEN
from .board import Board

row, col = ROWS, COLS


class Game():
    def __init__(self, win):
        self._init()
        self.win = win

    def update(self):
        self.board.draw(self.win)
        self.draw_valid_moves(self.valid_moves)
        pygame.display.update()

    def _init(self):
        self.selected = None
        self.board = Board()
        self.turn = RED
        self.valid_moves = {}

    def winner(self):
        return self.board.winner()

    def reset(self):
        self._init()

    def select(self, row, col):
        if self.selected:
            result, turn_changed = self._move(row, col)
            if not result:
                self.selected = None
                self.select(row, col)
            else:
                if turn_changed:
                    self.selected = None
                    self.valid_moves = {}

        piece = self.board.get_piece(row, col)
        if piece != 0 and piece.color == self.turn:
            self.selected = piece
            self.valid_moves = self.board.get_valid_moves(piece)
            return True

        return False

    def _move(self, row, col):
        piece = self.board.get_piece(row, col)
        if self.selected and (row, col) in self.valid_moves and self.selected.color == self.turn:
            self.board.move(self.selected, row, col)
            skipped = self.valid_moves[(row, col)]
            if skipped:
                self.board.remove(skipped)
                # Check if the piece can make another jump
                new_valid_moves = self.board.get_valid_moves(self.selected)
                jumps_available = any(
                    len(skips) > 0 for skips in new_valid_moves.values() if skips)
                if jumps_available:
                    self.valid_moves = new_valid_moves
                    return True, False  # Move successful, turn not changed
                else:
                    self.change_turn()
                    return True, True  # Move successful, turn changed
            else:
                self.change_turn()
                return True, True  # Move successful, turn changed
        else:
            return False, False  # Move failed

    def draw_valid_moves(self, moves):
        for move in moves:
            row, col = move
            pygame.draw.circle(self.win, BLUE, (col * SQUARE_SIZE +
                               SQUARE_SIZE // 2, row * SQUARE_SIZE + SQUARE_SIZE // 2), 40)

    def change_turn(self):
        self.valid_moves = {}
        if self.turn == RED:
            self.turn = WHITE
        else:
            self.turn = RED

    def winner(self):
        if self.board.white_left <= 0:
            return RED
        elif self.board.red_left <= 0:.
            return WHITE
        else:
            return None

    def get_board(self):
        return self.board

    def ai_move(self, board):
        self.board = board
        self.change_turn()
