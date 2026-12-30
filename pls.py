"""PLATFORMER.  Install: pip install pygame    Run: python platformer.py"""
import math, random, sys
import pygame
from pygame import Rect
from pygame.math import Vector2 as V

W, H, T, PW, PH = 960, 540, 45, 28, 40
START_LEVEL = 1          # change this to practise a later level
WHITE, GOLD = (245,245,245), (255,210,40)
# Measured in tiles.  ground=(from, to)  plats/crumble=(x, row, width)  movers=(x, row, travel)
# spikes=(x, width)  coins=(x, row)  enemies=x  saws=(x, row, swing)
LEVELS = [
    dict(ground=[(0,12), (15,26), (29,40), (43,56)], plats=[(7,8,3), (20,8,3), (23,6,2), (33,8,3)],
         movers=[], spikes=[(19,1), (36,2), (48,2)], enemies=[9,23,33,51], flag=53,
         coins=[(8,7), (13,7), (21,7), (24,5), (27,7), (34,7), (41,7), (49,7)]),
    dict(ground=[(0,8), (11,18), (28,34), (38,45), (55,66)], plats=[], movers=[(19,9,5), (46,9,5)],
         spikes=[(14,2), (31,1), (41,2), (59,2), (63,1)], enemies=[6,16,32,43,61], flag=64,
         coins=[(9,7), (15,7), (23,7), (36,7), (42,7), (50,7), (60,7)]),
    dict(ground=[(0,7), (38,44), (62,72)],
         plats=[(9,9,2), (13,8,2), (17,7,2), (21,8,2), (25,7,1), (29,8,2), (34,9,2),
                (47,9,2), (51,8,1), (55,7,2), (59,8,1)],
         movers=[], spikes=[(41,1), (69,1)], saws=[(20,7,2), (32.5,8,2), (53.5,7,2), (67,8,1.5)],
         enemies=[40,65], flag=70, coins=[(14,6), (18,5), (25,5), (30,6), (48,7), (56,5)]),
    dict(ground=[(0,6), (30,36), (60,70)], plats=[], movers=[(38,8,5)],
         crumble=[(8,9,2), (12,8,2), (16,7,2), (20,8,2), (24,9,2), (27,9,1),
                  (48,7,1), (51,8,1), (54,7,1), (57,8,1)],
         spikes=[(33,1), (63,2)], saws=[(23,6,2), (53,5.5,2)], enemies=[34,66], flag=68,
         coins=[(13,6), (17,5), (25,7), (48,5), (54,5)]),
    dict(ground=[(0,6), (9,20), (34,46), (62,80)], plats=[], movers=[(21,9,3), (53,8,3)],
         crumble=[(29,8,1), (32,9,1), (48,8,1), (51,7,1), (60,9,1)],
         spikes=[(12,2), (16,2), (37,2), (42,2), (65,2), (70,1), (73,2)],
         saws=[(40,7,2), (50,6,2), (68,8,1.5)], enemies=[18,40,76], flag=78,
         coins=[(13,7), (29,6), (40,8), (51,5), (71,7)]),
    dict(ground=[(0,22)], plats=[(2,8,3), (17,8,3)], movers=[], spikes=[], coins=[],
         enemies=[], flag=999, boss=True),
]

LEVELS[4:4] = [        # level 5: mini boss
    dict(ground=[(0,22)], plats=[(8,8,4)], movers=[], spikes=[], coins=[], enemies=[],
         flag=999, boss="mini")]

# Levels 7-9.  A 4th number of 1 on a mover means it starts at the right end.
LEVELS[6:6] = [
    dict(ground=[(0,5), (38,42), (70,80)], plats=[], movers=[],
         crumble=[(7,9,1), (10,8,1), (13,7,1), (16,8,1), (19,7,1), (22,6,1), (25,7,1), (29,8,1),
                  (32,9,1), (35,8,1), (44,8,1), (47,7,1), (50,8,1), (54,8,1), (57,7,1), (60,6,1),
                  (63,7,1), (67,8,1)],
         spikes=[(40,1), (73,1), (77,2)], saws=[(12,6,2), (27.5,7,2), (52.5,6,2), (65.5,7,2), (75,8,1.5)],
         enemies=[41,72], flag=79, coins=[(22,4), (41,7), (60,4)]),
    dict(ground=[(0,5), (26,29), (55,58), (80,90)], plats=[],
         movers=[(6,8,5), (15,7,5,1), (30,8,5), (39,7,5,1), (48,8,3), (59,9,4), (73,8,3)],
         crumble=[(68,8,1), (71,7,1)], spikes=[(84,2)],
         saws=[(10,6,2), (19,5,2), (34,6,2), (43,5,2), (56.5,8,1.5), (70,5.5,2), (83,8,1.5)],
         enemies=[27,82,87], flag=89, coins=[(15,5), (39,5), (71,5)]),
    dict(ground=[(0,4), (16,24), (44,47), (66,74), (92,100)], plats=[],
         movers=[(25,9,4), (33,8,4,1), (75,8,4), (86,8,3)],
         crumble=[(6,8,1), (9,7,1), (12,8,1), (42,8,1), (49,8,1), (52,7,1), (55,6,1), (58,7,1),
                  (61,8,1), (64,9,1), (84,7,1)],
         spikes=[(18,2), (21,2), (68,2), (71,1), (96,2)],
         saws=[(11,7,2), (45.5,8,1.5), (50.5,6,2), (57,5,2), (63,7,2), (80,5.5,2), (95,8,1.5)],
         enemies=[23,73,98], flag=99, coins=[(9,5), (55,4), (84,5)]),
]

class Boss:
    def __init__(self, king):
        self.king = king
        self.name = "FINAL BOSS" if king else "MINI BOSS"
        self.w, self.h = (90, 80) if king else (70, 60)
        self.full = self.hp = 6 if king else 3
        self.x, self.y, self.vx, self.vy = 16.0*T, 10.0*T-self.h, 0.0, 0.0
        self.cool, self.safe, self.shots = 2.0, 0.0, []

    def rect(self): return Rect(int(self.x), int(self.y), self.w, self.h)

    def update(self, dt, px, py):                  # px, py = player centre
        rage, floor, cx = self.full-self.hp, 10*T-self.h, self.x+self.w/2
        self.cool -= dt
        self.safe -= dt
        if self.y >= floor and self.vy >= 0:
            self.vx = math.copysign((80 if self.king else 65)+25*rage, px-cx)
            if self.cool <= 0:
                self.cool = max(.9, (2.1 if self.king else 2.5)-.25*rage)
                moves = ["leap"]
                if self.king or rage: moves.append("spit")
                if self.king and rage >= 3: moves.append("rain")
                move = random.choice(moves)
                if move == "leap":
                    self.vy, self.vx = -950, (px-cx)*1.3
                elif move == "spit":
                    mouth = V(cx, self.y+self.h*.45)
                    aim = V(px, py)-mouth
                    aim = aim.normalize()*(250+25*rage) if aim.length_squared() else V(250, 0)
                    for turn in ((-18,0,18) if self.king and rage >= 2 else (0,)):
                        self.shots.append([V(mouth), aim.rotate(turn)])
                else:                              # fire from the sky
                    for _ in range(6):
                        self.shots.append([V(random.uniform(30, 22*T-30), random.uniform(-10, 40)), V(0, 230)])
        self.x = max(0, min(22*T-self.w, self.x+self.vx*dt))
        airborne = self.y < floor
        self.vy += 2400*dt
        self.y += self.vy*dt
        if self.y >= floor:
            self.y, self.vy = floor, 0
            if airborne:                           # landing shockwaves: jump them!
                for side in (-1, 1):
                    self.shots.append([V(self.x+self.w/2+side*self.w*.55, 10*T-13), V(side*(270+20*rage), 0)])
        for shot in self.shots:
            shot[0] += shot[1]*dt
        self.shots = [q for q in self.shots if -20 < q[0].x < 22*T+20 and -20 < q[0].y < 10*T]

    def draw(self, screen, cam, clock):
        r, w, h = self.rect().move(-cam, 0), self.w, self.h
        for pos, _ in self.shots:
            pygame.draw.circle(screen, (255,120,20), pos-V(cam, 0), 13)
            pygame.draw.circle(screen, (255,230,90), pos-V(cam, 0), 6)
        body = (90,30,130) if self.king else (40,90,160)
        pygame.draw.ellipse(screen, WHITE if self.safe > 0 and int(clock*12) % 2 else body, r)
        for side in (-1, 1):
            eye = (r.centerx+side*w*.21, r.y+h*.4)
            pygame.draw.circle(screen, WHITE, eye, w//8)
            pygame.draw.circle(screen, (200,0,0), eye, w//18)
            pygame.draw.line(screen, (20,0,20), (eye[0]+side*13, eye[1]-17), (eye[0]-side*10, eye[1]-7), 6)
            if not self.king:                      # horns
                pygame.draw.polygon(screen, (230,225,200), [(r.centerx+side*28, r.y+10),
                    (r.centerx+side*32, r.y-16), (r.centerx+side*10, r.y+3)])
        pygame.draw.arc(screen, (20,0,20), (r.x+w*.28, r.y+h*.62, w*.44, h*.32), 0, math.pi, 5)
        if self.king:
            pygame.draw.polygon(screen, GOLD, [(r.x+22, r.y+12), (r.x+22, r.y-18), (r.x+34, r.y-4),
                (r.x+45, r.y-24), (r.x+56, r.y-4), (r.x+68, r.y-18), (r.x+68, r.y+12)])
        pygame.draw.rect(screen, (60,0,0), (W/2-150, 40, 300, 18))
        pygame.draw.rect(screen, (230,50,50), (W/2-150, 40, 300*self.hp/self.full, 18))

class Level:
    def __init__(self, d):
        self.solids = [Rect(a*T, 10*T, (b-a)*T, 2*T) for a, b in d["ground"]]
        self.plats = [Rect(x*T, y*T, w*T, 18) for x, y, w in d["plats"]]
        # mover: x, y, left end, right end, direction
        self.movers = [[float((x+(n if flip else 0))*T), y*T, x*T, (x+n)*T, -1 if flip else 1]
                       for x, y, n, *flip in d["movers"]]
        self.spikes = [Rect(x*T+6, 10*T-16, w*T-12, 16) for x, w in d["spikes"]]
        self.coins = [V(x*T+T/2, y*T+T/2) for x, y in d["coins"]]
        self.enemies = [[float(x*T), 10*T-30, -1] for x in d["enemies"]]
        self.flag = d["flag"]*T
        self.saws = d.get("saws", [])
        self.crumble = [[Rect(x*T, y*T, w*T, 18), None] for x, y, w in d.get("crumble", [])]
        self.boss = Boss(d["boss"] != "mini") if "boss" in d else None
        self.width = d["ground"][-1][1]*T

class Game:
    def __init__(self, number=0):
        self.number, self.lives, self.score, self.state = number, 3, 0, "play"
        self.bits, self.clock, self.cam = [], 0.0, 0.0
        self.load()

    def load(self):
        self.lv, self.banner = Level(LEVELS[self.number]), 1.8
        self.start_score = self.score
        self.respawn()

    def respawn(self):
        self.x, self.y = float(T), float(8*T)
        self.vx = self.vy = self.coyote = self.buffer = self.run = 0.0
        self.facing, self.ground, self.riding = 1, False, None
        self.cam = 0.0

    def burst(self, x, y, color, n=12):
        for _ in range(n):
            self.bits.append([V(x, y), V(random.uniform(-160,160), random.uniform(-260,40)), .5, color])

    def die(self):
        self.burst(self.x+PW/2, min(self.y+PH/2, H-20), (255,90,90), 25)
        self.lives -= 1
        if self.lives <= 0: self.state = "over"
        else:                                   # restart the whole level
            self.score = self.start_score
            self.load()
            self.banner = .7

    def touches(self, r):
        return self.x < r.right and self.x+PW > r.left and self.y < r.bottom and self.y+PH > r.top

    def advance(self):
        self.number += 1
        self.lives = 3
        if self.number == len(LEVELS): self.state = "won"
        else: self.load()

    def update(self, dt, keys):
        self.clock += dt
        self.banner -= dt
        for b in self.bits:
            b[1].y += 700*dt
            b[0] += b[1]*dt
            b[2] -= dt
        self.bits = [b for b in self.bits if b[2] > 0]
        if self.state != "play": return
        lv = self.lv
        for i, m in enumerate(lv.movers):
            dx = 100*m[4]*dt
            m[0] += dx
            if m[0] >= m[3]: m[4] = -1
            if m[0] <= m[2]: m[4] = 1
            if self.riding == i: self.x += dx

        move = (keys[pygame.K_RIGHT] or keys[pygame.K_d]) - (keys[pygame.K_LEFT] or keys[pygame.K_a])
        if move: self.facing = move
        accel = (3200 if self.ground else 2400)*dt
        self.vx += max(-accel, min(accel, move*300 - self.vx))
        self.coyote = .07 if self.ground else self.coyote-dt  # brief grace after ledges
        self.buffer -= dt
        if self.buffer > 0 and self.coyote > 0:               # one jump only
            self.vy, self.buffer, self.coyote = -920, 0, 0
        self.vy = min(1100, self.vy + (3000 if self.vy < 0 else 3800)*dt)

        self.x = max(0, min(lv.width-PW, self.x + self.vx*dt))
        for s in lv.solids:
            if self.touches(s):
                self.x = s.left-PW if self.vx > 0 else s.right
                self.vx = 0
        old_bottom = self.y + PH
        self.y += self.vy*dt
        self.ground, self.riding = False, None
        for s in lv.solids:
            if self.touches(s):
                if self.vy > 0: self.y, self.ground = s.top-PH, True
                else: self.y = s.bottom
                self.vy = 0
        ledges = [(None, r) for r in lv.plats] + [(i, Rect(int(m[0]), m[1], 3*T, 18)) for i, m in enumerate(lv.movers)]
        for i, p in ledges:                                   # jump up through, land on top
            if self.vy >= 0 and old_bottom <= p.top+2 and self.touches(p):
                self.y, self.vy, self.ground, self.riding = p.top-PH, 0, True, i
        for c in lv.crumble:
            r, timer = c
            if timer is not None:
                c[1] = timer-dt
                if c[1] < 0: r.y += int(600*dt)
            if self.vy >= 0 and (c[1] is None or c[1] > 0) and old_bottom <= r.top+2 and self.touches(r):
                self.y, self.vy, self.ground = r.top-PH, 0, True
                if c[1] is None: c[1] = .35
        if self.ground and move: self.run += dt*16

        for c in lv.coins[:]:
            if c.distance_to((self.x+PW/2, self.y+PH/2)) < 32:
                lv.coins.remove(c)
                self.score += 1
                self.burst(c.x, c.y, GOLD, 8)
        if self.y > H or any(self.touches(s) for s in lv.spikes):
            return self.die()
        for saw in lv.saws:
            if self.near(self.saw_pos(*saw), 17): return self.die()
        if lv.boss:
            boss = lv.boss
            boss.update(dt, self.x+PW/2, self.y+PH/2)
            if any(self.near(pos, 11) for pos, _ in boss.shots): return self.die()
            if boss.safe <= 0 and self.touches(boss.rect()):
                if self.vy > 0 and self.y+PH-boss.y < 35:     # stomp the king
                    boss.hp -= 1
                    boss.safe, boss.cool, self.vy = 1.3, 1.0, -850
                    self.burst(self.x+PW/2, self.y+PH, GOLD, 20)
                    if boss.hp == 0: return self.advance()
                else:
                    return self.die()
        for e in lv.enemies[:]:
            e[0] += (80+11*self.number)*e[2]*dt
            front = e[0] + (32 if e[2] > 0 else 0)
            if not any(s.left < front < s.right for s in lv.solids):
                e[2] *= -1
            if self.touches(Rect(int(e[0]), e[1], 32, 30)):
                if self.vy > 0 and self.y+PH-e[1] < 22:       # stomp
                    lv.enemies.remove(e)
                    self.vy = -620
                    self.burst(e[0]+16, e[1]+15, (150,90,210))
                else:
                    return self.die()
        if self.x+PW > lv.flag: self.advance()

    def saw_pos(self, x, row, swing):
        return V(x*T, row*T + math.sin(self.clock*(1.8+self.number*.22)+x)*swing*T)

    def near(self, pos, radius):
        closest = V(max(self.x, min(pos.x, self.x+PW)), max(self.y, min(pos.y, self.y+PH)))
        return closest.distance_to(pos) < radius

    # ---------- drawing ----------
    def draw(self, screen, sky, font, big, dt):
        lv = self.lv
        target = max(0, min(lv.width-W, self.x - W*.4))
        self.cam += (target-self.cam)*min(1, dt*8)
        cam = int(self.cam)
        screen.blit(sky, (0,0))
        for i in range(8):                                    # parallax clouds and hills
            x = (i*330 - cam*.2) % (W+300) - 150
            for dx, r in ((0,22), (28,30), (60,20)):
                pygame.draw.circle(screen, WHITE, (x+dx, 70+(i*53) % 130), r)
        for i in range(6):
            x = (i*380 - cam*.5) % (W+500) - 250
            pygame.draw.circle(screen, (95,165,110), (x, 560), 170 + (i % 3)*35)
        for s in lv.solids:
            r = s.move(-cam, 0)
            pygame.draw.rect(screen, (120,80,50), r)
            pygame.draw.rect(screen, (70,170,70), (r.x, r.y, r.w, 14))
            for x in range(r.x+20, r.right-8, 37):
                pygame.draw.circle(screen, (95,62,40), (x, r.y+32 + x % 23), 5)
        for p in lv.plats:
            pygame.draw.rect(screen, (165,110,60), p.move(-cam, 0), border_radius=6)
            pygame.draw.rect(screen, (210,160,100), (p.x-cam, p.y, p.w, 5), border_radius=3)
        for m in lv.movers:
            pygame.draw.rect(screen, (90,105,140), (m[0]-cam, m[1], 3*T, 18), border_radius=8)
            for k in range(3):
                pygame.draw.circle(screen, GOLD, (m[0]-cam+T*k+T/2, m[1]+9), 4)
        for s in lv.spikes:
            for x in range(s.x, s.right-10, 14):
                pygame.draw.polygon(screen, (200,205,215), [(x-cam, s.bottom), (x-cam+7, s.top), (x-cam+14, s.bottom)])
        for c in lv.coins:
            w = 3 + abs(math.sin(self.clock*4 + c.x))*17
            pygame.draw.ellipse(screen, GOLD, (c.x-cam-w/2, c.y-11, w, 22))
            pygame.draw.ellipse(screen, (190,140,20), (c.x-cam-w/2, c.y-11, w, 22), 2)
        for x, y, d in lv.enemies:
            squish = math.sin(self.clock*9 + x*.1)*3
            pygame.draw.ellipse(screen, (130,70,190), (x-cam-squish/2, y+squish, 32+squish, 30-squish))
            for off in (10, 22):
                pygame.draw.circle(screen, WHITE, (x-cam+off+d*3, y+12), 5)
                pygame.draw.circle(screen, (20,20,20), (x-cam+off+d*5, y+12), 2)
        for r, timer in lv.crumble:
            shake = random.randint(-2,2) if timer is not None else 0
            pygame.draw.rect(screen, (185,85,65), r.move(shake-cam, 0), border_radius=4)
            for x in range(r.x+12, r.right-6, 22):
                pygame.draw.line(screen, (90,40,30), (x-cam, r.y), (x-cam+8, r.y+17), 2)
        for saw in lv.saws:
            c = self.saw_pos(*saw) - V(cam, 0)
            teeth = [c + V(22 if i % 2 else 15, 0).rotate(i*22.5 + self.clock*500) for i in range(16)]
            pygame.draw.polygon(screen, (190,195,205), teeth)
            pygame.draw.circle(screen, (90,90,100), c, 6)
        if lv.boss: lv.boss.draw(screen, cam, self.clock)
        fx = lv.flag - cam
        pygame.draw.line(screen, (230,230,230), (fx, 10*T), (fx, 6*T), 6)
        wave = math.sin(self.clock*5)*5
        pygame.draw.polygon(screen, (230,60,60), [(fx, 6*T), (fx+55, 6*T+16+wave), (fx, 6*T+32)])
        if self.state == "play": self.draw_hero(screen, cam)
        for pos, _, life, color in self.bits:
            pygame.draw.circle(screen, color, pos-V(cam, 0), 2+life*5)
        screen.blit(font.render(f"Level {min(self.number+1, len(LEVELS))}/{len(LEVELS)}   Coins {self.score}   Lives {self.lives}",
                                True, (20,30,50)), (14, 10))
        text = {"won": "YOU BEAT THE BLOB KING!  (press R)", "over": "GAME OVER  (R to start from level 1)"}.get(self.state)
        if not text and self.banner > 0: text = f"{lv.boss.name}: stomp him {lv.boss.full} times!" if lv.boss else f"LEVEL {self.number+1}"
        if text:
            label = big.render(text, True, GOLD, (30,35,55))
            screen.blit(label, label.get_rect(center=(W/2, H/3)))

    def draw_hero(self, screen, cam):
        x, y, f = self.x-cam+PW/2, self.y, self.facing
        swing = math.sin(self.run)*8 if self.ground and abs(self.vx) > 20 else (0 if self.ground else 6)
        for s in (-1, 1):                                     # legs and shoes
            foot = (x+s*6+s*swing, y+PH-3)
            pygame.draw.line(screen, (45,50,80), (x+s*5, y+28), foot, 7)
            pygame.draw.circle(screen, (30,30,30), (foot[0]+f*2, foot[1]), 4)
        flap = math.sin(self.clock*12)*4
        pygame.draw.polygon(screen, (250,130,40), [(x, y+15), (x-f*26, y+14+flap), (x, y+21)])  # scarf
        pygame.draw.rect(screen, (30,150,140), (x-10, y+14, 20, 17), border_radius=6)
        pygame.draw.circle(screen, (232,180,140), (x, y+9), 10)
        pygame.draw.rect(screen, (75,50,35), (x-10, y-2, 20, 7), border_radius=4)
        pygame.draw.circle(screen, (20,20,20), (x+f*5, y+8), 2)

def main():
    pygame.init()
    screen = pygame.display.set_mode((W, H))
    pygame.display.set_caption("Platformer")
    sky = pygame.Surface((W, H))
    for y in range(H):
        sky.fill((110+y//8, 180+y//12, 240), (0, y, W, 1))
    font, big = pygame.font.SysFont("arial", 22, True), pygame.font.SysFont("arial", 46, True)
    clock, game = pygame.time.Clock(), Game(START_LEVEL-1)
    while True:
        dt = min(clock.tick(60)/1000, 1/45)
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if e.type == pygame.KEYDOWN:
                if e.key in (pygame.K_SPACE, pygame.K_UP, pygame.K_w): game.buffer = .12
                if e.key == pygame.K_r and game.state != "play": game = Game()
            if e.type == pygame.KEYUP and e.key in (pygame.K_SPACE, pygame.K_UP, pygame.K_w):
                game.vy = max(game.vy, -420)              # short tap = short hop
        game.update(dt, pygame.key.get_pressed())
        game.draw(screen, sky, font, big, dt)
        pygame.display.flip()

if __name__ == "__main__":
    main()
