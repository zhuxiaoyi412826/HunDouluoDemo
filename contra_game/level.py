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
        self._precompute_water_surfaces()
    
    def _build_level(self):
        """构建关卡 — 经典魂斗罗第一关，参考原版地图设计"""
        tile = TILE_SIZE
        GY = SCREEN_HEIGHT - tile * 2 - GROUND_OFFSET_Y

        # ==== 区域1: 丛林开场 (0-800) — 多层路线 ====
        self._add_ground_row(0, 800, GY)
        # 低层路线
        self._add_plat_block(160, GY - tile * 3, "platform", 3)
        # 高层路线（奖励路线）
        self._add_plat_block(352, GY - tile * 5, "platform", 2)
        self._add_plat_block(512, GY - tile * 4, "platform", 2)
        # 过渡踏脚石
        self._add_plat_block(640, GY - tile * 3, "platform", 2)

        # ==== 区域2: 第一座桥 + 游泳水域 (800-1280) ====
        self._add_swim_water(800, 1280, GY + tile)
        self._add_plat_row(800, 1280, GY, "platform")
        # 桥上方高路线（阶梯式）
        self._add_plat_block(864, GY - tile * 4, "platform", 2)
        self._add_plat_block(1024, GY - tile * 5, "platform", 2)
        self._add_plat_block(1184, GY - tile * 4, "platform", 2)

        # ==== 区域3: 高地攀升 (1280-1920) — 阶梯式上升 ====
        self._add_ground_row(1280, 1920, GY)
        # 上升阶梯：低→中→高→中
        self._add_plat_block(1344, GY - tile * 2, "platform", 2)
        self._add_plat_block(1504, GY - tile * 4, "platform", 2)
        self._add_plat_block(1664, GY - tile * 6, "platform", 2)
        self._add_plat_block(1824, GY - tile * 4, "platform", 2)

        # ==== 区域4: 断崖水域 (1920-2240) — 浮岛跳跃 ====
        self._add_swim_water(1920, 2240, GY + tile)
        # 浮岛（高度变化，落入水中可游泳）
        self._add_plat_block(1920, GY, "platform", 2)
        self._add_plat_block(2016, GY - tile * 2, "platform", 2)
        self._add_plat_block(2112, GY, "platform", 2)

        # ==== 区域5: 第二座桥 + 游泳水域 (2240-2720) ====
        self._add_swim_water(2240, 2720, GY + tile)
        self._add_plat_row(2240, 2720, GY, "platform")
        # 桥上方高路线
        self._add_plat_block(2304, GY - tile * 4, "platform", 2)
        self._add_plat_block(2464, GY - tile * 5, "platform", 2)
        self._add_plat_block(2624, GY - tile * 4, "platform", 2)

        # ==== 区域6: 要塞外墙 (2720-3200) — 垂直柱状结构 ====
        self._add_ground_row(2720, 3200, GY)
        # 低层
        self._add_plat_block(2784, GY - tile * 3, "platform", 2)
        self._add_plat_block(2976, GY - tile * 3, "platform", 2)
        # 中层
        self._add_plat_block(2848, GY - tile * 5, "platform", 2)
        self._add_plat_block(3040, GY - tile * 5, "platform", 2)
        # 高层（顶层瞭望台）
        self._add_plat_block(2912, GY - tile * 7, "platform", 3)

        # ==== 区域7: Boss前据点 (3200-4200) — 稀疏掩体 ====
        self._add_ground_row(3200, 4200, GY)
        # 少量掩体平台供躲避
        self._add_plat_block(3328, GY - tile * 3, "platform", 2)
        self._add_plat_block(3584, GY - tile * 4, "platform", 2)
        self._add_plat_block(3840, GY - tile * 3, "platform", 2)
        self._add_plat_block(4064, GY - tile * 5, "platform", 2)

        # ==== 区域8: Boss战场 (4200-4800) — 开阔带少量掩体 ====
        self._add_ground_row(4200, 4800, GY)
        # 2个低矮掩体用于躲避火球
        self._add_plat_block(4320, GY - tile * 3, "platform", 2)
        self._add_plat_block(4544, GY - tile * 3, "platform", 2)
        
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
        sprite.plat_type = plat_type  # 记录类型，便于精细度切换时刷新
        self.platforms.add(sprite)

    def _precompute_water_surfaces(self):
        """预渲染水域底色 Surface（渐变蓝），避免每帧逐像素绘制"""
        self._water_surfaces = []
        water_height = 80  # 1个人物高度
        for x_start, x_end, gy in self.water_regions:
            w = x_end - x_start
            surf = pygame.Surface((w, water_height)).convert()
            # 逐行填充渐变（只需一次，不再每帧重复）
            for dy in range(water_height):
                depth_ratio = dy / water_height
                r = int(10 + depth_ratio * 15)
                g = int(80 + depth_ratio * 80)
                b = int(200 + (1 - depth_ratio) * 55)
                pygame.draw.line(surf, (r, g, b), (0, dy), (w, dy))
            self._water_surfaces.append((x_start, x_end, gy, surf))

    def _spawn_enemies(self):
        """生成敌人 — 适配新地形，合理分布"""
        random.seed(12345)
        GY = SCREEN_HEIGHT - TILE_SIZE * 2 - GROUND_OFFSET_Y
        tile = TILE_SIZE

        # 士兵（10个，分布在各区域地面）
        soldiers = [
            (250, GY), (500, GY),
            (1050, GY), (1400, GY), (1750, GY),
            (2080, GY), (2300, GY),
            (2600, GY), (2900, GY), (3150, GY),
        ]
        for px, py in soldiers:
            self.enemies.add(Enemy(px, py - 70, "soldier", self.assets))

        # 炮台（5个，放在平台上）
        turrets = [
            (160, GY - tile*3),          # 区域1低层平台
            (864, GY - tile*4),          # 区域2桥上高路线
            (1664, GY - tile*6),         # 区域3最高平台
            (2464, GY - tile*5),         # 区域5桥上高路线
            (2912, GY - tile*7),         # 区域6顶层瞭望台
        ]
        for px, py in turrets:
            self.enemies.add(Enemy(px, py - 50, "turret", self.assets))

        # 快跑敌人（4个，地面追击）
        runners = [
            (600, GY), (1500, GY), (2350, GY), (3000, GY),
        ]
        for px, py in runners:
            self.enemies.add(Enemy(px, py - 60, "runner", self.assets))

        # 飞行敌人（5个）
        flyers = [
            (400, GY - tile*5), (950, GY - tile*4),
            (1800, GY - tile*5), (2500, GY - tile*4),
            (3300, GY - tile*5),
        ]
        for px, py in flyers:
            self.enemies.add(Enemy(px, py, "flyer", self.assets))

        # 狙击兵（4个，站在高平台）
        snipers = [
            (352, GY - tile*5),          # 区域1高层平台
            (1504, GY - tile*4),         # 区域3中层平台
            (2304, GY - tile*4),         # 区域5高路线
            (3584, GY - tile*4),         # 区域7掩体平台
        ]
        for px, py in snipers:
            self.enemies.add(Enemy(px, py - 70, "sniper", self.assets))

        # 重甲兵（3个，地面慢速巡逻）
        heavies = [
            (900, GY), (2450, GY), (3700, GY),
        ]
        for px, py in heavies:
            self.enemies.add(Enemy(px, py - 80, "heavy", self.assets))
    
    def _spawn_powerups(self):
        """生成道具 — 放在新平台的上方作为探索奖励"""
        GY = SCREEN_HEIGHT - TILE_SIZE * 2 - GROUND_OFFSET_Y
        tile = TILE_SIZE

        powerups = [
            (352, GY - tile*5 - 30, "spread"),     # 区域1高层平台
            (1024, GY - tile*5 - 30, "machine"),   # 区域2桥上最高平台
            (1664, GY - tile*6 - 30, "laser"),     # 区域3最高阶梯
            (2016, GY - tile*2 - 30, "health"),    # 区域4浮岛上
            (2464, GY - tile*5 - 30, "spread"),    # 区域5桥上最高平台
            (2912, GY - tile*7 - 30, "health"),    # 区域6顶层瞭望台
            (3584, GY - tile*4 - 30, "machine"),   # 区域7掩体平台
            (4064, GY - tile*5 - 30, "life"),      # 区域7高处掩体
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
        """绘制水域（使用预渲染 Surface + 轻量动画叠加）"""
        import time
        t = time.time()
        water_height = 80  # 1个人物高度

        for x_start, x_end, gy, surf in self._water_surfaces:
            sx = int(x_start - self.camera_x + ox)
            ex = int(x_end - self.camera_x + ox)
            if ex < -100 or sx > SCREEN_WIDTH + 100:
                continue
            sy = int(gy + oy)

            # === 水域下方深色填充（水底到屏幕底部） ===
            bottom_y = sy + water_height
            if bottom_y < SCREEN_HEIGHT:
                pygame.draw.rect(screen, (15, 20, 35),
                               (max(0, sx), bottom_y,
                                min(SCREEN_WIDTH, ex) - max(0, sx),
                                SCREEN_HEIGHT - bottom_y))

            # === 水体底色：blit 预渲染 Surface ===
            screen.blit(surf, (sx, sy))

            # === 水面线（水平亮线，微弱波动） ===
            for px in range(max(0, sx), min(SCREEN_WIDTH, ex), 4):
                wave = int(math.sin((px * 0.08 + t * 3)) * 1.5)
                pygame.draw.rect(screen, (80, 180, 255),
                               (px, sy + wave, 4, 3))

            # === 白色浪花泡沫（稀疏，水平） ===
            for px in range(max(0, sx), min(SCREEN_WIDTH, ex), 16):
                if (px // 16 + int(t * 2)) % 3 == 0:
                    pygame.draw.rect(screen, (200, 230, 255),
                                   (px, sy - 1, 8, 2))

            # === 河岸泥土边缘 ===
            for px in range(max(0, sx), min(SCREEN_WIDTH, ex), TILE_SIZE):
                pygame.draw.rect(screen, BROWN, (px - 2, sy - 6, TILE_SIZE + 4, 8))
                pygame.draw.rect(screen, DARK_GREEN, (px + 4, sy - 10, 6, 6))
                pygame.draw.rect(screen, (0, 130, 0), (px + 12, sy - 12, 5, 8))

            # === 水底石头 ===
            for px in range(max(0, sx), min(SCREEN_WIDTH, ex), 40):
                if (px // 40 + x_start // 100) % 3 != 0:
                    stone_y = sy + water_height - 10 - (px % 12)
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
        if boss and boss.health > 0:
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
                name_text = font.render("BOSS - 双头巨人守护者", True, WHITE)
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
