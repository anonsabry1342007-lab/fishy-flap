import math
import random
import sys

import pygame

W, H = 400, 640
FLOOR = H - 60
FISH_X = 110
GRAV, FLAP = 0.45, -7.6
PIPE_W = 64
SPACING = 230

pygame.init()
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("Fishy Flap")
clock = pygame.time.Clock()
font = pygame.font.SysFont(None, 34)
huge = pygame.font.SysFont(None, 96)
big = pygame.font.SysFont(None, 56)


def fish_sprite():
    s = pygame.Surface((48, 34), pygame.SRCALPHA)
    pygame.draw.polygon(s, (255, 140, 40), [(2, 17), (16, 6), (16, 28)])            # ديل
    pygame.draw.ellipse(s, (255, 170, 50), (10, 3, 36, 28))                         # جسم
    pygame.draw.ellipse(s, (255, 230, 150), (16, 17, 24, 11))                       # بطن
    pygame.draw.polygon(s, (240, 110, 30), [(22, 5), (32, 0), (34, 7)])             # زعنفة
    pygame.draw.circle(s, (255, 255, 255), (36, 12), 6)
    pygame.draw.circle(s, (20, 20, 40), (38, 12), 3)
    pygame.draw.arc(s, (150, 60, 20), (36, 16, 8, 8), 3.5, 5.5, 2)
    return s


FISH = fish_sprite()
BUBBLES = [[random.randint(0, W), random.randint(0, H), random.randint(2, 6), random.uniform(0.3, 1.2)]
           for _ in range(25)]


def gradient():
    for y in range(0, H, 4):
        k = y / H
        pygame.draw.rect(screen, (int(30 - 20 * k), int(150 - 90 * k), int(210 - 90 * k)), (0, y, W, 4))


class Game:
    def __init__(self, best=0):
        self.y, self.vy = H / 2.0, 0.0
        self.pipes = []
        self.score = 0
        self.best = best
        self.state = "ready"
        self.dist = 0.0
        self.t = 0
        self.pipes.append(self.new_pipe(W + 100))

    def new_pipe(self, x):
        gap = max(125, 165 - self.score * 2)
        return {"x": x, "gap": gap, "cy": random.randint(int(gap / 2) + 70, int(FLOOR - gap / 2 - 50)),
                "passed": False, "pearl": random.random() < 0.4}

    def flap(self):
        if self.state == "ready":
            self.state = "play"
        if self.state == "play":
            self.vy = FLAP
        elif self.state == "dead" and self.t > 40:
            self.__init__(self.best)

    def speed(self):
        return min(5.2, 3 + self.score * 0.05)

    def update(self):
        self.t += 1
        for b in BUBBLES:
            b[1] -= b[3]
            if b[1] < -10:
                b[0], b[1] = random.randint(0, W), H + 10
        if self.state == "ready":
            self.y = H / 2 + math.sin(self.t / 15) * 10
            return
        if self.state == "dead":
            self.vy += GRAV
            self.y = min(FLOOR - 12, self.y + self.vy)
            return
        self.vy = min(self.vy + GRAV, 10)
        self.y += self.vy
        sp = self.speed()
        self.dist += sp
        for p in self.pipes:
            p["x"] -= sp
        if self.pipes[-1]["x"] < W - SPACING:
            self.pipes.append(self.new_pipe(W + 20))
        self.pipes = [p for p in self.pipes if p["x"] > -PIPE_W - 20]
        fish = pygame.Rect(FISH_X - 16, int(self.y) - 11, 32, 22)
        for p in self.pipes:
            top = pygame.Rect(p["x"], 0, PIPE_W, p["cy"] - p["gap"] / 2)
            bot = pygame.Rect(p["x"], p["cy"] + p["gap"] / 2, PIPE_W, H)
            if fish.colliderect(top) or fish.colliderect(bot):
                return self.die()
            if p["pearl"] and abs(p["x"] + PIPE_W / 2 - FISH_X) < 22 and abs(p["cy"] - self.y) < 28:
                p["pearl"] = False
                self.score += 3
            if not p["passed"] and p["x"] + PIPE_W < FISH_X - 16:
                p["passed"] = True
                self.score += 1
        if self.y > FLOOR - 12 or self.y < 10:
            self.die()

    def die(self):
        self.state, self.t = "dead", 0
        self.best = max(self.best, self.score)
        self.vy = -5

    def draw_coral(self, p):
        x, cy, gap = int(p["x"]), p["cy"], p["gap"]
        top_h, bot_y = int(cy - gap / 2), int(cy + gap / 2)
        col, dark = (235, 90, 120), (190, 55, 90)
        pygame.draw.rect(screen, col, (x, 0, PIPE_W, top_h), border_radius=10)
        pygame.draw.rect(screen, col, (x - 6, top_h - 22, PIPE_W + 12, 22), border_radius=11)
        pygame.draw.rect(screen, col, (x, bot_y, PIPE_W, H - bot_y), border_radius=10)
        pygame.draw.rect(screen, col, (x - 6, bot_y, PIPE_W + 12, 22), border_radius=11)
        for yy in range(12, max(13, top_h - 24), 34):
            pygame.draw.circle(screen, dark, (x + 18, yy), 4)
            pygame.draw.circle(screen, dark, (x + 44, yy + 12), 3)
        for yy in range(bot_y + 36, FLOOR, 34):
            pygame.draw.circle(screen, dark, (x + 18, yy), 4)
            pygame.draw.circle(screen, dark, (x + 44, yy + 12), 3)
        if p["pearl"]:
            px, py = x + PIPE_W // 2, int(cy)
            pygame.draw.circle(screen, (250, 250, 255), (px, py), 10)
            pygame.draw.circle(screen, (200, 215, 255), (px, py), 10, 2)
            pygame.draw.circle(screen, (255, 255, 255), (px - 3, py - 3), 3)

    def draw(self):
        gradient()
        for b in BUBBLES:
            pygame.draw.circle(screen, (170, 225, 245), (int(b[0]), int(b[1])), b[2], 1)
        for p in self.pipes:
            self.draw_coral(p)
        pygame.draw.rect(screen, (225, 200, 130), (0, FLOOR, W, 60))
        off = int(self.dist) % 40
        for x in range(-off, W, 40):
            pygame.draw.rect(screen, (200, 170, 100), (x, FLOOR, 20, 8))
            pygame.draw.circle(screen, (190, 160, 95), (x + 10, FLOOR + 30), 4)
        ang = max(-30, min(70, -self.vy * 4)) if self.state != "dead" else -70
        spr = pygame.transform.rotate(FISH, ang)
        if self.state == "dead":
            spr = pygame.transform.flip(spr, False, True)
        screen.blit(spr, spr.get_rect(center=(FISH_X, int(self.y))))
        if self.state != "ready":
            t = huge.render(str(self.score), True, (255, 255, 255))
            screen.blit(t, t.get_rect(center=(W // 2, 80)))
        if self.state == "ready":
            t = big.render("Fishy Flap", True, (255, 255, 255))
            s = font.render("Press SPACE / click to swim", True, (255, 255, 255))
            screen.blit(t, t.get_rect(center=(W // 2, 160)))
            screen.blit(s, s.get_rect(center=(W // 2, 215)))
        if self.state == "dead":
            t = big.render("Game Over", True, (255, 255, 255))
            s = font.render(f"Score {self.score}   Best {self.best}", True, (255, 255, 255))
            r = font.render("Press SPACE to retry", True, (255, 255, 255))
            screen.blit(t, t.get_rect(center=(W // 2, 220)))
            screen.blit(s, s.get_rect(center=(W // 2, 275)))
            screen.blit(r, r.get_rect(center=(W // 2, 315)))


game = Game()
while True:
    for e in pygame.event.get():
        if e.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        if (e.type == pygame.KEYDOWN and e.key in (pygame.K_SPACE, pygame.K_UP, pygame.K_w)) \
                or e.type == pygame.MOUSEBUTTONDOWN:
            game.flap()
    game.update()
    game.draw()
    pygame.display.flip()
    clock.tick(60)
