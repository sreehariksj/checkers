import pygame
import random
from copy import deepcopy

pygame.init()

# Constants
WIDTH = 800
HEIGHT = 800
ROWS, COLS = 8, 8
SQUARE_SIZE = WIDTH // COLS

# Colors
RED = (0, 0, 0)  # Placeholder, will use PLAYER_COLOR
WHITE = (0, 0, 0)  # Placeholder, will use ENEMY_COLOR
PLAYER_COLOR = (0, 200, 0)  # Green for player (RED pieces)
ENEMY_COLOR = (255, 0, 0)    # Red for enemy (WHITE pieces)
BLACK = (0, 0, 0)
BOARD_WHITE = (255, 255, 255)
GRAY = (128, 128, 128)
BLUE = (0, 0, 255)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)


class Piece:
    def __init__(self, row, col, color):
        self.row = row
        self.col = col
        self.color = color
        self.king = False
        self.x = col * SQUARE_SIZE + SQUARE_SIZE // 2
        self.y = row * SQUARE_SIZE + SQUARE_SIZE // 2

    def make_king(self):
        self.king = True

    def move(self, row, col):
        self.row = row
        self.col = col
        self.x = col * SQUARE_SIZE + SQUARE_SIZE // 2
        self.y = row * SQUARE_SIZE + SQUARE_SIZE // 2

    def draw(self, win):
        # Player pieces (RED in game logic) are GREEN, AI pieces (WHITE) are RED
        if self.color == RED:  # Player - show as GREEN
            color = PLAYER_COLOR
        else:  # AI - show as ENEMY_COLOR (RED)
            color = ENEMY_COLOR
        pygame.draw.circle(win, color, (self.x, self.y), SQUARE_SIZE // 2 - 5)
        if self.king:
            pygame.draw.circle(win, GRAY, (self.x, self.y),
                               SQUARE_SIZE // 2 - 10)


class Board:
    def __init__(self):
        self.pieces = [[None for _ in range(COLS)] for _ in range(ROWS)]
        self.create_board()

    def create_board(self):
        # Red pieces (bottom)
        for row in range(3):
            for col in range(COLS):
                if (row + col) % 2 == 1:
                    self.pieces[row][col] = Piece(row, col, RED)

        # White pieces (top)
        for row in range(5, 8):
            for col in range(COLS):
                if (row + col) % 2 == 1:
                    self.pieces[row][col] = Piece(row, col, WHITE)

    def draw(self, win):
        for row in range(ROWS):
            for col in range(COLS):
                color = BOARD_WHITE if (row + col) % 2 == 0 else BLACK
                pygame.draw.rect(win, color, (col * SQUARE_SIZE,
                                 row * SQUARE_SIZE, SQUARE_SIZE, SQUARE_SIZE))

        for row in range(ROWS):
            for col in range(COLS):
                if self.pieces[row][col]:
                    self.pieces[row][col].draw(win)

    def get_piece(self, row, col):
        if 0 <= row < ROWS and 0 <= col < COLS:
            return self.pieces[row][col]
        return None

    def move_piece(self, piece, row, col):
        self.pieces[piece.row][piece.col] = None
        self.pieces[row][col] = piece
        piece.move(row, col)

        if (piece.color == RED and row == ROWS - 1) or (piece.color == WHITE and row == 0):
            piece.make_king()

    def get_valid_moves(self, piece):
        moves = {}
        directions = [(-1, -1), (-1, 1)
                      ] if piece.color == WHITE else [(1, -1), (1, 1)]

        if piece.king:
            directions = [(-1, -1), (-1, 1), (1, -1), (1, 1)]

        # Regular moves
        for dr, dc in directions:
            r, c = piece.row + dr, piece.col + dc
            if 0 <= r < ROWS and 0 <= c < COLS and self.pieces[r][c] is None:
                moves[(r, c)] = []

        # Capture moves (jumps)
        for dr, dc in directions:
            r, c = piece.row + dr, piece.col + dc
            if 0 <= r < ROWS and 0 <= c < COLS:
                target = self.pieces[r][c]
                if target and target.color != piece.color:
                    jr, jc = r + dr, c + dc
                    if 0 <= jr < ROWS and 0 <= jc < COLS and self.pieces[jr][jc] is None:
                        if (jr, jc) not in moves:
                            moves[(jr, jc)] = [target]

        return moves

    def copy(self):
        new_board = Board()
        new_board.pieces = deepcopy(self.pieces)
        return new_board

    def evaluate(self):
        score = 0
        for row in self.pieces:
            for piece in row:
                if piece:
                    value = 1 + (0.5 if piece.king else 0)
                    if piece.color == WHITE:
                        score += value * (1 + piece.row / 8)
                    else:
                        score -= value * (1 + (7 - piece.row) / 8)
        return score

    def get_all_moves(self, color):
        moves = []
        for row in range(ROWS):
            for col in range(COLS):
                piece = self.pieces[row][col]
                if piece and piece.color == color:
                    valid = self.get_valid_moves(piece)
                    for move, captured in valid.items():
                        board_copy = self.copy()
                        piece_copy = board_copy.pieces[piece.row][piece.col]
                        board_copy.move_piece(piece_copy, move[0], move[1])
                        for cap in captured:
                            board_copy.pieces[cap.row][cap.col] = None
                        moves.append(board_copy)
        return moves

    def is_game_over(self):
        red_moves = self.get_all_moves(RED)
        white_moves = self.get_all_moves(WHITE)
        if not red_moves:
            return "WHITE"
        if not white_moves:
            return "RED"
        return None


def minimax(board, depth, is_maximizing):
    if depth == 0 or board.is_game_over():
        return board.evaluate(), board

    if is_maximizing:
        best_eval = float('-inf')
        best_board = None
        for move in board.get_all_moves(WHITE):
            eval_score, _ = minimax(move, depth - 1, False)
            if eval_score > best_eval:
                best_eval = eval_score
                best_board = move
        return best_eval, best_board if best_board else board
    else:
        best_eval = float('inf')
        best_board = None
        for move in board.get_all_moves(RED):
            eval_score, _ = minimax(move, depth - 1, True)
            if eval_score < best_eval:
                best_eval = eval_score
                best_board = move
        return best_eval, best_board if best_board else board


class Game:
    def __init__(self):
        self.board = Board()
        self.selected = None
        self.valid_moves = {}
        self.turn = RED

    def select(self, row, col):
        if self.selected:
            self.move(row, col)
            return  # Exit after move attempt
            self.selected = piece
            self.valid_moves = self.board.get_valid_moves(piece)

    def move(self, row, col):
        if self.selected and (row, col) in self.valid_moves:
            self.board.move_piece(self.selected, row, col)

            # Remove captured pieces
            for captured in self.valid_moves[(row, col)]:
                self.board.pieces[captured.row][captured.col] = None

            self.selected = None
            self.valid_moves = {}
            self.turn = WHITE if self.turn == RED else RED


def main():
    win = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Checkers vs AI")
    clock = pygame.time.Clock()
    game = Game()
    ai_delay = 0

    running = True
    while running:
        clock.tick(60)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.MOUSEBUTTONDOWN and game.turn == RED:
                x, y = pygame.mouse.get_pos()
                row, col = y // SQUARE_SIZE, x // SQUARE_SIZE
                game.select(row, col)

        # AI turn with delay
        if game.turn == WHITE:
            ai_delay += 1
            if ai_delay > 60:  # Wait 1 second before AI moves
                _, new_board = minimax(game.board, 2, True)
                game.board = new_board
                game.turn = RED
                ai_delay = 0

        winner = game.board.is_game_over()
        if winner:
            print(winner + " wins!")
            running = False

        game.board.draw(win)

        # Draw valid moves
        for move in game.valid_moves:
            pygame.draw.circle(
                win, GREEN, (move[1] * SQUARE_SIZE + SQUARE_SIZE // 2, move[0] * SQUARE_SIZE + SQUARE_SIZE // 2), 10)

        pygame.display.update()

    pygame.quit()


if __name__ == "__main__":
    main()
