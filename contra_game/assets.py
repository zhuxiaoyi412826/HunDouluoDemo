"""
魂斗罗风格游戏 - 程序化像素素材生成
所有素材均通过pygame绘制，无需外部文件
"""
import pygame
import math
from settings import *

class Assets:
    """素材管理器 - 程序化生成所有游戏图形"""
    
    def __init__(self):
        self.sprites = {}
        self._generate_all()
    
    def _generate_all(self):
        """生成所有游戏素材"""
        self._gen_player()
        self._gen_enemies()
        self._gen_boss()
        self._gen_bullets()
        self._gen_powerups()
        self._gen_explosion()
        self._gen_background()
        self._gen_platforms()
        self._scale_sprites()
    
    def _gen_player(self):
        """生成玩家精灵（像素风格肌肉男）"""
        w, h = 40, 48
        # 站立帧
        stand = pygame.Surface((w, h), pygame.SRCALPHA)
        self._draw_soldier_body(stand, 20, 4)
        self.sprites["player_stand"] = stand
        
        # 跑动帧1
        run1 = pygame.Surface((w, h), pygame.SRCALPHA)
        self._draw_soldier_body(run1, 20, 4, run_frame=1)
        self.sprites["player_run1"] = run1
        
        # 跑动帧2
        run2 = pygame.Surface((w, h), pygame.SRCALPHA)
        self._draw_soldier_body(run2, 20, 4, run_frame=2)
        self.sprites["player_run2"] = run2
        
        # 跳跃帧
        jump = pygame.Surface((w, h), pygame.SRCALPHA)
        self._draw_soldier_body(jump, 20, 4, jump=True)
        self.sprites["player_jump"] = jump
        
        # 死亡帧
        dead = pygame.Surface((w, h), pygame.SRCALPHA)
        self._draw_soldier_body(dead, 20, 4, dead=True)
        self.sprites["player_dead"] = dead
        
        # 趴下帧（较宽较矮）
        pw, ph = 50, 24
        prone = pygame.Surface((pw, ph), pygame.SRCALPHA)
        self._draw_soldier_prone(prone, pw, ph)
        self.sprites["player_prone"] = prone
    
    def _draw_soldier_body(self, surf, cx, head_y, run_frame=0, jump=False, dead=False):
        """绘制像素风格士兵身体"""
        # 肤色
        skin = (255, 200, 150)
        skin_dark = (220, 170, 120)
        # 衣服颜色 - 蓝白风格
        shirt = (30, 80, 200)
        pants = (50, 50, 150)
        boots = (80, 50, 30)
        hair = (50, 30, 10)
        bandana = (200, 30, 30)
        
        if dead:
            skin = (150, 150, 150)
            shirt = (100, 100, 100)
            pants = (80, 80, 80)
            bandana = (120, 50, 50)
        
        # 头部
        pygame.draw.rect(surf, skin, (cx-6, head_y, 12, 10))
        pygame.draw.rect(surf, hair, (cx-6, head_y, 12, 4))
        pygame.draw.rect(surf, bandana, (cx-6, head_y, 12, 2))
        # 护目镜
        pygame.draw.rect(surf, BLACK, (cx-3, head_y+2, 6, 3))
        
        # 身体
        body_top = head_y + 10
        pygame.draw.rect(surf, shirt, (cx-7, body_top, 14, 14))
        # 腰带
        pygame.draw.rect(surf, BROWN, (cx-7, body_top+12, 14, 3))
        
        # 手臂
        arm_y = body_top + 1
        if not dead:
            # 右臂（持枪）
            gun_dir = 0
            pygame.draw.rect(surf, shirt, (cx+7, arm_y, 12, 5))
            pygame.draw.rect(surf, skin, (cx+19, arm_y, 4, 5))
            # 枪
            pygame.draw.rect(surf, DARK_GRAY, (cx+12, arm_y+1, 8, 3))
            # 左臂
            pygame.draw.rect(surf, shirt, (cx-14, arm_y, 7, 5))
            pygame.draw.rect(surf, skin, (cx-14, arm_y, 3, 5))
        else:
            pygame.draw.rect(surf, shirt, (cx+7, arm_y+5, 12, 4))
            pygame.draw.rect(surf, shirt, (cx-14, arm_y+5, 7, 4))
        
        # 腿部
        leg_top = body_top + 15
        if run_frame == 1:
            pygame.draw.rect(surf, pants, (cx-5, leg_top, 5, 12))
            pygame.draw.rect(surf, pants, (cx+1, leg_top+2, 5, 10))
            pygame.draw.rect(surf, boots, (cx-5, leg_top+11, 6, 3))
            pygame.draw.rect(surf, boots, (cx+1, leg_top+11, 6, 3))
        elif run_frame == 2:
            pygame.draw.rect(surf, pants, (cx-5, leg_top+2, 5, 10))
            pygame.draw.rect(surf, pants, (cx+1, leg_top, 5, 12))
            pygame.draw.rect(surf, boots, (cx-5, leg_top+11, 6, 3))
            pygame.draw.rect(surf, boots, (cx+1, leg_top+11, 6, 3))
        elif jump:
            pygame.draw.rect(surf, pants, (cx-5, leg_top, 5, 8))
            pygame.draw.rect(surf, pants, (cx+1, leg_top, 5, 8))
            pygame.draw.rect(surf, boots, (cx-5, leg_top+7, 6, 3))
            pygame.draw.rect(surf, boots, (cx+1, leg_top+7, 6, 3))
        else:
            pygame.draw.rect(surf, pants, (cx-5, leg_top, 5, 14))
            pygame.draw.rect(surf, pants, (cx+1, leg_top, 5, 14))
            pygame.draw.rect(surf, boots, (cx-5, leg_top+13, 6, 3))
            pygame.draw.rect(surf, boots, (cx+1, leg_top+13, 6, 3))
    
    def _draw_soldier_prone(self, surf, w, h):
        """绘制趴下姿态的像素士兵"""
        skin = (255, 200, 150)
        shirt = (30, 80, 200)
        pants = (50, 50, 150)
        boots = (80, 50, 30)
        hair = (50, 30, 10)
        bandana = (200, 30, 30)

        # 头部（侧面，趴下时头朝右）
        head_cx = w - 14
        head_y = 2
        pygame.draw.ellipse(surf, skin, (head_cx-6, head_y, 14, 10))
        pygame.draw.rect(surf, hair, (head_cx-6, head_y, 14, 4))
        pygame.draw.rect(surf, bandana, (head_cx-6, head_y, 14, 2))
        pygame.draw.rect(surf, BLACK, (head_cx+1, head_y+2, 6, 3))

        # 身体（水平）
        pygame.draw.rect(surf, shirt, (12, 8, w - 30, 12))

        # 向前伸出的手臂 + 枪
        pygame.draw.rect(surf, shirt, (head_cx + 6, 9, 7, 5))
        pygame.draw.rect(surf, skin, (head_cx + 13, 9, 4, 5))
        pygame.draw.rect(surf, DARK_GRAY, (head_cx + 8, 10, 10, 3))

        # 后腿
        pygame.draw.rect(surf, pants, (4, 12, 10, 6))
        pygame.draw.rect(surf, boots, (1, 17, 10, 4))

        # 前腿
        pygame.draw.rect(surf, pants, (18, 12, 10, 6))
        pygame.draw.rect(surf, boots, (15, 17, 10, 4))
    
    def _gen_enemies(self):
        """生成敌人精灵"""
        # 士兵敌人
        w, h = 36, 44
        soldier = pygame.Surface((w, h), pygame.SRCALPHA)
        self._draw_enemy_soldier(soldier, 18, 4)
        self.sprites["enemy_soldier"] = soldier
        
        # 炮台
        w, h = 36, 30
        turret = pygame.Surface((w, h), pygame.SRCALPHA)
        # 底座
        pygame.draw.rect(turret, DARK_GRAY, (4, 12, 28, 18))
        pygame.draw.rect(turret, GRAY, (2, 24, 32, 6))
        # 炮管
        pygame.draw.rect(turret, (100, 100, 100), (14, 2, 8, 14))
        pygame.draw.ellipse(turret, RED, (12, 10, 12, 8))
        self.sprites["enemy_turret"] = turret
        
        # 快跑敌人
        w, h = 30, 38
        runner = pygame.Surface((w, h), pygame.SRCALPHA)
        pygame.draw.rect(runner, (200, 50, 50), (4, 4, 22, 30))
        pygame.draw.rect(runner, BLACK, (10, 8, 10, 8))
        pygame.draw.rect(runner, (150, 30, 30), (4, 32, 8, 5))
        pygame.draw.rect(runner, (150, 30, 30), (18, 32, 8, 5))
        self.sprites["enemy_runner"] = runner
        
        # 飞行敌人
        w, h = 32, 28
        flyer = pygame.Surface((w, h), pygame.SRCALPHA)
        pygame.draw.ellipse(flyer, (150, 50, 200), (4, 4, 24, 16))
        pygame.draw.rect(flyer, RED, (10, 8, 12, 4))
        # 翅膀
        pygame.draw.polygon(flyer, (200, 100, 255), [(0, 14), (4, 8), (4, 20)])
        pygame.draw.polygon(flyer, (200, 100, 255), [(32, 14), (28, 8), (28, 20)])
        self.sprites["enemy_flyer"] = flyer
        
        # 狙击兵（高平台站位）
        w, h = 36, 44
        sniper = pygame.Surface((w, h), pygame.SRCALPHA)
        self._draw_enemy_soldier(sniper, 18, 4)
        # 添加瞄准镜标记
        pygame.draw.rect(sniper, (0, 200, 0), (6, 2, 24, 1))  # 绿色贝雷帽
        self.sprites["enemy_sniper"] = sniper
        
        # 重甲兵（大块头）
        w, h = 42, 50
        heavy = pygame.Surface((w, h), pygame.SRCALPHA)
        # 厚重身体
        pygame.draw.rect(heavy, (80, 50, 50), (4, 10, 34, 36))
        pygame.draw.rect(heavy, (60, 30, 30), (6, 14, 30, 28))
        # 头盔
        pygame.draw.rect(heavy, (50, 50, 40), (8, 2, 26, 12))
        pygame.draw.rect(heavy, BLACK, (14, 6, 14, 4))
        # 重甲肩甲
        pygame.draw.rect(heavy, DARK_GRAY, (2, 12, 5, 18))
        pygame.draw.rect(heavy, DARK_GRAY, (35, 12, 5, 18))
        # 腿
        pygame.draw.rect(heavy, (50, 30, 20), (8, 40, 12, 10))
        pygame.draw.rect(heavy, (50, 30, 20), (22, 40, 12, 10))
        pygame.draw.rect(heavy, (80, 50, 30), (6, 48, 14, 4))
        pygame.draw.rect(heavy, (80, 50, 30), (22, 48, 14, 4))
        self.sprites["enemy_heavy"] = heavy
    
    def _draw_enemy_soldier(self, surf, cx, head_y):
        """绘制敌方士兵"""
        skin = (180, 140, 100)
        uniform = (180, 40, 40)
        pants = (100, 30, 30)
        boots = (50, 30, 20)
        helmet = (60, 60, 50)
        
        # 头盔
        pygame.draw.rect(surf, helmet, (cx-6, head_y, 12, 7))
        pygame.draw.rect(surf, skin, (cx-4, head_y+7, 8, 4))
        pygame.draw.rect(surf, BLACK, (cx-2, head_y+8, 4, 2))
        
        # 身体
        body_top = head_y + 11
        pygame.draw.rect(surf, uniform, (cx-6, body_top, 12, 14))
        pygame.draw.rect(surf, BROWN, (cx-6, body_top+12, 12, 2))
        
        # 腿
        leg_top = body_top + 14
        pygame.draw.rect(surf, pants, (cx-4, leg_top, 4, 12))
        pygame.draw.rect(surf, pants, (cx+1, leg_top, 4, 12))
        pygame.draw.rect(surf, boots, (cx-4, leg_top+11, 5, 3))
        pygame.draw.rect(surf, boots, (cx+1, leg_top+11, 5, 3))
    
    def _gen_boss(self):
        """生成Boss精灵"""
        w, h = 100, 120
        boss = pygame.Surface((w, h), pygame.SRCALPHA)
        
        # 大型机甲Boss
        body_color = (80, 80, 100)
        accent = (200, 50, 50)
        
        # 主体
        pygame.draw.rect(boss, body_color, (20, 30, 60, 70))
        pygame.draw.rect(boss, (60, 60, 80), (25, 35, 50, 60))
        
        # 头部/驾驶舱
        pygame.draw.rect(boss, DARK_GRAY, (30, 5, 40, 30))
        pygame.draw.rect(boss, accent, (35, 10, 30, 10))
        pygame.draw.rect(boss, YELLOW, (40, 12, 8, 6))
        
        # 手臂/武器
        pygame.draw.rect(boss, body_color, (0, 40, 20, 25))
        pygame.draw.rect(boss, body_color, (80, 40, 20, 25))
        pygame.draw.rect(boss, accent, (0, 60, 25, 10))
        pygame.draw.rect(boss, accent, (75, 60, 25, 10))
        
        # 腿部
        pygame.draw.rect(boss, body_color, (20, 95, 25, 25))
        pygame.draw.rect(boss, body_color, (55, 95, 25, 25))
        pygame.draw.rect(boss, DARK_GRAY, (20, 120, 25, 8))
        pygame.draw.rect(boss, DARK_GRAY, (55, 120, 25, 8))
        
        # 肩部装甲
        pygame.draw.rect(boss, accent, (15, 28, 10, 15))
        pygame.draw.rect(boss, accent, (75, 28, 10, 15))
        
        self.sprites["boss"] = boss
        
        # Boss受伤闪烁版本
        boss_hurt = boss.copy()
        hurt_overlay = pygame.Surface((w, h), pygame.SRCALPHA)
        hurt_overlay.fill((255, 255, 255, 100))
        boss_hurt.blit(hurt_overlay, (0, 0))
        self.sprites["boss_hurt"] = boss_hurt
    
    def _gen_bullets(self):
        """生成子弹精灵"""
        # 玩家子弹
        bullet = pygame.Surface((BULLET_W, BULLET_H), pygame.SRCALPHA)
        pygame.draw.rect(bullet, YELLOW, (0, 0, BULLET_W, BULLET_H))
        pygame.draw.rect(bullet, WHITE, (1, 0, BULLET_W-2, 2))
        self.sprites["bullet_player"] = bullet
        
        # 激光弹
        laser_bullet = pygame.Surface((10, 4), pygame.SRCALPHA)
        pygame.draw.rect(laser_bullet, CYAN, (0, 0, 10, 4))
        pygame.draw.rect(laser_bullet, WHITE, (2, 1, 6, 2))
        self.sprites["bullet_laser"] = laser_bullet
        
        # 敌人子弹
        enemy_bullet = pygame.Surface((6, 6), pygame.SRCALPHA)
        pygame.draw.circle(enemy_bullet, RED, (3, 3), 3)
        pygame.draw.circle(enemy_bullet, ORANGE, (3, 3), 2)
        self.sprites["bullet_enemy"] = enemy_bullet
        
        # Boss子弹
        boss_bullet = pygame.Surface((10, 10), pygame.SRCALPHA)
        pygame.draw.circle(boss_bullet, MAGENTA, (5, 5), 5)
        pygame.draw.circle(boss_bullet, WHITE, (5, 5), 3)
        self.sprites["bullet_boss"] = boss_bullet
    
    def _gen_powerups(self):
        """生成道具精灵"""
        size = POWERUP_SIZE
        # 翅膀（散弹枪）
        s = pygame.Surface((size, size), pygame.SRCALPHA)
        pygame.draw.rect(s, ORANGE, (4, 4, size-8, size-8), border_radius=4)
        pygame.draw.rect(s, BLACK, (size//2-3, 6, 2, size-12))
        pygame.draw.rect(s, BLACK, (6, size//2-3, size-12, 2))
        self.sprites["powerup_spread"] = s
        
        # M（机关枪）
        m = pygame.Surface((size, size), pygame.SRCALPHA)
        pygame.draw.rect(m, RED, (4, 4, size-8, size-8), border_radius=4)
        font = pygame.font.Font(None, 22)
        text = font.render("M", True, WHITE)
        m.blit(text, (6, 3))
        self.sprites["powerup_machine"] = m
        
        # L（激光）
        l = pygame.Surface((size, size), pygame.SRCALPHA)
        pygame.draw.rect(l, CYAN, (4, 4, size-8, size-8), border_radius=4)
        text = font.render("L", True, BLACK)
        l.blit(text, (7, 3))
        self.sprites["powerup_laser"] = l
        
        # 红心（生命恢复）
        h = pygame.Surface((size, size), pygame.SRCALPHA)
        pygame.draw.rect(h, GREEN, (4, 4, size-8, size-8), border_radius=4)
        pygame.draw.polygon(h, WHITE, [(size//2, size-7), (size//2-4, size-12), (size//2-9, size-12),
                                        (size//2-11, size-8), (size//2-11, size-4), (size//2, size-2),
                                        (size//2+11, size-4), (size//2+11, size-8), (size//2+9, size-12),
                                        (size//2+4, size-12)])
        self.sprites["powerup_health"] = h
        
        # 1UP（加命）
        u = pygame.Surface((size, size), pygame.SRCALPHA)
        pygame.draw.rect(u, YELLOW, (4, 4, size-8, size-8), border_radius=4)
        font_small = pygame.font.Font(None, 16)
        text = font_small.render("1UP", True, BLACK)
        u.blit(text, (3, 5))
        self.sprites["powerup_life"] = u
    
    def _gen_explosion(self):
        """生成爆炸动画帧"""
        frames = []
        for i in range(5):
            radius = 8 + i * 6
            surf = pygame.Surface((radius*2+4, radius*2+4), pygame.SRCALPHA)
            cx, cy = radius+2, radius+2
            colors = [YELLOW, ORANGE, RED, RED, DARK_GRAY]
            alpha = 255 - i * 30
            
            for j in range(3):
                r = radius - j * (radius//3)
                c = list(colors[min(j+i, len(colors)-1)])
                c.append(min(255, alpha))
                pygame.draw.circle(surf, tuple(c), (cx, cy), r)
            
            # 碎片
            for _ in range(6):
                angle = (i * 60 + _ * 60) * 3.14159 / 180
                dx = int(math.cos(angle) * (radius - 2))
                dy = int(math.sin(angle) * (radius - 2))
                c = list(ORANGE if _ % 2 == 0 else YELLOW)
                c.append(min(255, alpha))
                pygame.draw.rect(surf, tuple(c), (cx+dx-1, cy+dy-1, 3, 3))
            
            frames.append(surf)
        self.sprites["explosion"] = frames
    
    def _gen_background(self):
        """生成视差滚动背景层"""
        # 远山层
        mountains = pygame.Surface((SCREEN_WIDTH + 400, SCREEN_HEIGHT), pygame.SRCALPHA)
        # 天空渐变
        for y in range(SCREEN_HEIGHT):
            t = y / SCREEN_HEIGHT
            r = int(20 + t * 60)
            g = int(30 + t * 80)
            b = int(60 + t * 120)
            pygame.draw.line(mountains, (r, g, b), (0, y), (SCREEN_WIDTH+400, y))
        
        # 远山
        for x in range(0, SCREEN_WIDTH+400, 60):
            h = 80 + int(math.sin(x * 0.02) * 40 + math.sin(x * 0.05) * 30)
            points = [(x-30, SCREEN_HEIGHT), (x-30, SCREEN_HEIGHT-h),
                      (x, SCREEN_HEIGHT-h-30), (x+30, SCREEN_HEIGHT-h), (x+60, SCREEN_HEIGHT)]
            pygame.draw.polygon(mountains, (40, 50, 80), points)
            if h > 100:
                pygame.draw.polygon(mountains, (60, 70, 100), 
                    [(x-20, SCREEN_HEIGHT-h+10), (x, SCREEN_HEIGHT-h-20), (x+20, SCREEN_HEIGHT-h+10)])
        
        # 星星
        import random
        random.seed(42)
        for _ in range(50):
            sx = random.randint(0, SCREEN_WIDTH+400)
            sy = random.randint(0, SCREEN_HEIGHT//2)
            brightness = random.randint(100, 255)
            pygame.draw.circle(mountains, (brightness, brightness, brightness), (sx, sy), 1)
        
        self.sprites["bg_mountains"] = mountains
        self.sprites["bg_width"] = SCREEN_WIDTH + 400
        
        # 近景树木层
        trees = pygame.Surface((SCREEN_WIDTH + 400, SCREEN_HEIGHT), pygame.SRCALPHA)
        for x in range(0, SCREEN_WIDTH+400, 100):
            # 树干
            th = 60 + int(math.sin(x * 0.1) * 20)
            pygame.draw.rect(trees, (60, 40, 20), (x-3, SCREEN_HEIGHT-th-40, 6, th))
            # 树冠
            for layer in [(x, SCREEN_HEIGHT-th-50, 30), (x-15, SCREEN_HEIGHT-th-40, 25), (x+15, SCREEN_HEIGHT-th-40, 22)]:
                pygame.draw.circle(trees, (20, 80, 20), (layer[0], layer[1]), layer[2])
                pygame.draw.circle(trees, (30, 100, 30), (layer[0]+3, layer[1]-2), layer[2]-5)
        
        self.sprites["bg_trees"] = trees
    
    def _gen_platforms(self):
        """生成平台/地面素材"""
        tile = TILE_SIZE
        
        # 地面方块
        ground = pygame.Surface((tile, tile))
        ground.fill(BROWN)
        pygame.draw.rect(ground, DARK_BROWN, (0, 0, tile, 3))
        pygame.draw.rect(ground, (120, 80, 30), (0, 3, tile, tile-3))
        # 纹理
        for i in range(4):
            for j in range(4):
                if (i+j) % 2:
                    pygame.draw.rect(ground, (100, 65, 25), (i*8+1, j*8+4, 6, 6))
        self.sprites["ground"] = ground
        
        # 金属平台
        platform = pygame.Surface((tile, tile))
        platform.fill(GRAY)
        pygame.draw.rect(platform, DARK_GRAY, (0, 0, tile, 2))
        pygame.draw.rect(platform, LIGHT_GRAY, (0, 2, tile, 4))
        pygame.draw.rect(platform, DARK_GRAY, (0, tile-2, tile, 2))
        for i in range(tile//8):
            pygame.draw.line(platform, DARK_GRAY, (i*8, 0), (i*8, tile))
        self.sprites["platform"] = platform
    
    def _scale_sprites(self):
        """将所有精灵统一放大 SPRITE_SCALE 倍"""
        scale = SPRITE_SCALE
        keys_to_scale = ["player_stand", "player_run1", "player_run2",
                        "player_jump", "player_dead", "player_prone",
                        "enemy_soldier", "enemy_turret", "enemy_runner",
                        "enemy_flyer", "enemy_sniper", "enemy_heavy",
                        "boss", "boss_hurt",
                        "bullet_player", "bullet_laser", "bullet_enemy",
                        "bullet_boss",
                        "powerup_spread", "powerup_machine", "powerup_laser",
                        "powerup_health", "powerup_life"]
        for key in keys_to_scale:
            if key in self.sprites:
                img = self.sprites[key]
                w = int(img.get_width() * scale)
                h = int(img.get_height() * scale)
                self.sprites[key] = pygame.transform.scale(img, (w, h))
        # 爆炸帧也放大
        if "explosion" in self.sprites:
            scaled_frames = []
            for img in self.sprites["explosion"]:
                w = int(img.get_width() * scale)
                h = int(img.get_height() * scale)
                scaled_frames.append(pygame.transform.scale(img, (w, h)))
            self.sprites["explosion"] = scaled_frames
    
    def get(self, name):
        """获取素材"""
        return self.sprites.get(name)
