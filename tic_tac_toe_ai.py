import sys
import pygame
import numpy as np

pygame.init()

# COLORS 
WHITE = (255, 255, 255)
YELLOW = (255, 255, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLACK = (0, 0, 0)

# DIMENSIONS 
WIDTH = 300
HEIGHT = 360
LINE_WIDTH = 5
WIN_LINE_WIDTH = 8
BOARD_ROWS = 3
BOARD_COLS = 3
SQUARE_SIZE = WIDTH // BOARD_COLS
OFFSET = 60  # space for scoreboard

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Tic Tac Toe AI")

board = np.zeros((BOARD_ROWS, BOARD_COLS))

# SCOREBOARD 
player_score = 0
ai_score = 0
draw_score = 0

win_line = None  # stores winning line info

# DRAW GRID
def draw_lines(color=WHITE):
    for i in range(1, BOARD_ROWS):
        pygame.draw.line(screen, color, (0, OFFSET + SQUARE_SIZE * i),
                         (WIDTH, OFFSET + SQUARE_SIZE * i), LINE_WIDTH)
        pygame.draw.line(screen, color, (SQUARE_SIZE * i, OFFSET),
                         (SQUARE_SIZE * i, HEIGHT), LINE_WIDTH)

# DRAW X & O 
def draw_figures(color=WHITE):
    for row in range(BOARD_ROWS):
        for col in range(BOARD_COLS):
            x = col * SQUARE_SIZE + SQUARE_SIZE // 2
            y = OFFSET + row * SQUARE_SIZE + SQUARE_SIZE // 2

            if board[row][col] == 1:
                pygame.draw.circle(screen, color, (x, y), SQUARE_SIZE // 3, 15)
            elif board[row][col] == 2:
                pygame.draw.line(screen, color,
                                 (x - 30, y - 30), (x + 30, y + 30), 15)
                pygame.draw.line(screen, color,
                                 (x - 30, y + 30), (x + 30, y - 30), 15)

# GAME LOGIC 
def available_square(row, col):
    return board[row][col] == 0

def mark_square(row, col, player):
    board[row][col] = player

def is_board_full():
    return not np.any(board == 0)

def check_win(player):
    global win_line

    # Rows
    for row in range(3):
        if all(board[row, :] == player):
            win_line = ('row', row)
            return True

    # Columns
    for col in range(3):
        if all(board[:, col] == player):
            win_line = ('col', col)
            return True

    # Diagonals
    if all(board[i][i] == player for i in range(3)):
        win_line = ('diag', 0)
        return True

    if all(board[i][2 - i] == player for i in range(3)):
        win_line = ('diag', 1)
        return True

    return False

# DRAW WIN LINE
def draw_winning_line(color):
    if not win_line:
        return

    kind, index = win_line

    if kind == 'row':
        y = OFFSET + index * SQUARE_SIZE + SQUARE_SIZE // 2
        pygame.draw.line(screen, color, (10, y), (WIDTH - 10, y), WIN_LINE_WIDTH)

    elif kind == 'col':
        x = index * SQUARE_SIZE + SQUARE_SIZE // 2
        pygame.draw.line(screen, color, (x, OFFSET + 10),
                         (x, HEIGHT - 10), WIN_LINE_WIDTH)

    elif kind == 'diag':
        if index == 0:
            pygame.draw.line(screen, color,
                             (10, OFFSET + 10),
                             (WIDTH - 10, HEIGHT - 10),
                             WIN_LINE_WIDTH)
        else:
            pygame.draw.line(screen, color,
                             (WIDTH - 10, OFFSET + 10),
                             (10, HEIGHT - 10),
                             WIN_LINE_WIDTH)

# MINIMAX AI 
def minimax(is_max):
    if check_win(2):
        return 1
    if check_win(1):
        return -1
    if is_board_full():
        return 0

    if is_max:
        best = -1000
        for r in range(3):
            for c in range(3):
                if board[r][c] == 0:
                    board[r][c] = 2
                    best = max(best, minimax(False))
                    board[r][c] = 0
        return best
    else:
        best = 1000
        for r in range(3):
            for c in range(3):
                if board[r][c] == 0:
                    board[r][c] = 1
                    best = min(best, minimax(True))
                    board[r][c] = 0
        return best

def best_move():
    best_score = -1000
    move = None
    for r in range(3):
        for c in range(3):
            if board[r][c] == 0:
                board[r][c] = 2
                score = minimax(False)
                board[r][c] = 0
                if score > best_score:
                    best_score = score
                    move = (r, c)
    if move:
        mark_square(move[0], move[1], 2)

#  UI HELPERS
def draw_scoreboard():
    font = pygame.font.SysFont(None, 24)
    text = f"Player: {player_score}   AI: {ai_score}   Draws: {draw_score}"
    screen.blit(font.render(text, True, WHITE), (10, 5))

def display_message(text, color):
    font = pygame.font.SysFont(None, 36)
    msg = font.render(text, True, color)
    screen.blit(msg, (WIDTH // 2 - msg.get_width() // 2, 30))

def restart_game():
    global win_line
    board.fill(0)
    win_line = None

# GAME STATE
player = 1
game_over = False
draw = False

# MAIN LOOP
while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            sys.exit()

        if event.type == pygame.KEYDOWN and event.key == pygame.K_r:
            game_over = False
            draw = False
            restart_game()

        if event.type == pygame.MOUSEBUTTONDOWN and not game_over:
            mouseX = event.pos[0] // SQUARE_SIZE
            mouseY = (event.pos[1] - OFFSET) // SQUARE_SIZE

            if 0 <= mouseY < 3 and available_square(mouseY, mouseX):
                mark_square(mouseY, mouseX, player)

                if check_win(1):
                    game_over = True
                    player_score += 1
                elif is_board_full():
                    game_over = True
                    draw = True
                    draw_score += 1

                if not game_over:
                    best_move()
                    if check_win(2):
                        game_over = True
                        ai_score += 1
                    elif is_board_full():
                        game_over = True
                        draw = True
                        draw_score += 1

    screen.fill(BLACK)
    draw_scoreboard()
    draw_lines()
    draw_figures()

    if game_over:
        if win_line:
            color = GREEN if check_win(1) else RED
            draw_winning_line(color)

        if check_win(1):
            display_message("YOU WIN", GREEN)
        elif check_win(2):
            display_message("AI WINS", RED)
        elif draw:
            display_message("MATCH TIED", YELLOW)

    pygame.display.update()
