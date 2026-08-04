"""
魂斗罗风格2D横版闯关射击游戏 - 主程序
"""
import os
os.environ['SDL_IME_SHOW_UI'] = '0'  # 禁用中文输入法弹窗，防止按键被拦截

import pygame
import sys
import random
import math
from settings import *
from assets import Assets
from player import Player
from entities import Enemy, Boss, PowerUp, spawn_explosion, Particle
from level import Level
from ui import UI


class KeyWrapper:
    """兼容pygame key tuple的包装器，内部使用事件驱动按键状态"""
    def __init__(self, checker):
        self._check = checker
    def __getitem__(self, key):
        return self._check(key)


class Game:
    """游戏主类"""
    
    def __init__(self):
        pygame.init()
        
        # 安全初始化音频
        try:
            pygame.mixer.init()
            self.audio_enabled = True
        except Exception:
            self.audio_enabled = False
            print("[WARNING] 音频初始化失败，游戏将在静音模式下运行")
        
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption(TITLE)
        self.clock = pygame.time.Clock()
        self.running = True
        
        # 键盘状态字典（事件驱动，避免中文输入法拦截按键输入）
        self.key_state = {}
        
        # 鼠标状态
        self.mouse_pos = (0, 0)
        self.mouse_pressed = (False, False, False)  # left, middle, right
        
        # 隐藏系统鼠标，改为自定义准星
        pygame.mouse.set_visible(False)
        
        # 素材
        self.assets = Assets(detail_level=1)
        
        # UI
        self.ui = UI(self.assets)
        
        # 游戏状态
        self.state = "start"  # start, char_select, playing, paused, game_over, level_complete
        self.score = 0
        self.level = None
        self.selected_char = CHAR_BILL  # 默认角色
        
        # 精灵组
        self.all_sprites = pygame.sprite.Group()
        self.player_bullets = pygame.sprite.Group()
        self.enemy_bullets = pygame.sprite.Group()
        self.particles = pygame.sprite.Group()
        
        # 玩家 + Boss
        self.player = None
        self.boss = None
        
        # 音效（简易）—— 仅在音频可用时生成
        self.sounds = {}
        if self.audio_enabled:
            try:
                self._init_sounds()
            except Exception:
                self.audio_enabled = False
        
        # 屏幕震动
        self.screen_shake_x = 0
        self.screen_shake_y = 0
        
        # 死亡过渡
        self.death_alpha = 0
        self.death_timer = 0
        
        # Boss战标记
        self.boss_spawned = False
        self.boss_defeated = False

        # ==== 商店与设置系统 ====
        self.shop_open = False
        self.shop_message = ""
        self.shop_msg_timer = 0
        self.settings_open = False
        self.settings = {
            "show_fps": False,
            "keep_screen": False,
            "detail_level": 1,
            "master_vol": 0.7,
            "ambient_vol": 0.5,
            "inf_gold": False,
            "inf_diamond": False,
            "inf_ammo": False,
            "god_mode": False,
        }
        # 鼠标单次点击位置（MOUSEBUTTONDOWN时记录，处理后清除）
        self.mouse_click_pos = None
    
    def _init_sounds(self):
        """初始化音效（使用pygame mixer Sound + 程序化波形）"""
        try:
            sample_rate = 22050
            # 射击声 — 短促高频
            self._make_sound("shoot", 880, 0.04, sample_rate, "square")
            # 击中声 — 中频
            self._make_sound("hit", 330, 0.06, sample_rate, "noise")
            # 爆炸声 — 低频长衰减
            self._make_sound("explosion", 80, 0.20, sample_rate, "noise")
            # 道具获取 — 上升音调
            self._make_sound("powerup", 523, 0.08, sample_rate, "sine")
            # 跳跃声
            self._make_sound("jump", 400, 0.05, sample_rate, "sine")
            # Boss受伤
            self._make_sound("boss_hit", 200, 0.10, sample_rate, "square")
            # 玩家死亡
            self._make_sound("death", 150, 0.30, sample_rate, "noise")
        except Exception:
            self.audio_enabled = False
    
    def _make_sound(self, name, freq, duration, sample_rate, wave_type="square"):
        """使用pygame.mixer.Sound创建程序化波形音效"""
        n_samples = int(sample_rate * duration)
        import struct
        buf = bytearray()
        for i in range(n_samples):
            t = i / sample_rate
            if wave_type == "sine":
                val = int(16000 * math.sin(2 * math.pi * freq * t))
            elif wave_type == "square":
                val = 16000 if math.sin(2 * math.pi * freq * t) > 0 else -16000
            elif wave_type == "noise":
                val = random.randint(-16000, 16000)
            else:
                val = int(16000 * math.sin(2 * math.pi * freq * t))
            # 指数衰减
            env = max(0, 1 - t / duration) ** 2
            val = int(val * env)
            # 16-bit signed, little-endian, 立体声
            buf.extend(struct.pack('<hh', val, val))
        
        snd = pygame.mixer.Sound(buffer(buf))
        snd.set_volume(0.3)
        self.sounds[name] = snd
    
    def play_sound(self, name):
        """播放音效"""
        if self.audio_enabled and name in self.sounds:
            try:
                self.sounds[name].play()
            except Exception:
                pass

    def _apply_detail_level(self):
        """检测精细度变更并重新生成素材"""
        target = self.settings.get("detail_level", 1)
        if target == self.assets.detail_level:
            return
        # 重新生成所有素材
        self.assets.regenerate(target)
        # 刷新所有实体的精灵引用
        self._refresh_all_sprites()

    def _refresh_all_sprites(self):
        """素材重生成后刷新所有实体的image引用"""
        if self.player:
            # 玩家每帧从assets.get()更新image，无需手动刷新
            pass
        if self.level:
            # 刷新平台
            for plat in self.level.platforms:
                ptype = getattr(plat, "plat_type", None)
                if ptype:
                    plat.image = self.assets.get(ptype)
            # 刷新敌人
            for enemy in self.level.enemies:
                img = self.assets.get(f"enemy_{enemy.enemy_type}")
                if img:
                    old_bottom = enemy.rect.bottom
                    old_centerx = enemy.rect.centerx
                    enemy.image = img
                    enemy.rect = img.get_rect()
                    enemy.rect.bottom = old_bottom
                    enemy.rect.centerx = old_centerx
        # 刷新Boss
        if self.boss and self.boss.health > 0:
            img = self.assets.get("boss")
            if img:
                old_bottom = self.boss.rect.bottom
                old_centerx = self.boss.rect.centerx
                self.boss.image = img
                self.boss.rect = img.get_rect()
                self.boss.rect.bottom = old_bottom
                self.boss.rect.centerx = old_centerx
    
    def _cap_bullets(self, group, max_count):
        """限制子弹数量，超过则删掉最旧的"""
        if len(group) > max_count:
            sprites = list(group.sprites())
            over = len(sprites) - max_count
            for s in sprites[:over]:
                s.kill()
    
    def _trigger_shake(self, intensity=None):
        """触发屏幕震动"""
        i = intensity if intensity is not None else SCREEN_SHAKE_INTENSITY
        self.screen_shake_x = random.uniform(-i, i)
        self.screen_shake_y = random.uniform(-i, i)
    
    def _new_game(self):
        """开始新游戏"""
        self.state = "playing"
        self.score = 0
        self.boss_spawned = False
        self.boss_defeated = False
        self.death_alpha = 0
        self.shop_open = False
        self.settings_open = False
        self.shop_message = ""
        
        # 创建关卡
        self.level = Level(self.assets)
        
        # 清空精灵组
        self.player_bullets.empty()
        self.enemy_bullets.empty()
        self.particles.empty()
        
        # 创建玩家（站在地面上）— 使用固定hitbox高度计算
        GY = SCREEN_HEIGHT - TILE_SIZE * 2 - GROUND_OFFSET_Y
        player_h = int(48 * SPRITE_SCALE)
        self.player = Player(100, GY - player_h, self.assets, char_type=self.selected_char)
        
        # Boss
        self.boss = None
    
    def run(self):
        """主游戏循环"""
        import traceback, os
        log_path = os.path.join(os.path.dirname(__file__), "error.log")
        while self.running:
            try:
                dt = self.clock.tick(FPS)
                
                self._handle_events()
                
                # 检测精细度变更并重新生成素材
                self._apply_detail_level()
                
                # 商店/设置开启时显示系统鼠标，否则隐藏用自定义准星
                pygame.mouse.set_visible(self.shop_open or self.settings_open)
                
                if self.state == "playing" and not self.shop_open and not self.settings_open:
                    self._update()
                
                # 商店消息计时器
                if self.shop_msg_timer > 0:
                    self.shop_msg_timer -= 1
                    if self.shop_msg_timer == 0:
                        self.shop_message = ""
                
                # 应用调试设置
                if self.player and self.state == "playing":
                    if self.settings.get("god_mode"):
                        self.player.invincible_timer = max(self.player.invincible_timer, 10)
                    if self.settings.get("inf_gold"):
                        self.player.gold = 99999
                    if self.settings.get("inf_diamond"):
                        self.player.diamonds = 9999
                    if self.settings.get("inf_ammo"):
                        self.player.weapon_cooldown = 0
                
                # 应用音量设置
                if self.audio_enabled:
                    vol = self.settings.get("master_vol", 0.7)
                    for snd in self.sounds.values():
                        snd.set_volume(vol * 0.3)
                
                # 亮屏设置
                try:
                    pygame.display.set_allow_screensaver(not self.settings.get("keep_screen", False))
                except Exception:
                    pass
                
                self._render()
            except Exception as e:
                with open(log_path, "w", encoding="utf-8") as f:
                    f.write(f"ERROR: {e}\n")
                    f.write(traceback.format_exc())
                print(f"[ERROR] 见 error.log: {e}")
                self.state = "start"
                self.level = None
                self.player = None
                self.boss = None
        
        pygame.quit()
        sys.exit()
    
    def _handle_events(self):
        """处理事件 — 同时维护自主键盘状态，避免中文输入法拦截"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            
            elif event.type == pygame.KEYDOWN:
                self.key_state[event.key] = True
                self._handle_keydown(event.key)
            
            elif event.type == pygame.KEYUP:
                self.key_state[event.key] = False
            
            elif event.type == pygame.MOUSEMOTION:
                self.mouse_pos = event.pos
            
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:
                    self.mouse_pressed = (True, self.mouse_pressed[1], self.mouse_pressed[2])
                    self.mouse_click_pos = event.pos
                elif event.button == 3:
                    self.mouse_pressed = (self.mouse_pressed[0], self.mouse_pressed[1], True)
            
            elif event.type == pygame.MOUSEBUTTONUP:
                if event.button == 1:
                    self.mouse_pressed = (False, self.mouse_pressed[1], self.mouse_pressed[2])
                elif event.button == 3:
                    self.mouse_pressed = (self.mouse_pressed[0], self.mouse_pressed[1], False)
    
    def is_key_pressed(self, key):
        """检查按键是否被按下（优先事件驱动，回退到pygame原始检测）"""
        if key in self.key_state:
            return self.key_state[key]
        return bool(pygame.key.get_pressed()[key])
    
    def _handle_keydown(self, key):
        """处理按键"""
        if self.state == "start":
            if key == pygame.K_RETURN:
                self.state = "char_select"
            elif key == pygame.K_ESCAPE:
                self.running = False

        elif self.state == "char_select":
            if key == pygame.K_LEFT or key == pygame.K_a:
                self.ui.char_select_idx = (self.ui.char_select_idx - 1) % len(CHARACTERS)
            elif key == pygame.K_RIGHT or key == pygame.K_d:
                self.ui.char_select_idx = (self.ui.char_select_idx + 1) % len(CHARACTERS)
            elif key == pygame.K_RETURN:
                self.selected_char = CHARACTERS[self.ui.char_select_idx]
                self._new_game()
            elif key == pygame.K_ESCAPE:
                self.state = "start"
        
        elif self.state == "playing":
            if key == pygame.K_p:
                self.state = "paused"
            elif key == pygame.K_b:
                self.shop_open = not self.shop_open
                self.settings_open = False
                self.shop_message = ""
            elif key == pygame.K_ESCAPE:
                if self.shop_open or self.settings_open:
                    self.shop_open = False
                    self.settings_open = False
                else:
                    self.state = "start"
        
        elif self.state == "paused":
            if key == pygame.K_p:
                self.state = "playing"
            elif key == pygame.K_ESCAPE:
                self.state = "start"
        
        elif self.state == "game_over":
            if key == pygame.K_RETURN:
                self._new_game()
            elif key == pygame.K_ESCAPE:
                self.running = False
        
        elif self.state == "level_complete":
            if key == pygame.K_RETURN:
                self._new_game()
            elif key == pygame.K_ESCAPE:
                self.running = False
    
    def _update(self):
        """更新游戏逻辑"""
        if self.player is None or self.level is None:
            return
        
        # 使用事件驱动的按键状态（避免中文输入法拦截）
        keys = KeyWrapper(self.is_key_pressed)
        
        # 死亡过渡
        if self.player.state == "dead":
            self.death_timer += 1
            if self.death_timer < 30:
                self.death_alpha = min(255, self.death_timer * 8)
            elif self.death_timer < 60:
                self.death_alpha = max(0, 255 - (self.death_timer - 30) * 8)
            else:
                if self.player.lives > 0:
                    GY = SCREEN_HEIGHT - TILE_SIZE * 2 - GROUND_OFFSET_Y
                    player_h = int(48 * SPRITE_SCALE)
                    self.player.respawn(100, GY - player_h)
                    self.death_timer = 0
                    self.death_alpha = 0
                else:
                    self.state = "game_over"
            return
        
        # 更新玩家 — 传递鼠标信息 + 水域
        self.player.update(keys, self.level.platforms, self.player_bullets,
                          self.level.camera_x, self.mouse_pos, self.mouse_pressed,
                          self.level.water_regions)
        
        # 子弹数量硬限制（防泄漏）
        self._cap_bullets(self.player_bullets, MAX_PLAYER_BULLETS)
        self._cap_bullets(self.enemy_bullets, MAX_ENEMY_BULLETS)
        
        # 更新子弹
        self.player_bullets.update()
        self.enemy_bullets.update()
        
        # 更新粒子
        self.particles.update()
        
        # 屏幕震动衰减
        self.screen_shake_x *= SCREEN_SHAKE_DECAY
        self.screen_shake_y *= SCREEN_SHAKE_DECAY
        if abs(self.screen_shake_x) < 0.3:
            self.screen_shake_x = 0
        if abs(self.screen_shake_y) < 0.3:
            self.screen_shake_y = 0
        
        # 更新敌人
        for enemy in self.level.enemies:
            enemy.update(self.player, self.level.platforms,
                        self.enemy_bullets, self.level.camera_x)
        
        # 更新道具
        for pu in self.level.powerups:
            pu.update()
        
        # 更新摄像机
        self.level.update_camera(self.player)
        
        # 更新Boss
        if self.boss and self.boss.health > 0:
            self.boss.update(self.player, self.level.platforms,
                           self.enemy_bullets, self.particles,
                           self.level.camera_x)
        
        # 碰撞检测
        self._check_collisions()
        
        # Boss生成检查
        self._check_boss_spawn()
        
        # 关卡完成检查 — Boss击败且到达终点
        if self.boss_defeated and self.player.hitbox.x > 4500:
            self.state = "level_complete"
        
        # 掉出地图
        if self.player.hitbox.top > SCREEN_HEIGHT + 50:
            self.player.health = 0
            self.player.die()
            self.death_timer = 0
    
    def _check_collisions(self):
        """碰撞检测"""
        if self.player.state == "dead":
            return
        
        # 玩家子弹 vs 敌人
        for bullet in self.player_bullets:
            # 子弹超出屏幕范围（考虑摄像机）
            bx = bullet.rect.x - self.level.camera_x
            if bx < -50 or bx > SCREEN_WIDTH + 50:
                bullet.kill()
                continue
            
            # 碰撞敌人
            hit_enemies = pygame.sprite.spritecollide(bullet, self.level.enemies, False)
            for enemy in hit_enemies:
                self.play_sound("hit")
                score = enemy.hit(bullet.damage)
                self.score += score
                spawn_explosion(enemy.rect.centerx, enemy.rect.centery, self.particles)
                if score > 0:  # 击杀
                    self.play_sound("explosion")
                    self._trigger_shake(6)
                bullet.kill()
                break
            
            if not bullet.alive():
                continue
            
            # 碰撞Boss
            if self.boss and self.boss.health > 0:
                if bullet.rect.colliderect(self.boss.rect):
                    self.play_sound("boss_hit")
                    score = self.boss.hit(bullet.damage)
                    self.score += score
                    spawn_explosion(bullet.rect.x, bullet.rect.y, self.particles)
                    bullet.kill()
                    if score > 0:
                        self.boss_defeated = True
                        self.score += BOSS_SCORE
                        self._trigger_shake(20)
                        # 大爆炸
                        for _ in range(30):
                            spawn_explosion(
                                self.boss.rect.centerx + random.randint(-50, 50),
                                self.boss.rect.centery + random.randint(-60, 60),
                                self.particles
                            )
                        self.play_sound("explosion")
                        self.boss = None  # Boss击败后清理引用
        
        # 敌人子弹 vs 玩家 — 使用hitbox（角色身体碰撞框）
        for bullet in self.enemy_bullets:
            bx = bullet.rect.x - self.level.camera_x
            if bx < -50 or bx > SCREEN_WIDTH + 50:
                bullet.kill()
                continue
            
            if bullet.rect.colliderect(self.player.hitbox):
                if self.player.invincible_timer <= 0:
                    self.player.hit(bullet.damage)
                    self.play_sound("hit")
                    self._trigger_shake(4)
                    spawn_explosion(self.player.hitbox.centerx, self.player.hitbox.centery, self.particles)
                    if self.player.state == "dead":
                        self.play_sound("death")
                        self._trigger_shake(12)
                        self.death_timer = 0
                bullet.kill()
        
        # 玩家 vs 敌人（接触伤害）— 使用hitbox
        if self.player.invincible_timer <= 0:
            hit_enemies = [e for e in self.level.enemies if self.player.hitbox.colliderect(e.rect)]
            if hit_enemies:
                self.player.hit(1)
                self.play_sound("hit")
                self._trigger_shake(4)
                spawn_explosion(self.player.hitbox.centerx, self.player.hitbox.centery, self.particles)
                if self.player.state == "dead":
                    self.play_sound("death")
                    self._trigger_shake(12)
        
        # 玩家 vs 道具 — 使用hitbox
        hit_powerups = [pu for pu in self.level.powerups if self.player.hitbox.colliderect(pu.rect)]
        for pu in hit_powerups:
            pu.kill()
            self.play_sound("powerup")
            if pu.powerup_type == "health":
                self.player.heal(2)
            elif pu.powerup_type == "life":
                self.player.lives += 1
            elif pu.powerup_type in WEAPON_CONFIG:
                self.player.give_weapon(pu.powerup_type)
            # 道具获取粒子
            for _ in range(8):
                spawn_explosion(pu.rect.centerx, pu.rect.centery, self.particles)
    
    def _check_boss_spawn(self):
        """检查是否需要生成Boss — 关卡末尾（最后1/4位置）"""
        if not self.boss_spawned and self.player.hitbox.x > 3600:  # 4800 * 3/4 = 3600
            self.boss_spawned = True
            GY = SCREEN_HEIGHT - TILE_SIZE * 2 - GROUND_OFFSET_Y
            boss_h = self.assets.get("boss").get_height()  # 使用实际精灵高度，防止悬浮
            self.boss = Boss(3800, GY - boss_h, self.assets)

    def _process_shop_click(self, click_pos, click_areas, nav_buttons):
        """处理商店界面的鼠标点击"""
        # 1. 检查购买按钮
        for area in click_areas:
            if self.ui._point_in_rect(click_pos, area["rect"]):
                if area["can_buy"]:
                    success, msg = self.player.shop_buy(area["item_id"])
                    self.shop_message = msg
                    self.shop_msg_timer = 120
                    self.play_sound("powerup" if success else "hit")
                else:
                    self.shop_message = "金币或钻石不足"
                    self.shop_msg_timer = 90
                return

        # 2. 检查导航按钮
        for rect, name in nav_buttons:
            if self.ui._point_in_rect(click_pos, rect):
                if name == "继续游戏":
                    self.shop_open = False
                    self.play_sound("powerup")
                elif name == "设置":
                    self.settings_open = True
                elif name == "重新开始":
                    self.shop_open = False
                    self.settings_open = False
                    self._new_game()
                elif name == "返回主菜单":
                    self.shop_open = False
                    self.settings_open = False
                    self.state = "start"
                    self.level = None
                    self.player = None
                return

    def _process_settings_click(self, click_pos, areas):
        """处理设置界面的鼠标点击"""
        # 1. 检查复选框
        for key, rect in areas["checkboxes"]:
            if self.ui._point_in_rect(click_pos, rect):
                self.settings[key] = not self.settings.get(key, False)
                self.play_sound("powerup")
                return

        # 2. 检查滑块（点击设置音量）
        for key, rect in areas["sliders"]:
            if self.ui._point_in_rect(click_pos, rect):
                ratio = (click_pos[0] - rect[0]) / max(1, rect[2])
                ratio = max(0.0, min(1.0, ratio))
                self.settings[key] = ratio
                return

        # 3. 检查循环选择器（精细度等）
        for key, rect in areas.get("cyclers", []):
            if self.ui._point_in_rect(click_pos, rect):
                # 点击左半边=上一个，右半边=下一个
                mid_x = rect[0] + rect[2] // 2
                go_next = click_pos[0] >= mid_x
                if key == "detail_level":
                    opts = DETAIL_LEVEL_OPTIONS
                    cur = self.settings.get("detail_level", 1)
                    cur_idx = 0
                    for i, o in enumerate(opts):
                        if o["value"] == cur:
                            cur_idx = i
                            break
                    if go_next:
                        new_idx = (cur_idx + 1) % len(opts)
                    else:
                        new_idx = (cur_idx - 1) % len(opts)
                    self.settings["detail_level"] = opts[new_idx]["value"]
                    self.play_sound("powerup")
                return

        # 4. 返回按钮
        if areas["back"] and self.ui._point_in_rect(click_pos, areas["back"]):
            self.settings_open = False
            self.play_sound("powerup")
            return
    
    def _render(self):
        """渲染画面"""
        self.screen.fill(DARK_SKY)
        
        if self.state == "start":
            self.ui.draw_start_screen(self.screen)

        elif self.state == "char_select":
            self.ui.draw_char_select_screen(self.screen)
        
        elif self.state in ("playing", "paused", "level_complete"):
            # 屏幕震动偏移
            shake_ox = int(self.screen_shake_x)
            shake_oy = int(self.screen_shake_y)
            
            # 绘制背景
            if self.level:
                self.level.draw_background(self.screen, shake_ox, shake_oy)
                self.level.draw_decorations(self.screen, shake_ox, shake_oy)
            
            # 绘制游戏对象
            if self.level and self.player:
                groups = (self.level.platforms, self.level.enemies,
                         self.level.powerups, self.player_bullets,
                         self.enemy_bullets, self.particles,
                         self.boss, self.player)
                self.level.draw(self.screen, groups, shake_ox, shake_oy)
            
            # 绘制HUD（不受震动影响）
            if self.player:
                self.ui.draw_hud(self.screen, self.player, self.score,
                               "第一关：丛林前线")
            
            # 绘制自定义准星（不受震动影响）
            mx, my = self.mouse_pos
            cx_size = 8
            pygame.draw.line(self.screen, RED, (mx - cx_size, my), (mx - 4, my), 2)
            pygame.draw.line(self.screen, RED, (mx + 4, my), (mx + cx_size, my), 2)
            pygame.draw.line(self.screen, RED, (mx, my - cx_size), (mx, my - 4), 2)
            pygame.draw.line(self.screen, RED, (mx, my + 4), (mx, my + cx_size), 2)
            pygame.draw.circle(self.screen, RED, (mx, my), 3, 1)
            
            # 暂停界面
            if self.state == "paused":
                self.ui.draw_pause_screen(self.screen)
            
            # 死亡过渡
            if self.death_alpha > 0 and self.player and self.player.state == "dead":
                self.ui.draw_death_transition(self.screen, self.death_alpha)
            
            # 通关界面
            if self.state == "level_complete":
                self.ui.draw_level_complete(self.screen, self.score)
            
            # ==== 商店界面（覆盖在游戏画面之上）====
            if self.shop_open and self.player and not self.settings_open:
                click_areas, nav_buttons = self.ui.draw_shop(
                    self.screen, self.player, self.mouse_pos, self.shop_message)
                if self.mouse_click_pos:
                    self._process_shop_click(self.mouse_click_pos, click_areas, nav_buttons)
                    self.mouse_click_pos = None

            # ==== 设置界面 ====
            elif self.settings_open:
                areas = self.ui.draw_settings_menu(self.screen, self.settings, self.mouse_pos)
                if self.mouse_click_pos:
                    self._process_settings_click(self.mouse_click_pos, areas)
                    self.mouse_click_pos = None

            # FPS显示（调试）
            if self.settings.get("show_fps") and self.state == "playing":
                fps = int(self.clock.get_fps())
                fps_text = self.ui.tiny_font.render(f"FPS: {fps}", True, GREEN)
                self.screen.blit(fps_text, (SCREEN_WIDTH - 80, SCREEN_HEIGHT - 20))
        
        elif self.state == "game_over":
            # 先绘制背景
            if self.level:
                self.level.draw_background(self.screen, 0, 0)
                self.level.draw_decorations(self.screen, 0, 0)
                groups = (self.level.platforms, self.level.enemies,
                         self.level.powerups, self.player_bullets,
                         self.enemy_bullets, self.particles,
                         self.boss, self.player)
                self.level.draw(self.screen, groups, 0, 0)
            self.ui.draw_game_over_screen(self.screen, self.score)
        
        pygame.display.flip()


def main():
    """入口函数"""
    game = Game()
    game.run()


if __name__ == "__main__":
    main()
