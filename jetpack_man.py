import pygame
import random
import sys

pygame.init()

# === CONSTANTS ===
WIDTH, HEIGHT = 480, 640
FPS = 60
GRAVITY = 0.45
JUMP_FORCE = -8.5
PIPE_SPEED = 3.5
PIPE_GAP = 160
PIPE_INTERVAL = 1600  # ms

# === PIXEL ART COLORS ===
BLACK       = (0, 0, 0)
WHITE       = (255, 255, 255)
SKY_TOP     = (30, 20, 60)
SKY_MID     = (60, 30, 90)
SKY_BOT     = (120, 60, 80)
STAR_COL    = (255, 240, 180)
GROUND_TOP  = (80, 200, 80)
GROUND_BOT  = (60, 140, 60)
DIRT_COL    = (140, 100, 60)
PIPE_LIGHT  = (80, 200, 80)
PIPE_DARK   = (40, 140, 40)
PIPE_SHINE  = (160, 255, 160)
PIPE_SHADOW = (20, 80, 20)
PIPE_CAP_L  = (100, 220, 100)
PIPE_CAP_D  = (30, 110, 30)
SKIN        = (255, 200, 140)
HAIR        = (80, 50, 20)
SUIT_MAIN   = (40, 80, 180)
SUIT_DARK   = (20, 50, 130)
SUIT_LIGHT  = (80, 130, 220)
BOOT_COL    = (60, 40, 20)
BOOT_SOLE   = (30, 20, 10)
JETPACK_MAIN= (160, 160, 170)
JETPACK_DARK= (80, 80, 90)
JETPACK_PIPE= (200, 180, 60)
FLAME_1     = (255, 80, 0)
FLAME_2     = (255, 200, 0)
FLAME_3     = (255, 255, 180)
GOGGLE_FRAME= (80, 60, 20)
GOGGLE_LENS = (100, 200, 255)
GOGGLE_SHIN = (200, 240, 255)
VISOR_COL   = (60, 180, 255)
BUTTON_COL  = (220, 80, 80)
SCARF_COL   = (220, 60, 60)
UI_BG       = (20, 15, 40, 180)
UI_BORDER   = (180, 140, 255)
SCORE_COL   = (255, 240, 100)
TEXT_COL    = (220, 200, 255)
COIN_COL    = (255, 220, 0)

PIXEL = 3  # pixel art scale

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Jetpack Man")
clock = pygame.time.Clock()

# === FONTS (pixel style via scaling) ===
font_big   = pygame.font.SysFont("Courier", 48, bold=True)
font_med   = pygame.font.SysFont("Courier", 28, bold=True)
font_small = pygame.font.SysFont("Courier", 18, bold=True)

# === STARS (random, fixed) ===
STARS = [(random.randint(0, WIDTH), random.randint(0, HEIGHT - 120), random.choice([1, 2])) for _ in range(60)]

# === PIXEL DRAWING HELPERS ===
def px(surface, color, x, y, w=1, h=1):
    pygame.draw.rect(surface, color, (x * PIXEL, y * PIXEL, w * PIXEL, h * PIXEL))

def draw_gradient_rect(surface, color_top, color_bot, x, y, w, h):
    for i in range(h):
        t = i / max(h - 1, 1)
        r = int(color_top[0] + (color_bot[0] - color_top[0]) * t)
        g = int(color_top[1] + (color_bot[1] - color_top[1]) * t)
        b = int(color_top[2] + (color_bot[2] - color_top[2]) * t)
        pygame.draw.rect(surface, (r, g, b), (x, y + i, w, 1))

# === BACKGROUND ===
def draw_background():
    draw_gradient_rect(screen, SKY_TOP, SKY_BOT, 0, 0, WIDTH, HEIGHT - 60)
    # Stars
    for sx, sy, sr in STARS:
        pygame.draw.rect(screen, STAR_COL, (sx, sy, sr, sr))

def draw_ground(offset):
    ground_y = HEIGHT - 60
    # Ground strip
    draw_gradient_rect(screen, GROUND_TOP, GROUND_BOT, 0, ground_y, WIDTH, 20)
    # Dirt
    pygame.draw.rect(screen, DIRT_COL, (0, ground_y + 20, WIDTH, 40))
    # Ground highlight line
    pygame.draw.rect(screen, PIPE_SHINE, (0, ground_y, WIDTH, 2))
    # Scrolling dirt texture
    for i in range(-1, WIDTH // 20 + 2):
        bx = (i * 20 - int(offset) % 20)
        pygame.draw.rect(screen, (100, 70, 40), (bx, ground_y + 22, 8, 4))
        pygame.draw.rect(screen, (100, 70, 40), (bx + 12, ground_y + 32, 6, 4))

# === PIPES ===
def draw_pipe(x, top_h, bot_y):
    pw = 52  # pipe width in real px
    cap_h = 14
    cap_extra = 6

    # --- Top pipe ---
    # Body
    pygame.draw.rect(screen, PIPE_DARK, (x, 0, pw, top_h))
    # Left shine
    pygame.draw.rect(screen, PIPE_SHINE, (x + 2, 0, 5, top_h))
    # Right shadow
    pygame.draw.rect(screen, PIPE_SHADOW, (x + pw - 5, 0, 5, top_h))
    # Cap
    cap_x = x - cap_extra
    cap_w = pw + cap_extra * 2
    pygame.draw.rect(screen, PIPE_DARK, (cap_x, top_h - cap_h, cap_w, cap_h))
    pygame.draw.rect(screen, PIPE_SHINE, (cap_x + 2, top_h - cap_h + 2, 6, cap_h - 4))
    pygame.draw.rect(screen, PIPE_SHADOW, (cap_x + cap_w - 6, top_h - cap_h, 6, cap_h))
    pygame.draw.rect(screen, PIPE_CAP_L, (cap_x, top_h - cap_h, cap_w, 3))

    # --- Bottom pipe ---
    bot_h = HEIGHT - 60 - bot_y
    pygame.draw.rect(screen, PIPE_DARK, (x, bot_y, pw, bot_h))
    pygame.draw.rect(screen, PIPE_SHINE, (x + 2, bot_y, 5, bot_h))
    pygame.draw.rect(screen, PIPE_SHADOW, (x + pw - 5, bot_y, 5, bot_h))
    # Cap
    pygame.draw.rect(screen, PIPE_DARK, (cap_x, bot_y, cap_w, cap_h))
    pygame.draw.rect(screen, PIPE_SHINE, (cap_x + 2, bot_y + 2, 6, cap_h - 4))
    pygame.draw.rect(screen, PIPE_SHADOW, (cap_x + cap_w - 6, bot_y, 6, cap_h))
    pygame.draw.rect(screen, PIPE_CAP_L, (cap_x, bot_y + cap_h - 3, cap_w, 3))

# === PLAYER (pixel art person with jetpack) ===
def draw_player(px_x, py, vel, frame):
    # Pixel coordinates (each cell = PIXEL px)
    # Draw on a surface then blit
    surf = pygame.Surface((60, 60), pygame.SRCALPHA)

    def p(color, gx, gy, gw=1, gh=1):
        pygame.draw.rect(surf, color, (gx * 3, gy * 3, gw * 3, gh * 3))

    # Tilt based on velocity
    tilt = max(-4, min(4, int(vel * 0.4)))

    # === JETPACK (behind person) ===
    # Main body
    p(JETPACK_DARK, 2, 5, 3, 8)
    p(JETPACK_MAIN, 3, 5, 2, 8)
    # Nozzles
    p(JETPACK_PIPE, 2, 10, 1, 3)
    p(JETPACK_PIPE, 4, 10, 1, 3)
    # Straps
    p(BOOT_COL, 5, 6, 1, 6)

    # === FLAMES ===
    f = frame % 4
    flame_y = 13
    # Left nozzle flame
    if f < 2:
        p(FLAME_1, 2, flame_y, 1, 3)
        p(FLAME_2, 2, flame_y + 1, 1, 2)
        p(FLAME_3, 2, flame_y + 2, 1, 1)
    else:
        p(FLAME_1, 2, flame_y, 1, 2)
        p(FLAME_2, 2, flame_y + 1, 1, 1)
    # Right nozzle flame
    if f < 2:
        p(FLAME_1, 4, flame_y, 1, 4)
        p(FLAME_2, 4, flame_y + 1, 1, 3)
        p(FLAME_3, 4, flame_y + 2, 1, 2)
    else:
        p(FLAME_1, 4, flame_y, 1, 3)
        p(FLAME_2, 4, flame_y + 1, 1, 2)

    # === BODY (suit) ===
    p(SUIT_DARK, 5, 8, 5, 7)
    p(SUIT_MAIN, 6, 8, 4, 7)
    p(SUIT_LIGHT, 6, 8, 1, 5)
    # Belt
    p(GOGGLE_FRAME, 6, 12, 4, 1)
    p(BUTTON_COL, 8, 12, 1, 1)

    # === LEGS ===
    p(SUIT_DARK, 6, 15, 2, 3)
    p(SUIT_DARK, 8, 15, 2, 3)
    p(SUIT_MAIN, 6, 15, 1, 3)
    p(SUIT_MAIN, 8, 15, 1, 3)
    # Boots
    p(BOOT_COL, 5, 17, 3, 2)
    p(BOOT_COL, 8, 17, 3, 2)
    p(BOOT_SOLE, 5, 18, 3, 1)
    p(BOOT_SOLE, 8, 18, 3, 1)

    # === ARM (raised slightly) ===
    arm_y = 9 if f < 2 else 10
    p(SUIT_DARK, 10, arm_y, 2, 4)
    p(SUIT_MAIN, 10, arm_y, 1, 4)
    # Glove
    p(GOGGLE_FRAME, 10, arm_y + 3, 2, 1)

    # === HEAD ===
    p(SKIN, 6, 3, 4, 5)
    # Hair
    p(HAIR, 6, 2, 4, 2)
    p(HAIR, 6, 3, 1, 1)
    # Ear
    p(SKIN, 6, 5, 1, 2)
    p(SKIN, 9, 5, 1, 2)
    # Goggles frame
    p(GOGGLE_FRAME, 6, 4, 4, 2)
    # Goggle lenses
    p(GOGGLE_LENS, 7, 4, 1, 2)
    p(GOGGLE_LENS, 8, 5, 1, 1)
    p(GOGGLE_LENS, 9, 4, 1, 1)
    # Shine on goggles
    p(GOGGLE_SHIN, 7, 4, 1, 1)
    p(GOGGLE_SHIN, 9, 4, 1, 1)
    # Mouth
    p(HAIR, 7, 7, 2, 1)
    # Scarf
    p(SCARF_COL, 6, 8, 4, 1)

    # Rotate slightly based on tilt
    angle = -tilt * 5
    rotated = pygame.transform.rotate(surf, angle)
    rx = rotated.get_width()
    ry = rotated.get_height()
    screen.blit(rotated, (px_x - rx // 2, int(py) - ry // 2))

# === PARTICLES ===
class Particle:
    def __init__(self, x, y):
        self.x = x + random.randint(-5, 5)
        self.y = y + random.randint(20, 35)
        self.vx = random.uniform(-1.5, 1.5)
        self.vy = random.uniform(2, 5)
        self.life = random.randint(15, 30)
        self.max_life = self.life
        self.color = random.choice([FLAME_1, FLAME_2, FLAME_3])
        self.size = random.randint(2, 5)

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.life -= 1

    def draw(self):
        alpha = int(255 * self.life / self.max_life)
        s = pygame.Surface((self.size, self.size), pygame.SRCALPHA)
        s.fill((*self.color, alpha))
        screen.blit(s, (int(self.x), int(self.y)))

# === UI DRAWING ===
def draw_pixel_text(text, font, color, cx, y, shadow=True):
    if shadow:
        shadow_surf = font.render(text, True, (0, 0, 0))
        sr = shadow_surf.get_rect(centerx=cx, top=y + 2)
        screen.blit(shadow_surf, sr)
    surf = font.render(text, True, color)
    r = surf.get_rect(centerx=cx, top=y)
    screen.blit(surf, r)

def draw_score_box(score, best):
    box_w, box_h = 200, 70
    bx = WIDTH // 2 - box_w // 2
    by = 16
    # Semi-transparent bg
    box = pygame.Surface((box_w, box_h), pygame.SRCALPHA)
    box.fill((20, 10, 40, 160))
    pygame.draw.rect(box, UI_BORDER, (0, 0, box_w, box_h), 2)
    screen.blit(box, (bx, by))
    draw_pixel_text(f"{score:04d}", font_big, SCORE_COL, WIDTH // 2, by + 4)
    draw_pixel_text(f"BEST {best:04d}", font_small, TEXT_COL, WIDTH // 2, by + 46)

def draw_panel(text_lines, y_start):
    panel_w = 340
    line_h = 34
    panel_h = len(text_lines) * line_h + 24
    bx = WIDTH // 2 - panel_w // 2
    panel = pygame.Surface((panel_w, panel_h), pygame.SRCALPHA)
    panel.fill((20, 10, 40, 210))
    pygame.draw.rect(panel, UI_BORDER, (0, 0, panel_w, panel_h), 3)
    screen.blit(panel, (bx, y_start))
    for i, (txt, col, fnt) in enumerate(text_lines):
        draw_pixel_text(txt, fnt, col, WIDTH // 2, y_start + 12 + i * line_h)

# === COIN ===
class Coin:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.radius = 10
        self.collected = False
        self.frame = 0

    def update(self, speed):
        self.x -= speed
        self.frame += 1

    def draw(self):
        if self.collected:
            return
        # Animated spinning effect
        f = self.frame % 20
        w = abs(10 - f) + 2
        pygame.draw.ellipse(screen, COIN_COL, (int(self.x) - w, int(self.y) - 10, w * 2, 20))
        pygame.draw.ellipse(screen, WHITE, (int(self.x) - max(1, w - 3), int(self.y) - 7, max(2, (w - 3) * 2), 14))

    def get_rect(self):
        return pygame.Rect(self.x - 10, self.y - 10, 20, 20)

# === GAME STATE ===
class Game:
    def __init__(self):
        self.reset()
        self.best = 0
        self.state = "menu"  # menu, playing, dead

    def reset(self):
        self.player_x = 100
        self.player_y = HEIGHT // 2
        self.vel = 0
        self.pipes = []
        self.coins = []
        self.particles = []
        self.score = 0
        self.frame = 0
        self.ground_offset = 0
        self.last_pipe_time = pygame.time.get_ticks() + 800
        self.alive = True

    def spawn_pipe(self):
        min_top = 80
        max_top = HEIGHT - 60 - PIPE_GAP - 80
        top_h = random.randint(min_top, max_top)
        bot_y = top_h + PIPE_GAP
        x = WIDTH + 10
        self.pipes.append({"x": x, "top": top_h, "bot": bot_y, "scored": False})
        # Coin in center of gap
        coin_y = top_h + PIPE_GAP // 2
        self.coins.append(Coin(x + 26, coin_y))

    def get_player_rect(self):
        return pygame.Rect(self.player_x - 18, self.player_y - 20, 36, 40)

    def check_collisions(self):
        pr = self.get_player_rect()
        pw = 52
        cap_extra = 6
        for pipe in self.pipes:
            px_pipe = pipe["x"]
            # Top pipe collision
            if pr.colliderect(pygame.Rect(px_pipe - cap_extra, 0, pw + cap_extra * 2, pipe["top"])):
                return True
            # Bottom pipe collision
            if pr.colliderect(pygame.Rect(px_pipe - cap_extra, pipe["bot"], pw + cap_extra * 2, HEIGHT)):
                return True
        # Ground/ceiling
        if self.player_y > HEIGHT - 80 or self.player_y < 20:
            return True
        return False

    def update(self):
        if self.state != "playing":
            return

        self.frame += 1
        self.vel += GRAVITY
        self.vel = min(self.vel, 12)
        self.player_y += self.vel
        self.ground_offset += PIPE_SPEED

        # Spawn pipes
        now = pygame.time.get_ticks()
        if now - self.last_pipe_time > PIPE_INTERVAL:
            self.spawn_pipe()
            self.last_pipe_time = now

        # Update pipes
        for pipe in self.pipes:
            pipe["x"] -= PIPE_SPEED
            if not pipe["scored"] and pipe["x"] + 52 < self.player_x:
                pipe["scored"] = True
                self.score += 1

        self.pipes = [p for p in self.pipes if p["x"] > -100]

        # Update coins
        pr = self.get_player_rect()
        for coin in self.coins:
            coin.update(PIPE_SPEED)
            if not coin.collected and pr.colliderect(coin.get_rect()):
                coin.collected = True
                self.score += 1
        self.coins = [c for c in self.coins if c.x > -30]

        # Particles
        if self.frame % 2 == 0:
            self.particles.append(Particle(self.player_x - 20, self.player_y))
        for p in self.particles:
            p.update()
        self.particles = [p for p in self.particles if p.life > 0]

        # Collision
        if self.check_collisions():
            self.alive = False
            self.state = "dead"
            if self.score > self.best:
                self.best = self.score

    def handle_jump(self):
        if self.state == "playing":
            self.vel = JUMP_FORCE
        elif self.state == "menu":
            self.state = "playing"
            self.reset()
        elif self.state == "dead":
            self.state = "playing"
            self.reset()

    def draw(self):
        # BG
        draw_background()
        draw_ground(self.ground_offset)

        # Particles
        for p in self.particles:
            p.draw()

        # Pipes
        for pipe in self.pipes:
            draw_pipe(int(pipe["x"]), pipe["top"], pipe["bot"])

        # Coins
        for coin in self.coins:
            coin.draw()

        # Player
        draw_player(self.player_x, self.player_y, self.vel, self.frame)

        # UI
        if self.state == "playing":
            draw_score_box(self.score, self.best)

        elif self.state == "menu":
            draw_score_box(0, self.best)
            draw_panel([
                ("JETPACK MAN", SCORE_COL, font_big),
                ("PRESS SPACE or TAP", TEXT_COL, font_small),
                ("to start flying!", TEXT_COL, font_small),
            ], HEIGHT // 2 - 70)

        elif self.state == "dead":
            draw_score_box(self.score, self.best)
            lines = [
                ("GAME OVER", (255, 80, 80), font_big),
                (f"SCORE  {self.score}", SCORE_COL, font_med),
            ]
            if self.score == self.best and self.score > 0:
                lines.append(("NEW BEST!", (100, 255, 180), font_med))
            lines.append(("SPACE / TAP to retry", TEXT_COL, font_small))
            draw_panel(lines, HEIGHT // 2 - 80)

        pygame.display.flip()

# === MAIN LOOP ===
def main():
    game = Game()

    while True:
        clock.tick(FPS)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_SPACE, pygame.K_UP, pygame.K_w):
                    game.handle_jump()
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                game.handle_jump()

        game.update()
        game.draw()

if __name__ == "__main__":
    main()
