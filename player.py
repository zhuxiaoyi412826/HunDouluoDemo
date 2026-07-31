"""
魂斗罗风格游戏 - 玩家类
"""
import pygame
import math
from settings import *

class Player(pygame.sprite.Sprite):
    """玩家角色 - 支持移动、跳跃、趴下、鼠标瞄准射击、多武器"""
    
    def __init__(self, x, y, assets):
        super().__init__()
        self.assets = assets
        self.width = int(40 * SPRITE_SCALE)
        self.height = int(48 * SPRITE_SCALE)
        self.prone_width = int(50 * SPRITE_SCALE)
        self.prone_height = int(24 * SPRITE_SCALE)
        
        # 精灵和动画
        self.image = assets.get("player_stand")
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        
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
        
        # 射击
        self.shooting = False
        
        # 跳跃控制
        self._jump_held = False
        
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
        
        # 动画更新
        self._update_animation()
        
        # 边界检查
        self._check_bounds()
    
    def _handle_input(self, keys, bullets_group, camera_x):
        """处理键盘+鼠标输入"""
        prone = self.state == "prone"
        self.vel_x = 0
        moving = False
        
        # 趴下：按下S键（地面上）
        if keys[pygame.K_s] and self.on_ground and self.state != "prone":
            self.state = "prone"
            self.vel_y = 0
            # 切换到趴下hitbox
            old_bottom = self.rect.bottom
            old_centerx = self.rect.centerx
            self.image = self.assets.get("player_prone")
            self.rect = self.image.get_rect()
            self.rect.bottom = old_bottom
            self.rect.centerx = old_centerx
        # 松开S键则站起
        elif self.state == "prone" and not keys[pygame.K_s]:
            self.state = "stand"
            old_bottom = self.rect.bottom
            old_centerx = self.rect.centerx
            self.image = self.assets.get("player_stand")
            self.rect = self.image.get_rect()
            self.rect.bottom = old_bottom
            self.rect.centerx = old_centerx
        
        # 水平移动（趴下/水中时速度减半）
        base_speed = PLAYER_SPEED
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
        
        # 水中上下游泳
        if self.in_water:
            if keys[pygame.K_w] or keys[pygame.K_UP] or keys[pygame.K_SPACE]:
                self.vel_y = -WATER_SWIM_SPEED * 1.2
            elif keys[pygame.K_s] or keys[pygame.K_DOWN]:
                self.vel_y = WATER_SWIM_SPEED
        
        # 跳跃（趴下时不能跳，水中不能跳）
        if not prone and not self.in_water and (keys[pygame.K_w] or keys[pygame.K_UP] or keys[pygame.K_SPACE]) and self.on_ground:
            self.vel_y = PLAYER_JUMP
            self.on_ground = False
            self._jump_held = True
        # 可变跳跃高度：提前松键降低上升速度
        if self._jump_held and self.vel_y < JUMP_CUT_VELOCITY:
            if not (keys[pygame.K_w] or keys[pygame.K_UP] or keys[pygame.K_SPACE]):
                self.vel_y = JUMP_CUT_VELOCITY
                self._jump_held = False
        if self.on_ground:
            self._jump_held = False
        
        # ---- 鼠标瞄准优先 ----
        mx, my = self.mouse_world_pos
        player_cx = self.rect.centerx
        player_cy = self.rect.top + 12  # 枪口高度
        dx = mx - player_cx
        dy = my - player_cy
        if abs(dx) > 3 or abs(dy) > 3:
            self.aim_angle = math.degrees(math.atan2(dy, dx))
            if dx < 0:
                self.facing_right = False
            else:
                self.facing_right = True
        else:
            # 回退到键盘瞄准
            aim_h = 0
            aim_v = 0
            if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
                aim_h = 1
            elif keys[pygame.K_a] or keys[pygame.K_LEFT]:
                aim_h = -1
            if keys[pygame.K_w] or keys[pygame.K_UP]:
                aim_v = -1
            elif keys[pygame.K_s] or keys[pygame.K_DOWN]:
                aim_v = 1
            if aim_h == 0 and aim_v == 0:
                self.aim_angle = 0 if self.facing_right else 180
            else:
                self.aim_angle = math.degrees(math.atan2(aim_v, aim_h))
                if not self.facing_right and aim_h == 0:
                    self.aim_angle = 180
        
        # 武器切换
        if keys[pygame.K_1]:
            self.current_weapon = WEAPON_NORMAL
        if keys[pygame.K_2]:
            self.current_weapon = WEAPON_SPREAD
        if keys[pygame.K_3]:
            self.current_weapon = WEAPON_MACHINE
        if keys[pygame.K_4]:
            self.current_weapon = WEAPON_LASER
        
        # 射击：鼠标左键 或 J键
        self.shooting = self.mouse_left_down or keys[pygame.K_j]
        if self.shooting and self.weapon_cooldown <= 0 and self.state != "dead":
            self._shoot(bullets_group)
            config = WEAPON_CONFIG[self.current_weapon]
            self.weapon_cooldown = config["cooldown"]
        
        # 状态更新
        if not prone and self.state != "jump" and self.state != "fall" and self.state != "dead":
            if not self.on_ground:
                self.state = "jump" if self.vel_y < 0 else "fall"
            elif moving:
                self.state = "run"
            else:
                self.state = "stand"
        
        # 空中状态实时切换：上升→jump，下落→fall
        if not self.on_ground and not prone and self.state != "dead":
            self.state = "jump" if self.vel_y < 0 else "fall"
    
    def _shoot(self, bullets_group):
        """射击"""
        config = WEAPON_CONFIG[self.current_weapon]
        cx, cy = self.rect.centerx, self.rect.centery
        base_angle = math.radians(self.aim_angle)
        bullet_count = config["bullets_per_shot"]
        spread = math.radians(config["spread_angle"])
        
        for i in range(bullet_count):
            if bullet_count > 1:
                offset = (i - (bullet_count - 1) / 2) * spread
                angle = base_angle + offset
            else:
                angle = base_angle
            
            if self.facing_right:
                bx = cx + 20
            else:
                bx = cx - 20
            by = cy - 10
            
            bullet = Bullet(bx, by, angle, config["bullet_speed"],
                          config["damage"], self.current_weapon,
                          self.assets, is_player=True)
            bullets_group.add(bullet)
    
    def _update_physics(self, platforms):
        """更新物理 — 支持水域浮力"""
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
        
        # 水平移动
        self.rect.x += self.vel_x
        
        # 水平碰撞
        for plat in platforms:
            if self.rect.colliderect(plat.rect):
                if self.vel_x > 0:
                    self.rect.right = plat.rect.left
                elif self.vel_x < 0:
                    self.rect.left = plat.rect.right
        
        # 垂直移动
        self.rect.y += self.vel_y
        self.on_ground = False
        
        # 垂直碰撞
        for plat in platforms:
            if self.rect.colliderect(plat.rect):
                if self.vel_y > 0:
                    self.rect.bottom = plat.rect.top
                    self.on_ground = True
                    self.vel_y = 0
                elif self.vel_y < 0:
                    self.rect.top = plat.rect.bottom
                    self.vel_y = 0
    
    def _update_animation(self):
        """更新动画 — 4帧奔跑 / 待机呼吸 / 跳跃上升·下落区分"""
        # 状态切换时重置动画帧和计时器
        prev_state = getattr(self, "_prev_anim_state", None)
        if prev_state != self.state:
            self._prev_anim_state = self.state
            self.anim_timer = 0
            self.anim_frame = 0

        self.anim_timer += 1

        if self.state == "dead":
            self.image = self.assets.get("player_dead")

        elif self.state == "prone":
            self.image = self.assets.get("player_prone")

        elif self.state == "jump":
            # 上升：双腿收起
            self.image = self.assets.get("player_jump")

        elif self.state == "fall":
            # 下落：双腿伸展
            self.image = self.assets.get("player_fall")

        elif self.state == "run":
            # 4帧循环：run1(左前迈)→run2(过渡)→run3(右前迈)→run4(过渡)
            if self.anim_timer > 5:
                self.anim_timer = 0
                self.anim_frame = (self.anim_frame + 1) % 4
            run_frames = ["player_run1", "player_run2", "player_run3", "player_run4"]
            self.image = self.assets.get(run_frames[self.anim_frame])

        else:
            # 待机：静止1秒后开始呼吸动画（stand↔idle 交替）
            if self.anim_timer > 6:
                self.anim_timer = 0
                self.anim_frame = (self.anim_frame + 1) % 2
            idle_frames = ["player_stand", "player_idle"]
            self.image = self.assets.get(idle_frames[self.anim_frame])

        # 翻转
        if not self.facing_right:
            self.image = pygame.transform.flip(self.image, True, False)

        # 无敌闪烁：降低频率(每8帧)，用半透明代替完全透明
        if self.invincible_timer > 0 and self.invincible_timer % 8 < 4:
            self.image = self.image.copy()
            self.image.set_alpha(120)

        # 保持底部对齐：切换动画帧时图片高度可能不同，
        # 需要保持 rect.bottom 不变，让角色脚部始终贴地
        if self.on_ground:
            old_bottom = self.rect.bottom
            old_x = self.rect.x
            new_h = self.image.get_height()
            self.rect.h = new_h
            self.rect.bottom = old_bottom
            self.rect.x = old_x
    
    def _check_bounds(self):
        """边界检查 — 水中允许掉出底部更远（防止水域边界问题）"""
        if self.rect.left < 0:
            self.rect.left = 0
        bottom_limit = SCREEN_HEIGHT + 200 if self.in_water else SCREEN_HEIGHT
        if self.rect.bottom > bottom_limit:
            self.rect.bottom = bottom_limit
            self.on_ground = True
            self.vel_y = 0
        if self.rect.top < 0:
            self.rect.top = 0
            self.vel_y = 0
    
    def _check_in_water(self, water_regions):
        """检查玩家是否在水域中"""
        if water_regions is None:
            return False
        cy = self.rect.centery
        cx = self.rect.centerx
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
