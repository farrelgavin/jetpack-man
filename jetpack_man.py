import pygame
import random
import sys
import math

pygame.init()

# === CONSTANTS ===
WIDTH, HEIGHT = 480, 640
FPS = 60
GRAVITY = 0.45
JUMP_FORCE = -8.5
PIPE_SPEED = 3.5
PIPE_GAP = 160
PIPE_INTERVAL = 1600  # ms
COIN_SPAWN_CHANCE = 0.6  # 60% chance a coin appears per pipe

# === PIXEL ART COLORS ===
BLACK        = (0, 0, 0)
WHITE        = (255, 255, 255)
SKY_TOP      = (30, 20, 60)
SKY_BOT      = (120, 60, 80)
STAR_COL     = (255, 240, 180)
GROUND_TOP   = (80, 200, 80)
GROUND_BOT   = (60, 140, 60)
DIRT_COL     = (140, 100, 60)
PIPE_DARK    = (40, 140, 40)
PIPE_SHINE   = (160, 255, 160)
PIPE_SHADOW  = (20, 80, 20)
PIPE_CAP_L   = (100, 220, 100)
SKIN         = (255, 200, 140)
SKIN_DARK    = (220, 160, 100)
HAIR         = (80, 50, 20)
SUIT_MAIN    = (40, 80, 180)
SUIT_DARK    = (20, 50, 130)
SUIT_LIGHT   = (80, 130, 220)
SUIT_STRIPE  = (200, 220, 255)
BOOT_COL     = (60, 40, 20)
BOOT_SOLE    = (30, 20, 10)
BOOT_SHINE   = (100, 70, 40)
JETPACK_MAIN = (150, 155, 165)
JETPACK_DARK = (70, 75, 85)
JETPACK_LITE = (190, 195, 205)
JETPACK_PIPE = (200, 180, 60)
JETPACK_PIPE2= (240, 210, 80)
RIVET_COL    = (220, 220, 100)
FLAME_1      = (255, 60,  0)
FLAME_2      = (255, 160, 0)
FLAME_3      = (255, 230, 60)
FLAME_4      = (255, 255, 200)
GOGGLE_FRAME = (70, 50, 15)
GOGGLE_LENS  = (80, 190, 255)
GOGGLE_LENS2 = (40, 130, 220)
GOGGLE_SHIN  = (200, 240, 255)
BUTTON_COL   = (220, 80, 80)
BUTTON_COL2  = (80, 220, 120)
SCARF_COL    = (210, 50, 50)
SCARF_DARK   = (150, 30, 30)
GLOVE_COL    = (50, 35, 15)
BELT_COL     = (60, 45, 20)
BELT_BUCKLE  = (220, 200, 60)
UI_BORDER    = (180, 140, 255)
SCORE_COL    = (255, 240, 100)
COIN_HUD_COL = (255, 210, 50)
TEXT_COL     = (220, 200, 255)
COIN_COL     = (255, 220, 0)
HUD_BG       = (10, 5, 30, 185)

PIXEL = 3

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Jetpack Man")
clock = pygame.time.Clock()

font_big   = pygame.font.SysFont("Courier", 48, bold=True)
font_med   = pygame.font.SysFont("Courier", 28, bold=True)
font_small = pygame.font.SysFont("Courier", 18, bold=True)
font_hud   = pygame.font.SysFont("Courier", 20, bold=True)

STARS = [(random.randint(0, WIDTH), random.randint(0, HEIGHT - 120),
          random.choice([1, 2]), random.randint(0, 60)) for _ in range(70)]

# === HELPERS ===
def draw_gradient_rect(surface, color_top, color_bot, x, y, w, h):
    for i in range(h):
        t = i / max(h - 1, 1)
        r = int(color_top[0] + (color_bot[0] - color_top[0]) * t)
        g = int(color_top[1] + (color_bot[1] - color_top[1]) * t)
        b = int(color_top[2] + (color_bot[2] - color_top[2]) * t)
        pygame.draw.rect(surface, (r, g, b), (x, y + i, w, 1))

# === BACKGROUND ===
def draw_background(frame):
    draw_gradient_rect(screen, SKY_TOP, SKY_BOT, 0, 0, WIDTH, HEIGHT - 60)
    for sx, sy, sr, offset in STARS:
        flicker = int(200 + 55 * math.sin((frame + offset) * 0.08))
        col = (min(255, flicker), min(240, flicker - 10), min(180, flicker - 60))
        pygame.draw.rect(screen, col, (sx, sy, sr, sr))

def draw_ground(offset):
    ground_y = HEIGHT - 60
    draw_gradient_rect(screen, GROUND_TOP, GROUND_BOT, 0, ground_y, WIDTH, 20)
    pygame.draw.rect(screen, DIRT_COL, (0, ground_y + 20, WIDTH, 40))
    pygame.draw.rect(screen, PIPE_SHINE, (0, ground_y, WIDTH, 2))
    for i in range(-1, WIDTH // 20 + 2):
        bx = (i * 20 - int(offset) % 20)
        pygame.draw.rect(screen, (100, 70, 40), (bx, ground_y + 22, 8, 4))
        pygame.draw.rect(screen, (100, 70, 40), (bx + 12, ground_y + 32, 6, 4))

# === PIPES ===
def draw_pipe(x, top_h, bot_y):
    pw = 52
    cap_h = 14
    cap_extra = 6
    cap_x = x - cap_extra
    cap_w = pw + cap_extra * 2

    pygame.draw.rect(screen, PIPE_DARK, (x, 0, pw, top_h))
    pygame.draw.rect(screen, PIPE_SHINE, (x + 2, 0, 5, top_h))
    pygame.draw.rect(screen, PIPE_SHADOW, (x + pw - 5, 0, 5, top_h))
    pygame.draw.rect(screen, PIPE_DARK, (cap_x, top_h - cap_h, cap_w, cap_h))
    pygame.draw.rect(screen, PIPE_SHINE, (cap_x + 2, top_h - cap_h + 2, 6, cap_h - 4))
    pygame.draw.rect(screen, PIPE_SHADOW, (cap_x + cap_w - 6, top_h - cap_h, 6, cap_h))
    pygame.draw.rect(screen, PIPE_CAP_L, (cap_x, top_h - cap_h, cap_w, 3))

    bot_h = HEIGHT - 60 - bot_y
    pygame.draw.rect(screen, PIPE_DARK, (x, bot_y, pw, bot_h))
    pygame.draw.rect(screen, PIPE_SHINE, (x + 2, bot_y, 5, bot_h))
    pygame.draw.rect(screen, PIPE_SHADOW, (x + pw - 5, bot_y, 5, bot_h))
    pygame.draw.rect(screen, PIPE_DARK, (cap_x, bot_y, cap_w, cap_h))
    pygame.draw.rect(screen, PIPE_SHINE, (cap_x + 2, bot_y + 2, 6, cap_h - 4))
    pygame.draw.rect(screen, PIPE_SHADOW, (cap_x + cap_w - 6, bot_y, 6, cap_h))
    pygame.draw.rect(screen, PIPE_CAP_L, (cap_x, bot_y + cap_h - 3, cap_w, 3))

# ===================================================================
# === PLAYER — pixel art person with jetpack
# ===================================================================
def draw_player(px_x, py, vel, frame, thrusting):
    surf = pygame.Surface((72, 72), pygame.SRCALPHA)

    def p(color, gx, gy, gw=1, gh=1):
        pygame.draw.rect(surf, color, (gx * 3, gy * 3, gw * 3, gh * 3))

    f = frame % 6

    thrust_power = max(0.0, min(1.0, (-vel + 2) / 10.0))
    if thrusting:
        thrust_power = min(1.0, thrust_power + 0.5)

    flame_base_y = 16

    # Left nozzle flame
    fl_left = int(thrust_power * 6) + (1 if f % 2 == 0 else 0)
    for fi in range(fl_left):
        t = fi / max(fl_left - 1, 1)
        fc = FLAME_4 if t < 0.3 else FLAME_3 if t < 0.6 else FLAME_2 if t < 0.8 else FLAME_1
        p(fc, 3, flame_base_y + fi, 1, 1)

    # Right nozzle flame (bigger)
    fl_right = int(thrust_power * 8) + (1 if f % 2 == 0 else 0)
    for fi in range(fl_right):
        t = fi / max(fl_right - 1, 1)
        fc = FLAME_4 if t < 0.25 else FLAME_3 if t < 0.55 else FLAME_2 if t < 0.75 else FLAME_1
        w_f = 2 if fi < fl_right // 2 else 1
        p(fc, 5, flame_base_y + fi, w_f, 1)

    # JETPACK body
    p(JETPACK_DARK, 1, 5, 4, 11)
    p(JETPACK_MAIN, 2, 5, 3, 11)
    p(JETPACK_LITE, 2, 5, 1, 9)
    p(JETPACK_DARK, 2, 7, 2, 2)
    p(JETPACK_DARK, 2, 11, 2, 2)
    p(RIVET_COL, 2, 6, 1, 1);  p(RIVET_COL, 3, 6, 1, 1)
    p(RIVET_COL, 2, 14, 1, 1); p(RIVET_COL, 3, 14, 1, 1)
    p(BUTTON_COL,  2, 9, 1, 1)
    p(BUTTON_COL2, 3, 9, 1, 1)
    p(JETPACK_PIPE,  3, 14, 1, 2)
    p(JETPACK_PIPE2, 5, 14, 2, 2)
    p(BELT_COL, 5, 7, 1, 7)

    # BODY (suit)
    p(SUIT_DARK,   6, 8, 5, 8)
    p(SUIT_MAIN,   7, 8, 4, 8)
    p(SUIT_LIGHT,  7, 8, 1, 6)
    p(SUIT_STRIPE, 7, 9,  3, 1)
    p(SUIT_STRIPE, 7, 11, 3, 1)
    p(BELT_COL,    7, 14, 4, 1)
    p(BELT_BUCKLE, 9, 14, 1, 1)

    # LEGS
    p(SUIT_DARK,  7, 16, 2, 3); p(SUIT_MAIN,  7, 16, 1, 3)
    p(SUIT_DARK,  9, 16, 2, 3); p(SUIT_MAIN,  9, 16, 1, 3)
    p(SUIT_LIGHT, 7, 17, 1, 1); p(SUIT_LIGHT, 9, 17, 1, 1)
    p(BOOT_COL,   6, 19, 3, 2); p(BOOT_SHINE, 6, 19, 1, 1); p(BOOT_SOLE, 6, 20, 3, 1)
    p(BOOT_COL,   9, 19, 3, 2); p(BOOT_SHINE, 9, 19, 1, 1); p(BOOT_SOLE, 9, 20, 3, 1)

    # ARM
    arm_off = 1 if f < 3 else 0
    p(SUIT_DARK,   11, 9 + arm_off,  2, 4)
    p(SUIT_MAIN,   11, 9 + arm_off,  1, 4)
    p(SUIT_LIGHT,  11, 9 + arm_off,  1, 1)
    p(SUIT_STRIPE, 11, 11 + arm_off, 2, 1)
    p(GLOVE_COL,   11, 12 + arm_off, 2, 2)
    p(SKIN_DARK,   11, 13 + arm_off, 1, 1)

    # HEAD
    p(HAIR, 7, 2, 5, 3); p(HAIR, 6, 3, 1, 2)
    p(SKIN,      7, 3, 4, 5)
    p(SKIN,      6, 4, 1, 3); p(SKIN,      11, 4, 1, 3)
    p(SKIN,      6, 5, 1, 2); p(SKIN_DARK, 6,  6, 1, 1)
    p(SKIN,      11, 5, 1, 2); p(SKIN_DARK, 11, 6, 1, 1)

    # GOGGLES
    p(GOGGLE_FRAME, 7, 4, 4, 3)
    p(GOGGLE_LENS,  7, 4, 2, 3); p(GOGGLE_LENS2, 8, 5, 1, 1); p(GOGGLE_SHIN, 7, 4, 1, 1)
    p(GOGGLE_LENS,  9, 4, 2, 3); p(GOGGLE_LENS2, 10, 5, 1, 1); p(GOGGLE_SHIN, 9, 4, 1, 1)
    p(GOGGLE_FRAME, 9, 5, 1, 1)

    # NOSE + MOUTH
    p(SKIN_DARK, 9, 6, 1, 1)
    p(HAIR, 8, 7, 2, 1); p(SKIN_DARK, 7, 7, 1, 1); p(SKIN_DARK, 10, 7, 1, 1)

    # SCARF
    p(SCARF_COL,  7, 8, 4, 1)
    p(SCARF_DARK, 7, 8, 1, 1); p(SCARF_DARK, 10, 8, 1, 1)
    syal_off = 1 if f > 2 else 0
    p(SCARF_COL, 11, 8 + syal_off, 1, 2)

    tilt = max(-4, min(4, int(vel * 0.4)))
    rotated = pygame.transform.rotate(surf, -tilt * 5)
    rx, ry = rotated.get_width(), rotated.get_height()
    screen.blit(rotated, (px_x - rx // 2, int(py) - ry // 2))


# === PARTICLES ===
class Particle:
    def __init__(self, x, y, thrust_power):
        self.x = x + random.randint(-4, 4)
        self.y = y + random.randint(22, 38)
        self.vx = random.uniform(-1.2, 1.2)
        spd = 2.5 + thrust_power * 3.5
        self.vy = random.uniform(spd * 0.6, spd)
        base_life = 12 + int(thrust_power * 20)
        self.life = random.randint(base_life, base_life + 12)
        self.max_life = self.life
        colors = [FLAME_1, FLAME_2, FLAME_3, FLAME_4]
        weights = [1 - thrust_power, 0.5, thrust_power * 0.8, thrust_power * 0.6]
        self.color = random.choices(colors, weights=[max(0.05, w) for w in weights])[0]
        self.size = random.randint(2, 3 + int(thrust_power * 3))

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.vx *= 0.95
        self.life -= 1

    def draw(self):
        alpha = int(255 * self.life / self.max_life)
        s = pygame.Surface((self.size, self.size), pygame.SRCALPHA)
        s.fill((*self.color, alpha))
        screen.blit(s, (int(self.x), int(self.y)))


# === HUD ===
def draw_pixel_text(text, font, color, cx, y, shadow=True):
    if shadow:
        sh = font.render(text, True, BLACK)
        screen.blit(sh, sh.get_rect(centerx=cx, top=y + 2))
    sf = font.render(text, True, color)
    screen.blit(sf, sf.get_rect(centerx=cx, top=y))


def draw_hud_topleft(score, coin_score, best):
    box_w, box_h = 170, 62
    bx, by = 10, 10

    box = pygame.Surface((box_w, box_h), pygame.SRCALPHA)
    box.fill(HUD_BG)
    pygame.draw.rect(box, UI_BORDER, (0, 0, box_w, box_h), 2)
    pygame.draw.rect(box, COIN_HUD_COL, (0, 0, 4, 4))
    pygame.draw.rect(box, COIN_HUD_COL, (box_w - 4, 0, 4, 4))
    screen.blit(box, (bx, by))

    # Row 1 — Coins
    ci_sh = font_hud.render("", True, BLACK)
    cl_sh = font_hud.render(f"COINS {coin_score:02d}", True, BLACK)
    screen.blit(ci_sh, (bx + 9,  by + 9))
    screen.blit(cl_sh, (bx + 26, by + 9))
    screen.blit(font_hud.render("", True, COIN_HUD_COL),          (bx + 8,  by + 8))
    screen.blit(font_hud.render(f"COINS {coin_score:02d}", True, COIN_HUD_COL), (bx + 25, by + 8))

    # Row 2 — Score (pipes only)
    si_sh = font_hud.render("", True, BLACK)
    sl_sh = font_hud.render(f"SCORE {score:02d}", True, BLACK)
    screen.blit(si_sh, (bx + 9,  by + 33))
    screen.blit(sl_sh, (bx + 26, by + 33))
    screen.blit(font_hud.render("", True, (180, 140, 255)),       (bx + 8,  by + 32))
    screen.blit(font_hud.render(f"SCORE {score:02d}", True, SCORE_COL), (bx + 25, by + 32))

    # Best — top right
    best_surf = font_small.render(f"BEST {best}", True, TEXT_COL)
    bs_sh     = font_small.render(f"BEST {best}", True, BLACK)
    bw = best_surf.get_width()
    screen.blit(bs_sh,   (WIDTH - bw - 10, 14))
    screen.blit(best_surf,(WIDTH - bw - 11, 13))


def draw_panel(text_lines, y_start):
    panel_w = 340
    line_h = 48
    panel_h = len(text_lines) * line_h + 28
    bx = WIDTH // 2 - panel_w // 2
    panel = pygame.Surface((panel_w, panel_h), pygame.SRCALPHA)
    panel.fill((20, 10, 40, 210))
    pygame.draw.rect(panel, UI_BORDER, (0, 0, panel_w, panel_h), 3)
    screen.blit(panel, (bx, y_start))
    for i, (txt, col, fnt) in enumerate(text_lines):
        draw_pixel_text(txt, fnt, col, WIDTH // 2, y_start + 14 + i * line_h)


# === COIN ===
class Coin:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.collected = False
        self.frame = 0

    def update(self, speed):
        self.x -= speed
        self.frame += 1

    def draw(self):
        if self.collected:
            return
        f = self.frame % 20
        w = abs(10 - f) + 2
        pygame.draw.ellipse(screen, COIN_COL, (int(self.x) - w, int(self.y) - 10, w * 2, 20))
        if w > 3:
            pygame.draw.ellipse(screen, WHITE,
                (int(self.x) - max(1, w - 3), int(self.y) - 7, max(2, (w - 3) * 2), 14))

    def get_rect(self):
        return pygame.Rect(self.x - 10, self.y - 10, 20, 20)


# === GAME ===
class Game:
    def __init__(self):
        self.best = 0
        self.state = "menu"
        self.reset()

    def reset(self):
        self.player_x = 100
        self.player_y = HEIGHT // 2
        self.vel = 0
        self.pipes = []
        self.coins = []
        self.particles = []
        self.score = 0       # +1 per pipe passed
        self.coin_score = 0  # +1 per coin collected
        self.frame = 0
        self.ground_offset = 0
        self.last_pipe_time = pygame.time.get_ticks() + 900
        self.thrusting = False
        self.alive = True

    @property
    def best_label(self):
        return self.best

    def spawn_pipe(self):
        min_top = 80
        max_top = HEIGHT - 60 - PIPE_GAP - 80
        top_h = random.randint(min_top, max_top)
        bot_y = top_h + PIPE_GAP
        x = WIDTH + 10
        self.pipes.append({"x": x, "top": top_h, "bot": bot_y, "scored": False})
        # Coin only spawns randomly (60% chance), at a random Y within the gap
        if random.random() < COIN_SPAWN_CHANCE:
            gap_margin = 20
            coin_y = random.randint(top_h + gap_margin, bot_y - gap_margin)
            self.coins.append(Coin(x + 26, coin_y))

    def get_player_rect(self):
        return pygame.Rect(self.player_x - 18, self.player_y - 20, 36, 40)

    def thrust_power(self):
        return max(0.0, min(1.0, (-self.vel + 2) / 10.0))

    def check_collisions(self):
        pr = self.get_player_rect()
        pw, cap_extra = 52, 6
        for pipe in self.pipes:
            px_p = pipe["x"]
            if pr.colliderect(pygame.Rect(px_p - cap_extra, 0, pw + cap_extra * 2, pipe["top"])):
                return True
            if pr.colliderect(pygame.Rect(px_p - cap_extra, pipe["bot"], pw + cap_extra * 2, HEIGHT)):
                return True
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

        now = pygame.time.get_ticks()
        if now - self.last_pipe_time > PIPE_INTERVAL:
            self.spawn_pipe()
            self.last_pipe_time = now

        for pipe in self.pipes:
            pipe["x"] -= PIPE_SPEED
            if not pipe["scored"] and pipe["x"] + 52 < self.player_x:
                pipe["scored"] = True
                self.score += 1   # +1 score per pipe
        self.pipes = [p for p in self.pipes if p["x"] > -100]

        pr = self.get_player_rect()
        for coin in self.coins:
            coin.update(PIPE_SPEED)
            if not coin.collected and pr.colliderect(coin.get_rect()):
                coin.collected = True
                self.coin_score += 1   # coins tracked separately
        self.coins = [c for c in self.coins if c.x > -30]

        tp = self.thrust_power()
        emit_rate = max(1, int(3 - tp * 2))
        if self.frame % emit_rate == 0:
            self.particles.append(Particle(self.player_x - 20, self.player_y, tp))
        for pt in self.particles:
            pt.update()
        self.particles = [pt for pt in self.particles if pt.life > 0]

        if self.check_collisions():
            self.alive = False
            self.state = "dead"
            if self.score > self.best:
                self.best = self.score

    def handle_jump(self):
        if self.state == "playing":
            self.vel = JUMP_FORCE
            self.thrusting = True
        elif self.state == "menu":
            self.state = "playing"
            self.reset()
        elif self.state == "dead":
            self.state = "playing"
            self.reset()

    def handle_jump_release(self):
        self.thrusting = False

    def draw(self):
        draw_background(self.frame)
        draw_ground(self.ground_offset)

        for pt in self.particles:
            pt.draw()
        for pipe in self.pipes:
            draw_pipe(int(pipe["x"]), pipe["top"], pipe["bot"])
        for coin in self.coins:
            coin.draw()

        keys = pygame.key.get_pressed()
        currently_thrusting = keys[pygame.K_SPACE] or keys[pygame.K_UP] or keys[pygame.K_w]
        draw_player(self.player_x, self.player_y, self.vel, self.frame,
                    currently_thrusting and self.state == "playing")

        if self.state == "playing":
            draw_hud_topleft(self.score, self.coin_score, self.best)

        elif self.state == "menu":
            draw_hud_topleft(0, 0, self.best)
            draw_panel([
                ("JETPACK MAN",            SCORE_COL,    font_big),
                ("CLICK to fly",   TEXT_COL,     font_small),
                ("Grab a fuckin coins!",          COIN_HUD_COL, font_small),
            ], HEIGHT // 2 -95)

        elif self.state == "dead":
            draw_hud_topleft(self.score, self.coin_score, self.best)
            lines = [
                ("GAME OVER",                         (255, 80, 80),   font_big),
                (f" COINS   {self.coin_score}",      COIN_HUD_COL,    font_med),
                (f" SCORE   {self.score}",           SCORE_COL,       font_med),
            ]
            if self.score == self.best and self.score > 0:
                lines.append(("NEW BEST!", (100, 255, 180), font_med))
            lines.append(("TAP to retry", TEXT_COL, font_small))
            draw_panel(lines, HEIGHT // 2 - 95)

        pygame.display.flip()


# === MAIN ===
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
            if event.type == pygame.KEYUP:
                if event.key in (pygame.K_SPACE, pygame.K_UP, pygame.K_w):
                    game.handle_jump_release()
            if event.type == pygame.MOUSEBUTTONDOWN:
                game.handle_jump()
            if event.type == pygame.MOUSEBUTTONUP:
                game.handle_jump_release()

        game.update()
        game.draw()

if __name__ == "__main__":
    main()