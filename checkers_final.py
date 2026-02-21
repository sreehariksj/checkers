import pygame
from copy import deepcopy
import os

pygame.init()

WIDTH = 600
HEIGHT = 600
ROWS, COLS = 8, 8
SQUARE_SIZE = WIDTH // COLS

# Colors - CLEAR ASSIGNMENT
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREEN = (0, 200, 0)        # YOUR PIECES
RED = (255, 0, 0)          # AI PIECES
YELLOW = (255, 255, 0)

# Load king image
KING_IMG = None
try:
    KING_IMG = pygame.image.load('Assets/crown.png')
    KING_IMG = pygame.transform.scale(
        KING_IMG, (SQUARE_SIZE - 10, SQUARE_SIZE - 10))
except:
    KING_IMG = None  # Fallback if image not found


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

        # Draw piece circle
        pygame.draw.circle(win, self.color, (x, y), SQUARE_SIZE // 2 - 5)

        # Draw king image if king
        if self.king and KING_IMG:
            win.blit(KING_IMG, (x - SQUARE_SIZE //
                     2 + 5, y - SQUARE_SIZE // 2 + 5))


class Board:
    def __init__(self):
        self.board = [[None for _ in range(COLS)] for _ in range(ROWS)]
        self.setup()

    def setup(self):
        # RED pieces (AI) at TOP rows 0-2
        for row in range(3):
            for col in range(COLS):
                if (row + col) % 2 == 1:
                    self.board[row][col] = Piece(row, col, RED)

        # GREEN pieces (player) at BOTTOM rows 5-7
        for row in range(5, 8):
            for col in range(COLS):
                if (row + col) % 2 == 1:
                    self.board[row][col] = Piece(row, col, GREEN)

    def draw(self, win):
        # Draw checkerboard
        for row in range(ROWS):
            for col in range(COLS):
                color = WHITE if (row + col) % 2 == 0 else BLACK
                pygame.draw.rect(win, color, (col * SQUARE_SIZE,
                                 row * SQUARE_SIZE, SQUARE_SIZE, SQUARE_SIZE))

        # Draw pieces
        for row in range(ROWS):
            for col in range(COLS):
                if self.board[row][col]:
                    self.board[row][col].draw(win)

    def get_valid_moves(self, piece):
        """Get all valid moves and captures for a piece"""
        moves = {}

        # Determine movement directions based on piece type and color
        if piece.king:
            # Kings can move in all diagonal directions
            directions = [(1, -1), (1, 1), (-1, -1), (-1, 1)]
        elif piece.color == GREEN:  # GREEN is at BOTTOM (rows 5-7), moves UP
            directions = [(-1, -1), (-1, 1)]
        else:  # RED is at TOP (rows 0-2), moves DOWN
            directions = [(1, -1), (1, 1)]

        # Check all diagonal directions for regular moves
        for dr, dc in directions:
            r, c = piece.row + dr, piece.col + dc
            # Only add if in bounds and square is empty
            if 0 <= r < ROWS and 0 <= c < COLS:
                if self.board[r][c] is None:
                    moves[(r, c)] = []

        # Check for capture moves (jump over opponent)
        for dr, dc in directions:
            r, c = piece.row + dr, piece.col + dc
            # Check if there's an opponent piece adjacent
            if 0 <= r < ROWS and 0 <= c < COLS:
                adjacent_piece = self.board[r][c]
                if adjacent_piece and adjacent_piece.color != piece.color:
                    # Check if we can land beyond the opponent
                    jr, jc = r + dr, c + dc
                    if 0 <= jr < ROWS and 0 <= jc < COLS:
                        if self.board[jr][jc] is None:
                            moves[(jr, jc)] = [adjacent_piece]

        return moves

    def move(self, piece, row, col, captures):
        """Execute a move, removing captures and promoting if needed"""
        self.board[piece.row][piece.col] = None
        self.board[row][col] = piece
        piece.row = row
        piece.col = col

        # Remove captured pieces
        for cap in captures:
            self.board[cap.row][cap.col] = None

        # King promotion - GREEN at top (row 0), RED at bottom (row 7)
        if piece.color == GREEN and row == 0:  # GREEN moves UP to row 0
            piece.make_king()
        elif piece.color == RED and row == ROWS - 1:  # RED moves DOWN to row 7
            piece.make_king()

    def copy(self):
        """Create a deep copy of the board"""
        new_board = Board()
        new_board.board = deepcopy(self.board)
        return new_board

    def evaluate(self):
        """Evaluate board state for AI (positive = RED winning, negative = GREEN winning)"""
        score = 0
        for row in self.board:
            for piece in row:
                if piece:
                    val = 1 + (0.5 if piece.king else 0)
                    if piece.color == RED:
                        score += val
                    else:
                        score -= val
        return score

    def get_all_moves(self, color):
        """Get all possible board states after moves by given color"""
        moves = []
        for row in range(ROWS):
            for col in range(COLS):
                piece = self.board[row][col]
                if piece and piece.color == color:
                    valid = self.get_valid_moves(piece)
                    for move_pos, captures in valid.items():
                        new_board = self.copy()
                        p = new_board.board[piece.row][piece.col]
                        new_board.move(p, move_pos[0], move_pos[1], captures)
                        moves.append(new_board)
        return moves


def minimax(board, depth, is_max):
    """Minimax algorithm for AI decision making"""
    if depth == 0:
        return board.evaluate(), board

    color = RED if is_max else GREEN
    moves = board.get_all_moves(color)

    if not moves:
        return board.evaluate(), board

    if is_max:
        best_eval = float('-inf')
        best_board = moves[0]
        for move_board in moves:
            eval_score, _ = minimax(move_board, depth - 1, False)
            if eval_score > best_eval:
                best_eval = eval_score
                best_board = move_board
        return best_eval, best_board
    else:
        best_eval = float('inf')
        best_board = moves[0]
        for move_board in moves:
            eval_score, _ = minimax(move_board, depth - 1, True)
            if eval_score < best_eval:
                best_eval = eval_score
                best_board = move_board
        return best_eval, best_board


class Game:
    def __init__(self):
        self.board = Board()
        self.selected = None
        self.valid_moves = {}
        self.turn = GREEN

    def select(self, row, col):
        """ONLY GREEN PLAYER CAN MOVE - NO AUTO MOVEMENT"""
        if self.turn != GREEN:
            return

        piece = self.board.board[row][col]

        # First click: select a green piece
        if not self.selected:
            if piece and piece.color == GREEN:
                self.selected = (row, col)
                self.valid_moves = self.board.get_valid_moves(piece)
            return

        # SECOND CLICK: CHECK MOVE FIRST BEFORE ANYTHING ELSE
        if (row, col) in self.valid_moves:
            src_piece = self.board.board[self.selected[0]][self.selected[1]]
            self.board.move(src_piece, row, col, self.valid_moves[(row, col)])
            self.selected = None
            self.valid_moves = {}
            self.turn = RED
            return

        # If clicking another green piece, select it instead
        if piece and piece.color == GREEN:
            self.selected = (row, col)
            self.valid_moves = self.board.get_valid_moves(piece)
            return

        # Invalid click - deselect
        self.selected = None
        self.valid_moves = {}


def main():
    win = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Checkers - GREEN (You) vs RED (AI)")
    clock = pygame.time.Clock()

    game = Game()
    ai_timer = 0
    AI_DELAY = 60  # 60 frames = 1 second at 60 FPS

    running = True
    while running:
        clock.tick(60)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.MOUSEBUTTONDOWN:
                x, y = pygame.mouse.get_pos()
                row = y // SQUARE_SIZE
                col = x // SQUARE_SIZE
                game.select(row, col)

        # Count RED pieces to determine difficulty
        red_count = sum(
            1 for row in game.board.board for piece in row if piece and piece.color == RED)
        # Difficulty increases as you capture RED pieces
        # 12 pieces = depth 1 (easy), 8 pieces = depth 2, 4 pieces = depth 3 (hard)
        ai_depth = 1 + (12 - red_count) // 4

        # AI makes move after delay
        if game.turn == RED:
            ai_timer += 1
            if ai_timer > AI_DELAY:
                _, new_board = minimax(game.board, ai_depth, True)
                game.board = new_board
                game.turn = GREEN
                ai_timer = 0

        # Draw game
        game.board.draw(win)

        # Highlight selected piece
        if game.selected:
            row, col = game.selected
            pygame.draw.circle(win, YELLOW, (col * SQUARE_SIZE + SQUARE_SIZE // 2,
                               row * SQUARE_SIZE + SQUARE_SIZE // 2), SQUARE_SIZE // 2)

        # Highlight valid moves
        for move in game.valid_moves:
            row, col = move
            pygame.draw.circle(win, YELLOW, (col * SQUARE_SIZE + SQUARE_SIZE // 2,
                               row * SQUARE_SIZE + SQUARE_SIZE // 2), 15)

        pygame.display.update()

    pygame.quit()


if __name__ == "__main__":
    main()
