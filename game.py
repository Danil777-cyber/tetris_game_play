import random

import pygame


WIDTH, HEIGHT = 500, 560
CELL = 25
COLS, ROWS = 10, 20
BOARD_LEFT, BOARD_TOP = 35, 30
BOARD_WIDTH, BOARD_HEIGHT = COLS * CELL, ROWS * CELL

BACKGROUND = (18, 18, 28)
GRID_COLOR = (38, 40, 54)
TEXT_COLOR = (235, 235, 245)

SHAPES = {
    "I": [(-1, 0), (0, 0), (1, 0), (2, 0)],
    "O": [(0, 0), (1, 0), (0, 1), (1, 1)],
    "T": [(-1, 0), (0, 0), (1, 0), (0, 1)],
    "S": [(0, 0), (1, 0), (-1, 1), (0, 1)],
    "Z": [(-1, 0), (0, 0), (0, 1), (1, 1)],
    "J": [(-1, 0), (0, 0), (1, 0), (1, 1)],
    "L": [(-1, 0), (0, 0), (1, 0), (-1, 1)],
}

COLORS = {
    "I": ((34, 211, 238), (165, 243, 252)),
    "O": ((250, 204, 21), (254, 240, 138)),
    "T": ((168, 85, 247), (216, 180, 254)),
    "S": ((74, 222, 128), (187, 247, 208)),
    "Z": ((248, 113, 113), (254, 202, 202)),
    "J": ((96, 165, 250), (191, 219, 254)),
    "L": ((249, 115, 22), (253, 186, 116)),
}


class Piece:
    def __init__(self, shape):
        self.shape = shape
        self.offsets = list(SHAPES[shape])
        self.x = COLS // 2
        self.y = 0

    @property
    def color(self):
        return COLORS[self.shape]

    def cells(self, x=None, y=None, offsets=None):
        base_x = self.x if x is None else x
        base_y = self.y if y is None else y
        piece_offsets = self.offsets if offsets is None else offsets
        return [(base_x + dx, base_y + dy) for dx, dy in piece_offsets]


class Tetris:
    def __init__(self):
        self.board = [[None for _ in range(COLS)] for _ in range(ROWS)]
        self.score = 0
        self.lines = 0
        self.game_over = False
        self.fall_elapsed = 0.0
        self.next_shapes = [random.choice(list(SHAPES)) for _ in range(3)]
        self.active = self._next_piece()

    def _next_piece(self):
        shape = self.next_shapes.pop(0)
        self.next_shapes.append(random.choice(list(SHAPES)))
        piece = Piece(shape)
        if not self._fits(piece):
            self.game_over = True
        return piece

    def _fits(self, piece, x=None, y=None, offsets=None):
        for cell_x, cell_y in piece.cells(x, y, offsets):
            if cell_x < 0 or cell_x >= COLS or cell_y >= ROWS:
                return False
            if cell_y >= 0 and self.board[cell_y][cell_x] is not None:
                return False
        return True

    def move(self, dx, dy):
        if self._fits(self.active, self.active.x + dx, self.active.y + dy):
            self.active.x += dx
            self.active.y += dy
            return True
        return False

    def rotate(self):
        if self.active.shape == "O":
            return
        rotated = [(-dy, dx) for dx, dy in self.active.offsets]
        for shift in (0, -1, 1, -2, 2):
            if self._fits(self.active, self.active.x + shift, offsets=rotated):
                self.active.x += shift
                self.active.offsets = rotated
                return

    def step_down(self):
        if not self.move(0, 1):
            self._lock_piece()

    def hard_drop(self):
        while self.move(0, 1):
            pass
        self._lock_piece()

    def _lock_piece(self):
        for x, y in self.active.cells():
            if y < 0:
                self.game_over = True
                return
            self.board[y][x] = self.active.color

        remaining_rows = [row for row in self.board if any(cell is None for cell in row)]
        cleared = ROWS - len(remaining_rows)
        self.board = [[None for _ in range(COLS)] for _ in range(cleared)] + remaining_rows
        self.lines += cleared
        self.score += (0, 100, 300, 500, 800)[cleared]
        self.active = self._next_piece()
        self.fall_elapsed = 0.0

    def update(self, elapsed, soft_drop):
        if self.game_over:
            return
        self.fall_elapsed += elapsed
        interval = 0.06 if soft_drop else 0.55
        while self.fall_elapsed >= interval and not self.game_over:
            self.fall_elapsed -= interval
            self.step_down()

    def draw(self, screen, font, small_font):
        screen.fill(BACKGROUND)
        pygame.draw.rect(
            screen,
            (28, 30, 43),
            (BOARD_LEFT - 3, BOARD_TOP - 3, BOARD_WIDTH + 6, BOARD_HEIGHT + 6),
        )

        for y in range(ROWS):
            for x in range(COLS):
                rect = (BOARD_LEFT + x * CELL, BOARD_TOP + y * CELL, CELL, CELL)
                pygame.draw.rect(screen, GRID_COLOR, rect, width=1)
                color = self.board[y][x]
                if color is not None:
                    draw_block(screen, x, y, *color)

        if not self.game_over:
            for x, y in self.active.cells():
                if y >= 0:
                    draw_block(screen, x, y, *self.active.color)

        panel_x = BOARD_LEFT + BOARD_WIDTH + 25
        screen.blit(font.render("TETRIS", True, TEXT_COLOR), (panel_x, BOARD_TOP))
        screen.blit(small_font.render("SCORE", True, TEXT_COLOR), (panel_x, 85))
        screen.blit(font.render(str(self.score), True, TEXT_COLOR), (panel_x, 108))
        screen.blit(small_font.render("LINES", True, TEXT_COLOR), (panel_x, 155))
        screen.blit(font.render(str(self.lines), True, TEXT_COLOR), (panel_x, 178))
        screen.blit(small_font.render("NEXT", True, TEXT_COLOR), (panel_x, 230))

        preview = Piece(self.next_shapes[0])
        for x, y in preview.cells(12, 10):
            draw_block(
                screen,
                x,
                y,
                *preview.color,
                origin=(BOARD_LEFT, BOARD_TOP),
            )

        controls = [
            "LEFT / RIGHT",
            "Move",
            "UP",
            "Rotate",
            "DOWN",
            "Fall faster",
            "SPACE",
            "Drop",
        ]
        for index, text in enumerate(controls):
            screen.blit(
                small_font.render(text, True, TEXT_COLOR),
                (panel_x, 355 + index * 23),
            )

        if self.game_over:
            overlay = pygame.Surface((BOARD_WIDTH, BOARD_HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 175))
            screen.blit(overlay, (BOARD_LEFT, BOARD_TOP))
            message = font.render("GAME OVER", True, (255, 255, 255))
            hint = small_font.render("Press ENTER to restart", True, TEXT_COLOR)
            screen.blit(
                message,
                message.get_rect(
                    center=(BOARD_LEFT + BOARD_WIDTH // 2, BOARD_TOP + BOARD_HEIGHT // 2 - 15)
                ),
            )
            screen.blit(
                hint,
                hint.get_rect(
                    center=(BOARD_LEFT + BOARD_WIDTH // 2, BOARD_TOP + BOARD_HEIGHT // 2 + 20)
                ),
            )


def draw_block(surface, grid_x, grid_y, color, highlight, origin=(BOARD_LEFT, BOARD_TOP)):
    x = origin[0] + grid_x * CELL
    y = origin[1] + grid_y * CELL
    pygame.draw.rect(
        surface,
        color,
        (x + 1, y + 1, CELL - 2, CELL - 2),
        border_radius=3,
    )
    pygame.draw.rect(
        surface,
        highlight,
        (x + 3, y + 3, CELL - 10, CELL - 10),
        border_radius=2,
    )
    pygame.draw.rect(
        surface,
        (20, 20, 30),
        (x + 1, y + 1, CELL - 2, CELL - 2),
        width=1,
        border_radius=3,
    )


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Tetris")
    clock = pygame.time.Clock()
    font = pygame.font.Font(None, 30)
    small_font = pygame.font.Font(None, 20)
    game = Tetris()
    running = True

    while running:
        elapsed = clock.tick(60) / 1000.0
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if game.game_over:
                    if event.key == pygame.K_RETURN:
                        game = Tetris()
                elif event.key == pygame.K_LEFT:
                    game.move(-1, 0)
                elif event.key == pygame.K_RIGHT:
                    game.move(1, 0)
                elif event.key == pygame.K_UP:
                    game.rotate()
                elif event.key == pygame.K_DOWN:
                    game.step_down()
                elif event.key == pygame.K_SPACE:
                    game.hard_drop()

        keys = pygame.key.get_pressed()
        game.update(elapsed, keys[pygame.K_DOWN])
        game.draw(screen, font, small_font)
        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()
