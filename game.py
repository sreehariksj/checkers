import pygame
from copy import deepcopy

pygame.init()

WIDTH = 800
HEIGHT = 800
ROWS, COLS = 8, 8
SQUARE_SIZE = WIDTH // COLS

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREEN = (0, 200, 0)
RED = (255, 0, 0)
GRAY = (128, 128, 128)
YELLOW = (255, 255, 0)


class Piece:
    def __init__(self, row, col, color):
        self.row = row
        self.col = col
        self.color = color
        self.king = False

    def make_king(self):
        self.king = True

    def draw(self, win):
        x = self.col * SQUARE_SIZE + SQUARE_SIZE // 2
        y = self.row * SQUARE_SIZE + SQUARE_SIZE // 2
        pygame.draw.circle(win, self.color, (x, y), SQUARE_SIZE // 2 - 5)
        if self.king:
            pygame.draw.circle(win, YELLOW, (x, y), SQUARE_SIZE // 2 - 15)


class Board:
    def __init__(self):
        self.board = [[None for _ in range(COLS)] for _ in range(ROWS)]
        self.setup()

    def setup(self):
        # Green pieces (player) at bottom
        for row in range(3):
            for col in range(COLS):
                if (row + col) % 2 == 1:
                    self.board[row][col] = Piece(row, col, GREEN)

        # Red pieces (AI) at top
        for row in range(5, 8):
            for col in range(COLS):
                if (row + col) % 2 == 1:
                    self.board[row][col] = Piece(row, col, RED)

    def draw(self, win):
        for row in range(ROWS):
            for col in range(COLS):
                color = WHITE if (row + col) % 2 == 0 else BLACK
                pygame.draw.rect(win, color, (col * SQUARE_SIZE,
                                 row * SQUARE_SIZE, SQUARE_SIZE, SQUARE_SIZE))

        for row in range(ROWS):
            for col in range(COLS):
                if self.board[row][col]:
                    self.board[row][col].draw(win)

    def get_valid_moves(self, piece):
        moves = {}
        directions = []

        if piece.color == GREEN:  # Player moves down
            directions = [(1, -1), (1, 1)]
        else:  # AI moves up
            directions = [(-1, -1), (-1, 1)]

        if piece.king:
            directions = [(1, -1), (1, 1), (-1, -1), (-1, 1)]

        # Normal moves
        for dr, dc in directions:
            r, c = piece.row + dr, piece.col + dc
            if 0 <= r < ROWS and 0 <= c < COLS and self.board[r][c] is None:
                moves[(r, c)] = []

        # Captures
        for dr, dc in directions:
            r, c = piece.row + dr, piece.col + dc
            if 0 <= r < ROWS and 0 <= c < COLS and self.board[r][c]:
                enemy = self.board[r][c]
                if enemy.color != piece.color:
                    jr, jc = r + dr, c + dc
                    if 0 <= jr < ROWS and 0 <= jc < COLS and self.board[jr][jc] is None:
                        moves[(jr, jc)] = [enemy]

        return moves

    def move(self, piece, row, col, captures):
        self.board[piece.row][piece.col] = None
        self.board[row][col] = piece
        piece.row = row
        piece.col = col

        for cap in captures:
            self.board[cap.row][cap.col] = None

        if (piece.color == GREEN and row == 7) or (piece.color == RED and row == 0):
            piece.make_king()

    def copy(self):
        new_board = Board()
        new_board.board = deepcopy(self.board)
        return new_board

    def evaluate(self):
        score = 0
        for row in self.board:
            for piece in row:
                if piece:
                    val = 1 + (0.5 if piece.king else 0)
                    score += val if piece.color == RED else -val
        return score

    def get_all_moves(self, color):
        moves = []
        for row in range(ROWS):
            for col in range(COLS):
                piece = self.board[row][col]
                if piece and piece.color == color:
                    valid = self.get_valid_moves(piece)
                    for move, captures in valid.items():
                        new_board = self.copy()
                        p = new_board.board[piece.row][piece.col]
                        new_board.move(p, move[0], move[1], captures)
                        moves.append(new_board)
        return moves


def minimax(board, depth, is_max):
    if depth == 0:
        return board.evaluate(), board

    moves = board.get_all_moves(RED if is_max else GREEN)
    if not moves:
        return board.evaluate(), board

    if is_max:
        best_eval = float('-inf')
        best_board = moves[0]
        for move in moves:
            eval_score, _ = minimax(move, depth - 1, False)
            if eval_score > best_eval:
                best_eval = eval_score
                best_board = move
        return best_eval, best_board
    else:
        best_eval = float('inf')
        best_board = moves[0]
        for move in moves:
            eval_score, _ = minimax(move, depth - 1, True)
            if eval_score < best_eval:
                best_eval = eval_score
                best_board = move
        return best_eval, best_board


class Game:
    def __init__(self):
        self.board = Board()
        self.selected = None
        self.valid_moves = {}
        self.turn = GREEN

    def select(self, row, col):
        if self.turn != GREEN:
            return

        if self.selected:
            if (row, col) in self.valid_moves:
                piece = self.board.board[self.selected[0]][self.selected[1]]
                self.board.move(piece, row, col, self.valid_moves[(row, col)])
                self.selected = None
                self.valid_moves = {}
                self.turn = RED
            return

        piece = self.board.board[row][col]
        if piece and piece.color == GREEN:
            self.selected = (row, col)
            moves = self.board.get_valid_moves(piece)
            self.valid_moves = moves


def main():
    win = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Checkers - Green vs Red AI")
    clock = pygame.time.Clock()
    game = Game()
    ai_timer = 0

    running = True
    while running:
        clock.tick(60)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.MOUSEBUTTONDOWN:
                x, y = pygame.mouse.get_pos()
                game.select(y // SQUARE_SIZE, x // SQUARE_SIZE)

        # AI move with delay
        if game.turn == RED:
            ai_timer += 1
            if ai_timer > 60:
                _, new_board = minimax(game.board, 1, True)
                game.board = new_board
                game.turn = GREEN
                ai_timer = 0

        game.board.draw(win)

        # Draw selected piece
        if game.selected:
            row, col = game.selected
            pygame.draw.circle(win, YELLOW, (col * SQUARE_SIZE + SQUARE_SIZE //
                               2, row * SQUARE_SIZE + SQUARE_SIZE // 2), SQUARE_SIZE // 2)

        # Draw valid moves
        for move in game.valid_moves:
            row, col = move
            pygame.draw.circle(win, YELLOW, (col * SQUARE_SIZE +
                               SQUARE_SIZE // 2, row * SQUARE_SIZE + SQUARE_SIZE // 2), 15)

        pygame.display.update()

    pygame.quit()


if __name__ == "__main__":
    main()
