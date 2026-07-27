"""
魂斗罗风格游戏 - 关卡设计与视差滚动背景
"""
import pygame
import random
import math
from settings import *
from entities import Enemy, Boss, PowerUp

class Level:
    """关卡管理器 — 经典魂斗罗第一关地形"""
    
    def __init__(self, assets):
        self.assets = assets
        self.platforms = pygame.sprite.Group()
        self.enemies = pygame.sprite.Group()
        self.powerups = pygame.sprite.Group()
        self.decorations = []  # 装饰物位置列表
        self.water_regions = []  # 水域区域
        
        self.camera_x = 0
        self.level_length = LEVEL_LENGTH
        
        self._build_level()
    
    def _build_level(self):
        """构建关卡 — 经典魂斗罗第一关，地形上移"""
        tile = TILE_SIZE
        GY = SCREEN_HEIGHT - tile * 2 - GROUND_OFFSET_Y  # 上移1个人物高度
        
        # ==== 区域1: 丛林开场 (0-800) ====
        self._add_ground_row(0, 800, GY)
        self._add_plat_row(160, 480, GY - tile * 3, "platform")
        self._add_plat_block(544, GY - tile * 5, "platform", 3)
        
        # ==== 区域2: 第一座桥 + 游泳水域 (800-1280) ====
        # 水域（可游泳）
        self._add_swim_water(800, 1280, GY + tile)
        # 桥面（在水面上方2个tile）
        self._add_plat_row(800, 1280, GY, "platform")
        self._add_plat_block(896, GY - tile * 3, "platform", 3)
        self._add_plat_block(1152, GY - tile * 3, "platform", 2)
        
        # ==== 区域3: 高地攀升 (1280-1920) ====
        self._add_ground_row(1280, 1920, GY)
        for i in range(6):
            self._add_plat_block(1312 + i * 96, GY - tile * 2 - (i % 3) * tile, "platform", 2)
        self._add_plat_row(1504, 1696, GY - tile * 5, "platform")
        self._add_plat_row(1568, 1696, GY - tile * 7, "platform")
        
        # ==== 区域4: 断崖跳跃 (1920-2240) ====
        grounds = [(1920, 1984), (2016, 2112), (2144, 2240)]
        for start, end in grounds:
            self._add_ground_row(start, end, GY)
        self._add_plat_block(1984, GY - tile * 2, "platform", 3)
        self._add_plat_block(2112, GY - tile * 2, "platform", 2)
        self._add_plat_row(1952, 2144, GY - tile * 5, "platform")
        
        # ==== 区域5: 第二座桥 + 游泳水域 (2240-2720) ====
        self._add_swim_water(2240, 2720, GY + tile)
        self._add_plat_row(2240, 2720, GY, "platform")
        self._add_plat_row(2336, 2624, GY - tile * 3, "platform")
        self._add_plat_block(2400, GY - tile * 5, "platform", 4)
        self._add_plat_block(2528, GY - tile * 5, "platform", 3)
        
        # ==== 区域6: 要塞外墙 (2720-3200) ====
        self._add_ground_row(2720, 3200, GY)
        for x in range(2752, 3168, tile * 2):
            self._add_plat_block(x, GY - tile * 3, "platform", 2)
        self._add_plat_row(2848, 3072, GY - tile * 6, "platform")
        
        # ==== 区域7: Boss前据点 (3200-4200) ====
        self._add_ground_row(3200, 4200, GY)
        # 防御平台群
        for x in range(3232, 4160, tile * 3):
            self._add_plat_block(x, GY - tile * 3, "platform", 2)
        for x in range(3296, 4096, tile * 5):
            self._add_plat_block(x, GY - tile * 5, "platform", 3)
        # 单独高台
        self._add_plat_block(3600, GY - tile * 7, "platform", 4)
        
        # ==== 区域8: Boss战场 (4200-4800) ====
        self._add_ground_row(4200, 4800, GY)
        # Boss战平台
        for x in range(4256, 4704, tile * 3):
            self._add_plat_block(x, GY - tile * 3, "platform", 2)
        for x in range(4320, 4640, tile * 4):
            self._add_plat_block(x, GY - tile * 6, "platform", 3)
        
        # === 敌人 ===
        self._spawn_enemies()
        # === 道具 ===
        self._spawn_powerups()
        # === 装饰 ===
        self._gen_decorations()
    
    def _add_ground_row(self, x_start, x_end, y):
        """添加一段地面（双层tile）"""
        tile = TILE_SIZE
        for x in range(x_start, x_end, tile):
            self._add_platform(x, y, "ground")
            self._add_platform(x, y + tile, "ground")
    
    def _add_plat_row(self, x_start, x_end, y, plat_type="platform"):
        """添加一行连续平台"""
        tile = TILE_SIZE
        for x in range(x_start, x_end, tile):
            self._add_platform(x, y, plat_type)
    
    def _add_plat_block(self, x, y, plat_type="platform", width_tiles=1):
        """添加一块平台（指定tile宽度）"""
        tile = TILE_SIZE
        for i in range(width_tiles):
            self._add_platform(x + i * tile, y, plat_type)
    
    def _add_water(self, x_start, x_end, ground_y):
        """标记装饰水域（仅限视觉效果）"""
        self.water_regions.append((x_start, x_end, ground_y))
    
    def _add_swim_water(self, x_start, x_end, ground_y):
        """标记可游泳水域（玩家可以游过去）"""
        self.water_regions.append((x_start, x_end, ground_y))
    
    def _add_platform(self, x, y, plat_type):
        """添加单个平台tile"""
        sprite = pygame.sprite.Sprite()
        tile = TILE_SIZE
        sprite.image = self.assets.get(plat_type)
        sprite.rect = pygame.Rect(x, y, tile, tile)
        self.platforms.add(sprite)
    
    def _spawn_enemies(self):
        """生成敌人 — 合理数量，分布均匀"""
        random.seed(12345)
        GY = SCREEN_HEIGHT - TILE_SIZE * 2 - GROUND_OFFSET_Y
        tile = TILE_SIZE
        
        # 士兵（10个，分布在各区域地面）
        soldiers = [
            (300, GY), (550, GY),
            (1050, GY), (1350, GY), (1650, GY),
            (2000, GY), (2200, GY),
            (2600, GY), (2900, GY), (3100, GY),
        ]
        for px, py in soldiers:
            self.enemies.add(Enemy(px, py - 70, "soldier", self.assets))
        
        # 炮台（5个）
        turrets = [
            (384, GY - tile*3), (1248, GY - tile*3),
            (1600, GY - tile*5), (2432, GY - tile*3),
            (2944, GY - tile*6),
        ]
        for px, py in turrets:
            self.enemies.add(Enemy(px, py - 50, "turret", self.assets))
        
        # 快跑敌人（4个）
        runners = [
            (700, GY), (1500, GY), (2350, GY), (3050, GY),
        ]
        for px, py in runners:
            self.enemies.add(Enemy(px, py - 60, "runner", self.assets))
        
        # 飞行敌人（5个）
        flyers = [
            (400, GY - tile*5), (950, GY - tile*4),
            (2000, GY - tile*5), (2500, GY - tile*4),
            (3350, GY - tile*5),
        ]
        for px, py in flyers:
            self.enemies.add(Enemy(px, py, "flyer", self.assets))
        
        # 狙击兵（4个 — 站在高平台）
        snipers = [
            (576, GY - tile*5), (1568, GY - tile*7),
            (2432, GY - tile*5), (3600, GY - tile*7),
        ]
        for px, py in snipers:
            self.enemies.add(Enemy(px, py - 70, "sniper", self.assets))
        
        # 重甲兵（3个 — 地面慢速巡逻）
        heavies = [
            (900, GY), (2450, GY), (3800, GY),
        ]
        for px, py in heavies:
            self.enemies.add(Enemy(px, py - 80, "heavy", self.assets))
    
    def _spawn_powerups(self):
        """生成道具"""
        GY = SCREEN_HEIGHT - TILE_SIZE * 2 - GROUND_OFFSET_Y
        tile = TILE_SIZE
        
        powerups = [
            (576, GY - tile*5 - 30, "spread"),
            (1152, GY - tile*3 - 30, "machine"),
            (1568, GY - tile*7 - 30, "laser"),
            (2048, GY - tile*5 - 30, "health"),
            (2432, GY - tile*5 - 30, "spread"),
            (2752, GY - tile*3 - 30, "health"),
            (3600, GY - tile*7 - 30, "machine"),
            (4160, GY - tile*3 - 30, "life"),
        ]
        for px, py, ptype in powerups:
            self.powerups.add(PowerUp(px, py, ptype, self.assets))
    
    def _gen_decorations(self):
        """生成装饰物"""
        GY = SCREEN_HEIGHT - TILE_SIZE * 2 - GROUND_OFFSET_Y
        random.seed(67890)
        
        for x in range(0, self.level_length, 80):
            if random.random() < 0.5:
                self.decorations.append({
                    "type": "bush",
                    "x": x + random.randint(-20, 20),
                    "y": GY - 6,
                })
            if random.random() < 0.2:
                self.decorations.append({
                    "type": "rock",
                    "x": x + random.randint(-30, 30),
                    "y": GY - 4,
                })
    
    def update_camera(self, player):
        """更新摄像机位置"""
        target_x = player.rect.centerx - SCREEN_WIDTH // 3
        target_x = max(0, min(target_x, self.level_length - SCREEN_WIDTH))
        self.camera_x += (target_x - self.camera_x) * 0.1
    
    def draw_background(self, screen, shake_x=0, shake_y=0):
        """绘制视差滚动背景"""
        # 天空
        screen.fill(DARK_SKY)
        
        ox = shake_x
        oy = shake_y
        
        # 远山层 (滚动速度 0.2)
        mountains = self.assets.get("bg_mountains")
        bg_width = self.assets.sprites["bg_width"]
        offset = -(self.camera_x * 0.2) % bg_width
        screen.blit(mountains, (offset + ox, oy))
        screen.blit(mountains, (offset - bg_width + ox, oy))
        
        # 树木层 (滚动速度 0.5)
        trees = self.assets.get("bg_trees")
        offset2 = -(self.camera_x * 0.5) % bg_width
        screen.blit(trees, (offset2 + ox, oy))
        screen.blit(trees, (offset2 - bg_width + ox, oy))
        
        # 水域
        self._draw_water(screen, ox, oy)
    
    def _draw_water(self, screen, ox, oy):
        """绘制水域（深水可游泳区 — 明显蓝色水体）"""
        import time
        t = time.time()
        for x_start, x_end, gy in self.water_regions:
            sx = x_start - self.camera_x + ox
            ex = x_end - self.camera_x + ox
            if ex < -100 or sx > SCREEN_WIDTH + 100:
                continue
            sy = gy + oy
            water_height = TILE_SIZE * 3 + 130
            
            # === 水体底色（鲜艳蓝色） ===
            for px in range(max(0, int(sx) - 4), min(SCREEN_WIDTH + 4, int(ex) + 4), 2):
                wave = int(math.sin((px * 0.05 + t * 3) * 1.2) * 4)
                for dy in range(water_height):
                    depth_ratio = dy / water_height
                    r = int(10 + depth_ratio * 15)
                    g = int(80 + depth_ratio * 80)
                    b = int(200 + (1 - depth_ratio) * 55)
                    draw_y = sy + dy + wave
                    if sx + draw_y - sy < SCREEN_HEIGHT and draw_y >= 0:
                        pygame.draw.line(screen, (r, g, b), 
                                       (px, draw_y), (px + 1, draw_y))
            
            # === 水面波浪（最亮层） ===
            for px in range(max(0, int(sx)), min(SCREEN_WIDTH, int(ex)), 3):
                wave = int(math.sin((px * 0.06 + t * 3.5)) * 4.5)
                pygame.draw.rect(screen, (80, 180, 255), 
                               (px, sy + wave - 2, 3, 5))
            
            # === 白色浪花泡沫 ===
            for px in range(max(0, int(sx)), min(SCREEN_WIDTH, int(ex)), 12):
                wave2 = int(math.sin(px * 0.1 + t * 5) * 2)
                if (px // 12 + int(t * 2)) % 3 == 0:
                    pygame.draw.rect(screen, (200, 230, 255),
                                   (px - 4, sy + wave + wave2 - 1, 8, 3))
            
            # === 河岸泥土边缘 ===
            for px in range(max(0, int(sx)), min(SCREEN_WIDTH, int(ex)), TILE_SIZE):
                pygame.draw.rect(screen, BROWN, (px - 2, sy - 6, TILE_SIZE + 4, 8))
                # 岸上草
                pygame.draw.rect(screen, DARK_GREEN, (px + 4, sy - 10, 6, 6))
                pygame.draw.rect(screen, (0, 130, 0), (px + 12, sy - 12, 5, 8))
            
            # === 水底石头 ===
            for px in range(max(0, int(sx)), min(SCREEN_WIDTH, int(ex)), 40):
                if (px // 40 + x_start // 100) % 3 != 0:
                    stone_y = sy + water_height - 10 - (px % 15)
                    pygame.draw.ellipse(screen, DARK_GRAY,
                                      (px + 4, stone_y, 12, 6))
    
    def draw_decorations(self, screen, shake_x=0, shake_y=0):
        """绘制装饰物"""
        for deco in self.decorations:
            sx = deco["x"] - self.camera_x + shake_x
            if -50 < sx < SCREEN_WIDTH + 50:
                sy = deco["y"] + shake_y
                if deco["type"] == "bush":
                    pygame.draw.ellipse(screen, DARK_GREEN, (sx-8, sy-6, 16, 12))
                    pygame.draw.ellipse(screen, (0, 130, 0), (sx-6, sy-4, 12, 8))
                elif deco["type"] == "rock":
                    pygame.draw.ellipse(screen, GRAY, (sx-5, sy-4, 10, 8))
                    pygame.draw.ellipse(screen, DARK_GRAY, (sx-3, sy-2, 6, 4))
    
    def draw(self, screen, groups, shake_x=0, shake_y=0):
        """绘制关卡元素"""
        platforms, enemies, powerups, player_bullets, enemy_bullets, particles, boss, player = groups
        ox = shake_x
        oy = shake_y
        
        # 平台
        for plat in self.platforms:
            sx = plat.rect.x - self.camera_x + ox
            if -TILE_SIZE < sx < SCREEN_WIDTH + TILE_SIZE:
                screen.blit(plat.image, (sx, plat.rect.y + oy))
        
        # 道具
        for pu in powerups:
            sx = pu.rect.x - self.camera_x + ox
            if -50 < sx < SCREEN_WIDTH + 50:
                screen.blit(pu.image, (sx, pu.rect.y + oy))
        
        # 敌人
        for enemy in enemies:
            sx = enemy.rect.x - self.camera_x + ox
            if -100 < sx < SCREEN_WIDTH + 100:
                screen.blit(enemy.image, (sx, enemy.rect.y + oy))
                # 敌人血条
                if enemy.enemy_type == "turret" or enemy.health > 1:
                    bar_w = enemy.rect.width
                    bar_h = 4
                    hp_ratio = enemy.health / enemy.max_health
                    pygame.draw.rect(screen, RED, (sx, enemy.rect.top - 8 + oy, bar_w, bar_h))
                    pygame.draw.rect(screen, GREEN, (sx, enemy.rect.top - 8 + oy, bar_w * hp_ratio, bar_h))
        
        # Boss
        if boss and boss.alive():
            sx = boss.rect.x - self.camera_x + ox
            if -200 < sx < SCREEN_WIDTH + 200:
                screen.blit(boss.image, (sx, boss.rect.y + oy))
                # Boss血条（不受震动影响）
                bar_w = 200
                bar_h = 12
                bar_x = SCREEN_WIDTH // 2 - bar_w // 2
                bar_y = 20
                hp_ratio = boss.health / boss.max_health
                pygame.draw.rect(screen, DARK_GRAY, (bar_x-2, bar_y-2, bar_w+4, bar_h+4))
                pygame.draw.rect(screen, RED, (bar_x, bar_y, bar_w, bar_h))
                pygame.draw.rect(screen, GREEN, (bar_x, bar_y, bar_w * hp_ratio, bar_h))
                # Boss名称
                font = pygame.font.Font(None, 24)
                name_text = font.render("BOSS - 机甲守卫", True, WHITE)
                screen.blit(name_text, (bar_x, bar_y - 18))
        
        # 玩家子弹
        for bullet in player_bullets:
            sx = bullet.rect.x - self.camera_x + ox
            screen.blit(bullet.image, (sx, bullet.rect.y + oy))
        
        # 敌人子弹
        for bullet in enemy_bullets:
            sx = bullet.rect.x - self.camera_x + ox
            screen.blit(bullet.image, (sx, bullet.rect.y + oy))
        
        # 粒子
        for p in particles:
            sx = p.rect.x - self.camera_x + ox
            screen.blit(p.image, (sx, p.rect.y + oy))
        
        # 玩家
        if player.state != "dead" or player.invincible_timer > 0:
            sx = player.rect.x - self.camera_x + ox
            screen.blit(player.image, (sx, player.rect.y + oy))


class LevelManager:
    """多关卡管理器"""
    
    def __init__(self, assets):
        self.assets = assets
        self.current_level_idx = 0
        self.levels = [
            {"name": "第一关：丛林前线", "length": LEVEL_LENGTH, "bg_color": (20, 30, 60)},
        ]
    
    def create_level(self, level_idx):
        """创建指定关卡"""
        if level_idx < len(self.levels):
            return Level(self.assets)
        return None
