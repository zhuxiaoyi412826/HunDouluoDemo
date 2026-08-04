"""
魂斗罗风格游戏 - 玩家类
"""
import pygame
import math
from settings import *

class Player(pygame.sprite.Sprite):
    """玩家角色 - 支持移动、跳跃、趴下、鼠标瞄准射击、多武器"""
    
    def __init__(self, x, y, assets, char_type=CHAR_BILL):
        super().__init__()
        self.assets = assets
        self.char_type = char_type

        # hitbox固定尺寸（碰撞检测用，与精灵实际尺寸无关）
        self.width = int(40 * SPRITE_SCALE)
        self.height = int(48 * SPRITE_SCALE)
        self.prone_width = int(56 * SPRITE_SCALE)
        self.prone_height = int(22 * SPRITE_SCALE)

        # 精灵和动画
        if char_type == CHAR_BEAST:
            self.image = assets.get("beast_stand")
        else:
            self.image = assets.get("player_stand")
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y

        # 碰撞用矩形（角色身体，固定尺寸，不含枪管画布padding）
        self.hitbox = pygame.Rect(x, y, self.width, self.height)

        # 物理
        self.vel_x = 0
        self.vel_y = 0
        self.on_ground = False
        
        # 状态
        self.health = PLAYER_MAX_HEALTH
        self.lives = PLAYER_START_LIVES
        self.facing_right = True
        self.aim_angle = 0  # 瞄准角度（0=右, 90=上, -90=下）
        self.state = "stand"  # stand, run, jump, fall, prone, dead
        
        # 武器
        self.current_weapon = WEAPON_NORMAL
        self.weapon_cooldown = 0
        
        # 无敌
        self.invincible_timer = 0
        
        # 动画
        self.anim_timer = 0
        self.anim_frame = 0
        self.idle_timer = 0  # 待机计时器（用于延迟呼吸动画启动）
        self.jump_spin_angle = 0  # 跳跃旋转角度

        # 旋转球精灵（跳跃时蜷缩成球，看不到四肢）
        self._ball_sprite = self._create_ball_sprite()
        
        # 射击
        self.shooting = False
        self._shoot_key_prev = False  # 射击键上一帧状态（边沿触发）
        
        # 跳跃控制
        self._jump_held = False
        self._jump_key_prev = False  # 上一帧跳跃键状态（用于二连跳边沿检测）
        self.jump_count = 0  # 当前跳跃次数（0=地面, 1=一跳, 2=二跳）

        # 方向射击键状态
        self._dir_key_prev = {}
        self._prev_mx = 0
        self._prev_my = 0
        
        # 鼠标
        self.mouse_world_pos = (0, 0)
        self.mouse_left_down = False
        
        # 水域状态
        self.in_water = False
        
        # ==== 商店货币与升级 ====
        self.gold = START_GOLD
        self.diamonds = START_DIAMONDS
        self.max_health = PLAYER_MAX_HEALTH
        self.speed_mult = 1.0
        self.damage_mult = 1.0
        self.owned_weapons = {WEAPON_NORMAL}  # 已拥有的武器
        self.shop_message = ""
        self.shop_msg_timer = 0
    
    def _create_ball_sprite(self):
        """创建旋转球精灵（跳跃蜷缩成球时使用，完全看不到四肢）"""
        size = 30
        surf = pygame.Surface((size, size), pygame.SRCALPHA)
        cx, cy = size // 2, size // 2
        r = size // 2 - 1
        # 外圈深色（军绿）
        pygame.draw.circle(surf, (30, 60, 30), (cx, cy), r)
        # 主体绿色
        pygame.draw.circle(surf, (50, 100, 50), (cx, cy), r - 2)
        # 腰带条纹（棕色横条，用于显示旋转方向）
        pygame.draw.rect(surf, (90, 60, 30), (cx - r, cy - 2, r * 2, 4))
        # 高光（左上角，增加立体感）
        pygame.draw.circle(surf, (100, 160, 100), (cx - 4, cy - 5), 3)
        pygame.draw.circle(surf, (140, 200, 140), (cx - 5, cy - 6), 1)
        # 外轮廓
        pygame.draw.circle(surf, (20, 40, 20), (cx, cy), r, 1)
        # 极致精细度：球体增加细节
        if hasattr(self, 'assets') and self.assets and self.assets.detail_level >= 4:
            # 能量纹路（十字线）
            pygame.draw.line(surf, (0, 180, 200), (cx - r + 2, cy), (cx + r - 2, cy), 1)
            pygame.draw.line(surf, (0, 180, 200), (cx, cy - r + 2), (cx, cy + r - 2), 1)
            # 装备扣点
            pygame.draw.circle(surf, (70, 50, 30), (cx + r - 4, cy + 3), 2)
            pygame.draw.circle(surf, (100, 70, 40), (cx + r - 4, cy + 3), 1)
            # 腰带金属扣
            pygame.draw.rect(surf, (180, 150, 50), (cx - 1, cy - 2, 2, 4))
            pygame.draw.rect(surf, (220, 180, 70), (cx - 1, cy - 2, 1, 1))
            # 额外高光点
            pygame.draw.circle(surf, (180, 230, 180), (cx - 6, cy - 7), 1)
        return surf

    def update(self, keys, platforms, bullets_group, camera_x, mouse_screen_pos=None, mouse_pressed=(0,0,0), water_regions=None):
        """更新玩家状态"""
        if self.state == "dead":
            return
        
        # 存储鼠标信息
        if mouse_screen_pos:
            self.mouse_world_pos = (mouse_screen_pos[0] + camera_x, mouse_screen_pos[1])
        self.mouse_left_down = mouse_pressed[0]
        
        # 检查是否在水中
        self.in_water = self._check_in_water(water_regions)
        
        # 无敌计时器
        if self.invincible_timer > 0:
            self.invincible_timer -= 1
        
        # 武器冷却
        if self.weapon_cooldown > 0:
            self.weapon_cooldown -= 1
        
        # 输入处理
        self._handle_input(keys, bullets_group, camera_x)
        
        # 物理更新
        self._update_physics(platforms)
        
        # 检测实际是否移动了（碰墙时vel_x被归零但按键仍在）
        self._actually_moving = abs(self.vel_x) > 0.1 and self.on_ground
        
        # 动画更新
        self._update_animation()
        
        # 边界检查
        self._check_bounds()
    
    def _handle_input(self, keys, bullets_group, camera_x):
        """处理键盘+鼠标输入"""
        prone = self.state == "prone"
        self.vel_x = 0
        moving = False
        
        # 趴下：按下S键（地面上）— 使用hitbox保持位置
        if keys[pygame.K_s] and self.on_ground and self.state != "prone":
            self.state = "prone"
            self.vel_y = 0
            # 切换到趴下hitbox（保持脚底位置和水平中心）
            old_bottom = self.hitbox.bottom
            old_centerx = self.hitbox.centerx
            self.hitbox = pygame.Rect(0, 0, self.prone_width, self.prone_height)
            self.hitbox.bottom = old_bottom
            self.hitbox.centerx = old_centerx
        # 松开S键则站起
        elif self.state == "prone" and not keys[pygame.K_s]:
            self.state = "stand"
            old_bottom = self.hitbox.bottom
            old_centerx = self.hitbox.centerx
            self.hitbox = pygame.Rect(0, 0, self.width, self.height)
            self.hitbox.bottom = old_bottom
            self.hitbox.centerx = old_centerx
        
        # 水平移动（趴下/水中时速度减半）
        base_speed = PLAYER_SPEED * self.speed_mult
        if prone:
            base_speed *= 0.5
        elif self.in_water:
            base_speed = WATER_SWIM_SPEED
        
        if keys[pygame.K_a] or keys[pygame.K_LEFT]:
            self.vel_x = -base_speed
            self.facing_right = False
            moving = True
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            self.vel_x = base_speed
            self.facing_right = True
            moving = True
        
        # 水中上下游泳（W已改为向上开火，用空格/上键游泳）
        if self.in_water:
            if keys[pygame.K_UP] or keys[pygame.K_SPACE]:
                self.vel_y = -WATER_SWIM_SPEED * 1.2
            elif keys[pygame.K_s] or keys[pygame.K_DOWN]:
                self.vel_y = WATER_SWIM_SPEED
        
        # 跳跃（趴下时不能跳，水中不能跳）— 只有空格键，支持二连跳
        jump_key = keys[pygame.K_SPACE]
        jump_pressed = jump_key and not self._jump_key_prev  # 边沿触发
        self._jump_key_prev = jump_key

        if not prone and not self.in_water and jump_pressed:
            if self.on_ground:
                # 第一跳
                self.vel_y = PLAYER_JUMP
                self.on_ground = False
                self._jump_held = True
                self.jump_count = 1
            elif self.jump_count < 2:
                # 二连跳（空中再跳一次）
                self.vel_y = PLAYER_JUMP * 0.85  # 二连跳力度略低于第一跳
                self._jump_held = True
                self.jump_count = 2

        # 可变跳跃高度：提前松键降低上升速度
        if self._jump_held and self.vel_y < JUMP_CUT_VELOCITY:
            if not jump_key:
                self.vel_y = JUMP_CUT_VELOCITY
                self._jump_held = False
        if self.on_ground:
            self._jump_held = False
            self.jump_count = 0  # 落地重置跳跃次数
        
        # ---- 瞄准方向 ----
        # 鼠标移动时更新瞄准角度（不改变朝向）；方向键按住时覆盖瞄准角度
        mx, my = self.mouse_world_pos
        player_cx = self.hitbox.centerx
        player_cy = self.hitbox.top + 12  # 枪口高度
        dx = mx - player_cx
        dy = my - player_cy

        # 检测鼠标是否移动
        mouse_moved = abs(mx - self._prev_mx) > 2 or abs(my - self._prev_my) > 2
        self._prev_mx = mx
        self._prev_my = my

        # 方向射击键（Q/W/E/Z/C）— 按住时设置瞄准角度，按下瞬间触发射击
        # 角度：0=右, -90=上, 90=下, 180=左（pygame屏幕坐标系）
        dir_keys = {
            pygame.K_q: (-135, False),   # 左上45°
            pygame.K_w: (-90, None),     # 正上方
            pygame.K_e: (-45, True),     # 右上45°
            pygame.K_z: (135, False),    # 左下45°
            pygame.K_c: (45, True),      # 右下45°
        }
        dir_fired = False
        dir_aim_active = False
        for k, (angle, face_right) in dir_keys.items():
            pressed = bool(keys[k])
            prev = self._dir_key_prev.get(k, False)
            if pressed:
                # 按住时持续设置瞄准角度（第一个按住的方向键优先）
                if not dir_aim_active:
                    self.aim_angle = angle
                    if face_right is not None:
                        self.facing_right = face_right
                    dir_aim_active = True
                # 边沿触发开火
                if not prev:
                    dir_fired = True
            self._dir_key_prev[k] = pressed

        # 鼠标移动时更新瞄准角度（方向键未按住时才跟随鼠标）
        if not dir_aim_active and mouse_moved and (abs(dx) > 3 or abs(dy) > 3):
            self.aim_angle = math.degrees(math.atan2(dy, dx))

        # 武器切换
        if keys[pygame.K_1]:
            self.current_weapon = WEAPON_NORMAL
        if keys[pygame.K_2]:
            self.current_weapon = WEAPON_SPREAD
        if keys[pygame.K_3]:
            self.current_weapon = WEAPON_MACHINE
        if keys[pygame.K_4]:
            self.current_weapon = WEAPON_LASER

        # 射击：鼠标左键 或 J键 或 方向键 — 边沿触发（按一次射一发）
        # 鼠标左键只开火，不改变人物朝向
        shoot_key = self.mouse_left_down or keys[pygame.K_j]
        shoot_pressed = (shoot_key and not self._shoot_key_prev) or dir_fired
        self._shoot_key_prev = shoot_key
        self.shooting = shoot_pressed

        if shoot_pressed and self.weapon_cooldown <= 0 and self.state != "dead":
            self._shoot(bullets_group)
            config = WEAPON_CONFIG[self.current_weapon]
            self.weapon_cooldown = config["cooldown"]
        
        # 状态更新 — 每帧根据当前物理状态重新判定
        # 注意：碰墙时vel_x=0，moving=True但实际没动，用_actually_moving修正
        # 注意：如果当前已是prone状态（刚按S触发），不要覆盖
        if self.state not in ("prone", "dead"):
            if not self.on_ground:
                self.state = "jump" if self.vel_y < 0 else "fall"
            elif moving and self.vel_x != 0:
                self.state = "run"
            else:
                self.state = "stand"
    
    def _shoot(self, bullets_group):
        """射击"""
        config = WEAPON_CONFIG[self.current_weapon]
        cx, cy = self.hitbox.centerx, self.hitbox.centery
        base_angle = math.radians(self.aim_angle)
        bullet_count = config["bullets_per_shot"]
        spread = math.radians(config["spread_angle"])
        
        for i in range(bullet_count):
            if bullet_count > 1:
                offset = (i - (bullet_count - 1) / 2) * spread
                angle = base_angle + offset
            else:
                angle = base_angle
            
            # 子弹从枪口位置射出（手臂22 + 枪管14 = 36像素偏移）
            muzzle_offset = 36
            bx = cx + int(math.cos(angle) * muzzle_offset)
            by = cy + int(math.sin(angle) * muzzle_offset)
            
            bullet = Bullet(bx, by, angle, config["bullet_speed"],
                          config["damage"], self.current_weapon,
                          self.assets, is_player=True)
            bullets_group.add(bullet)
    
    def _update_physics(self, platforms):
        """更新物理 — 使用hitbox进行碰撞检测（不含枪管画布padding）"""
        if self.in_water:
            # 水中物理
            self.vel_y += WATER_GRAVITY
            if self.vel_y > WATER_MAX_FALL:
                self.vel_y = WATER_MAX_FALL
            # 自动浮力
            self.vel_y += WATER_BUOYANCY * 0.1
            if self.vel_y < -WATER_MAX_FALL:
                self.vel_y = -WATER_MAX_FALL
        else:
            self.vel_y += GRAVITY
            if self.vel_y > MAX_FALL_SPEED:
                self.vel_y = MAX_FALL_SPEED
        
        # 水平移动 — 使用hitbox（角色身体碰撞框，不含枪管padding）
        self.hitbox.x += self.vel_x
        
        # 水平碰撞
        for plat in platforms:
            if self.hitbox.colliderect(plat.rect):
                if self.vel_x > 0:
                    self.hitbox.right = plat.rect.left
                    self.vel_x = 0  # 碰墙后归零速度
                elif self.vel_x < 0:
                    self.hitbox.left = plat.rect.right
                    self.vel_x = 0  # 碰墙后归零速度
        
        # 垂直移动
        self.hitbox.y += self.vel_y
        self.on_ground = False
        
        # 垂直碰撞
        for plat in platforms:
            if self.hitbox.colliderect(plat.rect):
                if self.vel_y > 0:
                    self.hitbox.bottom = plat.rect.top
                    self.on_ground = True
                    self.vel_y = 0
                elif self.vel_y < 0:
                    self.hitbox.top = plat.rect.bottom
                    self.vel_y = 0
    
    def _update_animation(self):
        """更新动画 — 4帧奔跑 / 待机呼吸 / 跳跃上升·下落区分"""
        # 只在进入根本不同的状态时重置动画帧
        prev_state = getattr(self, "_prev_anim_state", None)
        ground_states = {"stand", "run"}
        if prev_state != self.state:
            if prev_state is None or prev_state not in ground_states or self.state not in ground_states:
                self.anim_timer = 0
                self.anim_frame = 0
            self._prev_anim_state = self.state

        self.anim_timer += 1

        # === Beast角色使用精灵图集帧 ===
        if self.char_type == CHAR_BEAST:
            self._update_beast_animation()
            return

        if self.state == "dead":
            self.image = self.assets.get("player_dead")

        elif self.state == "prone":
            if self.anim_timer > 8:
                self.anim_timer = 0
                self.anim_frame = (self.anim_frame + 1) % 2
            prone_frames = ["player_prone", "player_prone2"]
            self.image = self.assets.get(prone_frames[self.anim_frame % 2])

        elif self.state == "jump":
            self.jump_spin_angle = (self.jump_spin_angle - 20) % 360
            self.image = pygame.transform.rotate(self._ball_sprite, self.jump_spin_angle)

        elif self.state == "fall":
            self.jump_spin_angle = (self.jump_spin_angle - 12) % 360
            self.image = pygame.transform.rotate(self._ball_sprite, self.jump_spin_angle)

        elif self.state == "run":
            if self.anim_timer > 5:
                self.anim_timer = 0
                self.anim_frame = (self.anim_frame + 1) % 4
            run_frames = ["player_run1", "player_run2", "player_run3", "player_run4"]
            self.image = self.assets.get(run_frames[self.anim_frame % 4])

        else:
            if self.anim_timer > 6:
                self.anim_timer = 0
                self.anim_frame = (self.anim_frame + 1) % 2
            idle_frames = ["player_stand", "player_idle"]
            self.image = self.assets.get(idle_frames[self.anim_frame % 2])

        # 翻转（在旋转之前应用，旋转后的图像不需要再翻转）
        if not self.facing_right and self.state not in ("jump", "fall"):
            self.image = pygame.transform.flip(self.image, True, False)

        # 枪口方向指示器：从角色手臂（肩部）位置绘制旋转枪管+手臂
        # 仅在地面站立/奔跑/趴下状态显示（跳跃/下落为球形态不显示）
        # 关键：创建更大的画布防止枪管被裁剪
        if self.state in ("stand", "run", "prone"):
            orig_w = self.image.get_width()
            orig_h = self.image.get_height()
            # 手臂+枪管总长，加上余量作为画布扩展
            total_len = 36  # arm_len(22) + gun_len(14)
            pad = total_len + 8
            canvas_w = orig_w + pad * 2
            canvas_h = orig_h + pad * 2
            canvas = pygame.Surface((canvas_w, canvas_h), pygame.SRCALPHA)
            # 将原精灵居中blit到画布上
            canvas.blit(self.image, (pad, pad))

            # 在画布坐标系中计算肩部位置（原精灵坐标 + pad偏移）
            rad = math.radians(self.aim_angle)
            if self.state == "prone":
                gx = int(orig_w * 0.55) + pad
                gy = orig_h // 2 + pad
            else:
                if self.facing_right:
                    gx = orig_w // 2 + 6 + pad
                else:
                    gx = orig_w // 2 - 6 + pad
                gy = orig_h // 2 - 8 + pad

            arm_len = 22
            gun_len = 14  # 枪管长度14px

            # 手臂末端（手的位置）
            hand_x = gx + int(math.cos(rad) * arm_len)
            hand_y = gy + int(math.sin(rad) * arm_len)
            # 枪口位置
            muzzle_x = gx + int(math.cos(rad) * (arm_len + gun_len))
            muzzle_y = gy + int(math.sin(rad) * (arm_len + gun_len))

            # 衣服颜色手臂（从肩部到手）— ×0.75
            shirt_col = (30, 80, 200)
            shirt_hi = (60, 120, 230)
            pygame.draw.line(canvas, shirt_col, (gx, gy), (hand_x, hand_y), 9)
            pygame.draw.line(canvas, shirt_hi, (gx, gy), (hand_x, hand_y), 4)
            # 手（皮肤色）— ×0.75
            pygame.draw.circle(canvas, (255, 200, 150), (hand_x, hand_y), 5)

            # 枪管（从手到枪口）— ×0.75
            gun_body = (45, 47, 53)
            gun_hi = (80, 82, 90)
            pygame.draw.line(canvas, gun_body, (hand_x, hand_y), (muzzle_x, muzzle_y), 5)
            pygame.draw.line(canvas, gun_hi, (hand_x, hand_y), (muzzle_x, muzzle_y), 2)
            # 枪口 — ×0.75
            pygame.draw.circle(canvas, (20, 22, 28), (muzzle_x, muzzle_y), 4)
            # 青色能量条（枪管中段）— ×0.75
            mid_x = (hand_x + muzzle_x) // 2
            mid_y = (hand_y + muzzle_y) // 2
            pygame.draw.circle(canvas, (0, 200, 220), (mid_x, mid_y), 3)

            # 极致精细度：手臂护甲 + 枪身细节 + 枪口火光
            if self.assets and self.assets.detail_level >= 4:
                # 手臂护甲环（肘部）
                elbow_x = gx + int(math.cos(rad) * (arm_len * 0.5))
                elbow_y = gy + int(math.sin(rad) * (arm_len * 0.5))
                pygame.draw.circle(canvas, (50, 50, 60), (elbow_x, elbow_y), 4)
                pygame.draw.circle(canvas, (80, 80, 90), (elbow_x, elbow_y), 3)
                # 手指细节
                pygame.draw.circle(canvas, (220, 170, 120), (hand_x, hand_y), 3)
                # 枪身准星
                sight_x = gx + int(math.cos(rad) * (arm_len + gun_len * 0.5))
                sight_y = gy + int(math.sin(rad) * (arm_len + gun_len * 0.5))
                pygame.draw.circle(canvas, (200, 180, 0), (sight_x, sight_y), 2)
                # 枪口火光（动态效果）
                pygame.draw.circle(canvas, (255, 200, 0), (muzzle_x, muzzle_y), 2)
                pygame.draw.circle(canvas, (255, 100, 0), (muzzle_x, muzzle_y), 1)
                # 能量条发光
                pygame.draw.circle(canvas, (100, 255, 255), (mid_x, mid_y), 4, 1)

            self.image = canvas

        # 无敌闪烁：降低频率(每8帧)，用半透明代替完全透明
        if self.invincible_timer > 0 and self.invincible_timer % 8 < 4:
            self.image = self.image.copy()
            self.image.set_alpha(120)

        # 从hitbox同步渲染rect位置（hitbox是角色身体碰撞框，rect是渲染框）
        # 有枪管画布时rect比hitbox大，需要偏移使角色身体对齐hitbox
        # 无枪管画布时（跳跃/下落球形态）rect与hitbox中心对齐
        gun_pad = 44 if self.state in ("stand", "run", "prone") else 0
        if self.on_ground:
            self.jump_spin_angle = 0  # 落地重置旋转角度

        img_w, img_h = self.image.get_size()
        self.rect = pygame.Rect(0, 0, img_w, img_h)
        if gun_pad:
            # 枪管画布模式：rect底部 = hitbox底部 + padding（画布底部有padding空白）
            self.rect.centerx = self.hitbox.centerx
            self.rect.bottom = self.hitbox.bottom + gun_pad
        else:
            # 球形态模式：中心对齐
            self.rect.centerx = self.hitbox.centerx
            self.rect.centery = self.hitbox.centery

    def _update_beast_animation(self):
        """Beast角色动画 — 使用精灵图集帧"""
        if self.state == "dead":
            self.image = self.assets.get("beast_dead")

        elif self.state == "prone":
            self.image = self.assets.get("beast_prone")

        elif self.state == "jump":
            self.image = self.assets.get("beast_jump")
            # 微旋转效果
            self.jump_spin_angle = (self.jump_spin_angle - 10) % 360
            self.image = pygame.transform.rotate(self.image, self.jump_spin_angle)

        elif self.state == "fall":
            self.image = self.assets.get("beast_fall")

        elif self.state == "run":
            if self.anim_timer > 6:
                self.anim_timer = 0
                self.anim_frame = (self.anim_frame + 1) % 4
            run_frames = ["beast_run1", "beast_run2", "beast_run3", "beast_run4"]
            self.image = self.assets.get(run_frames[self.anim_frame % 4])

        else:
            if self.anim_timer > 8:
                self.anim_timer = 0
                self.anim_frame = (self.anim_frame + 1) % 2
            idle_frames = ["beast_stand", "beast_idle"]
            self.image = self.assets.get(idle_frames[self.anim_frame % 2])

        # 翻转
        if not self.facing_right and self.state not in ("jump", "fall"):
            self.image = pygame.transform.flip(self.image, True, False)

        # 无敌闪烁
        if self.invincible_timer > 0 and self.invincible_timer % 8 < 4:
            self.image = self.image.copy()
            self.image.set_alpha(120)

        # 同步渲染rect（Beast不使用枪管画布，直接对齐hitbox底部）
        if self.on_ground:
            self.jump_spin_angle = 0

        img_w, img_h = self.image.get_size()
        self.rect = pygame.Rect(0, 0, img_w, img_h)
        self.rect.centerx = self.hitbox.centerx
        self.rect.bottom = self.hitbox.bottom

    def _check_bounds(self):
        """边界检查 — 使用hitbox进行边界判定"""
        if self.hitbox.left < 0:
            self.hitbox.left = 0
        bottom_limit = SCREEN_HEIGHT + 200 if self.in_water else SCREEN_HEIGHT
        if self.hitbox.bottom > bottom_limit:
            self.hitbox.bottom = bottom_limit
            self.on_ground = True
            self.vel_y = 0
        if self.hitbox.top < 0:
            self.hitbox.top = 0
            self.vel_y = 0
        
        # 边界修正后重新同步渲染rect（hitbox可能被边界限制移动）
        gun_pad = 44 if self.state in ("stand", "run", "prone") else 0
        if gun_pad:
            self.rect.centerx = self.hitbox.centerx
            self.rect.bottom = self.hitbox.bottom + gun_pad
        else:
            self.rect.centerx = self.hitbox.centerx
            self.rect.centery = self.hitbox.centery
    
    def _check_in_water(self, water_regions):
        """检查玩家是否在水域中 — 使用hitbox"""
        if water_regions is None:
            return False
        cy = self.hitbox.centery
        cx = self.hitbox.centerx
        for x_start, x_end, gy in water_regions:
            if x_start < cx < x_end and cy > gy - 10:
                return True
        return False
    
    def hit(self, damage=1):
        """受到伤害"""
        if self.invincible_timer > 0 or self.state == "dead":
            return False
        
        self.health -= damage
        self.invincible_timer = PLAYER_INVINCIBLE_TIME
        
        if self.health <= 0:
            self.die()
            return True
        return False
    
    def die(self):
        """玩家死亡"""
        self.state = "dead"
        self.lives -= 1
    
    def respawn(self, x, y):
        """重生"""
        self.state = "stand"
        self.health = self.max_health
        self.rect.x = x
        self.rect.y = y
        self.hitbox = pygame.Rect(x, y, self.width, self.height)
        self.vel_x = 0
        self.vel_y = 0
        self.invincible_timer = PLAYER_INVINCIBLE_TIME
        self.current_weapon = WEAPON_NORMAL
    
    def heal(self, amount=1):
        """恢复生命"""
        self.health = min(self.health + amount, self.max_health)
    
    def give_weapon(self, weapon_type):
        """获得武器"""
        if weapon_type in WEAPON_CONFIG:
            self.current_weapon = weapon_type
            self.owned_weapons.add(weapon_type)

    def shop_buy(self, item_id):
        """商店购买 — 返回 (成功?, 消息)"""
        from settings import SHOP_ITEMS
        item = None
        for it in SHOP_ITEMS:
            if it["id"] == item_id:
                item = it
                break
        if not item:
            return False, "无效商品"

        gold_cost = item["gold"]
        dia_cost = item["diamond"]

        if self.gold < gold_cost:
            return False, "金币不足"
        if self.diamonds < dia_cost:
            return False, "钻石不足"

        # 执行购买效果
        iid = item["id"]
        if iid == "ammo":
            self.current_weapon = WEAPON_MACHINE
            self.owned_weapons.add(WEAPON_MACHINE)
        elif iid == "medkit":
            if self.health >= self.max_health:
                return False, "生命已满"
            self.health = min(self.health + 3, self.max_health)
        elif iid == "food":
            if self.health >= self.max_health:
                return False, "生命已满"
            self.health = min(self.health + 1, self.max_health)
        elif iid == "water":
            if self.health >= self.max_health:
                return False, "生命已满"
            self.health = min(self.health + 1, self.max_health)
        elif iid == "maxhp":
            self.max_health += 2
            self.health = self.max_health
        elif iid == "speed":
            self.speed_mult += 0.15
        elif iid == "damage":
            self.damage_mult += 0.30
        elif iid == "smg":
            if WEAPON_MACHINE in self.owned_weapons:
                return False, "已拥有机关枪"
            self.current_weapon = WEAPON_MACHINE
            self.owned_weapons.add(WEAPON_MACHINE)
        elif iid == "laser_buy":
            if WEAPON_LASER in self.owned_weapons:
                return False, "已拥有激光枪"
            self.current_weapon = WEAPON_LASER
            self.owned_weapons.add(WEAPON_LASER)
        elif iid == "life_buy":
            self.lives += 1

        self.gold -= gold_cost
        self.diamonds -= dia_cost
        return True, f"购买成功: {item['name']}"


class Bullet(pygame.sprite.Sprite):
    """子弹类 — 使用生命周期 + 世界坐标边界检查"""
    
    def __init__(self, x, y, angle, speed, damage, weapon_type, assets, is_player=True):
        super().__init__()
        self.assets = assets
        self.damage = damage
        self.is_player = is_player
        self.weapon_type = weapon_type
        self.life = BULLET_MAX_LIFE  # 自动超时销毁
        
        # 选择贴图
        if is_player:
            if weapon_type == WEAPON_LASER:
                self.image = assets.get("bullet_laser")
            else:
                self.image = assets.get("bullet_player")
        else:
            if damage >= 2:
                self.image = assets.get("bullet_boss")
            else:
                self.image = assets.get("bullet_enemy")
        
        self.rect = self.image.get_rect()
        self.rect.centerx = x
        self.rect.centery = y
        
        self.vel_x = math.cos(angle) * speed
        self.vel_y = math.sin(angle) * speed
        
        # 旋转子弹贴图
        if angle != 0:
            deg = -math.degrees(angle)
            self.image = pygame.transform.rotate(self.image, deg)
    
    def update(self):
        """更新子弹位置 — 仅用生命周期限制，精确清理由主循环负责"""
        self.life -= 1
        if self.life <= 0:
            self.kill()
            return
        
        self.rect.x += self.vel_x
        self.rect.y += self.vel_y
