"""
魂斗罗风格游戏 - 敌人和Boss系统
"""
import pygame
import math
import random
from settings import *
from player import Bullet

class Enemy(pygame.sprite.Sprite):
    """基础敌人类"""
    
    def __init__(self, x, y, enemy_type, assets):
        super().__init__()
        self.assets = assets
        self.enemy_type = enemy_type
        config = ENEMY_TYPES[enemy_type]
        
        self.health = config["health"]
        self.max_health = self.health
        self.speed = config["speed"]
        self.score_value = config["score"]
        
        # 精灵
        self.image = assets.get(f"enemy_{enemy_type}")
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        
        # 行为
        self.vel_x = -self.speed if enemy_type != "turret" else 0
        self.vel_y = 0
        self.on_ground = False
        self.facing_right = False
        
        # 射击
        self.shoot_cooldown = random.randint(30, 120)
        self.shoot_timer = random.randint(0, 60)
        
        # 特殊行为
        self.fly_timer = random.random() * 6.28
        self.fly_base_y = y
    
    def update(self, player, platforms, enemy_bullets_group, camera_x):
        """更新敌人AI"""
        # 检查是否在屏幕内
        if self.rect.right < camera_x - 100 or self.rect.left > camera_x + SCREEN_WIDTH + 100:
            return
        
        # 各类敌人行为
        if self.enemy_type == "soldier":
            self._update_soldier(player, platforms, enemy_bullets_group)
        elif self.enemy_type == "turret":
            self._update_turret(player, enemy_bullets_group)
        elif self.enemy_type == "runner":
            self._update_runner(player, platforms)
        elif self.enemy_type == "flyer":
            self._update_flyer(player, enemy_bullets_group)
        elif self.enemy_type == "sniper":
            self._update_sniper(player, platforms, enemy_bullets_group)
        elif self.enemy_type == "heavy":
            self._update_heavy(player, platforms, enemy_bullets_group)
    
    def _update_soldier(self, player, platforms, enemy_bullets_group):
        """士兵：巡逻并射击"""
        # 重力
        self.vel_y += GRAVITY
        if self.vel_y > MAX_FALL_SPEED:
            self.vel_y = MAX_FALL_SPEED
        
        # 转向
        if self.rect.left < 0:
            self.vel_x = self.speed
            self.facing_right = True
        elif self.rect.right > LEVEL_LENGTH:
            self.vel_x = -self.speed
            self.facing_right = False
        
        # 水平移动
        self.rect.x += self.vel_x
        for plat in platforms:
            if self.rect.colliderect(plat.rect):
                if self.vel_x > 0:
                    self.rect.right = plat.rect.left
                    self.vel_x = -self.speed
                    self.facing_right = False
                elif self.vel_x < 0:
                    self.rect.left = plat.rect.right
                    self.vel_x = self.speed
                    self.facing_right = True
        
        # 垂直移动
        self.rect.y += self.vel_y
        self.on_ground = False
        for plat in platforms:
            if self.rect.colliderect(plat.rect):
                if self.vel_y > 0:
                    self.rect.bottom = plat.rect.top
                    self.on_ground = True
                    self.vel_y = 0
                elif self.vel_y < 0:
                    self.rect.top = plat.rect.bottom
                    self.vel_y = 0
        
        # 掉出屏幕
        if self.rect.top > SCREEN_HEIGHT + 50:
            self.kill()
            return
        
        # 看到玩家时射击
        self.shoot_timer += 1
        dist = abs(player.rect.centerx - self.rect.centerx)
        if dist < 400 and self.shoot_timer >= self.shoot_cooldown:
            self._shoot_at_player(player, enemy_bullets_group)
            self.shoot_timer = 0
    
    def _update_turret(self, player, enemy_bullets_group):
        """炮台：固定位置，向玩家射击"""
        self.shoot_timer += 1
        if self.shoot_timer >= self.shoot_cooldown:
            self._shoot_at_player(player, enemy_bullets_group)
            self.shoot_timer = 0
    
    def _update_sniper(self, player, platforms, enemy_bullets_group):
        """狙击兵：站在平台上不动，远距离精准射击"""
        self.vel_y += GRAVITY
        if self.vel_y > MAX_FALL_SPEED:
            self.vel_y = MAX_FALL_SPEED
        
        # 不移动，只受重力
        self.rect.y += self.vel_y
        self.on_ground = False
        for plat in platforms:
            if self.rect.colliderect(plat.rect):
                if self.vel_y > 0:
                    self.rect.bottom = plat.rect.top
                    self.on_ground = True
                    self.vel_y = 0
                elif self.vel_y < 0:
                    self.rect.top = plat.rect.bottom
                    self.vel_y = 0
        
        if self.rect.top > SCREEN_HEIGHT + 50:
            self.kill()
            return
        
        # 始终面朝玩家
        self.facing_right = player.rect.centerx > self.rect.centerx
        
        # 远距离射击（射程600px），精准且冷却短
        self.shoot_timer += 1
        dist = abs(player.rect.centerx - self.rect.centerx)
        if dist < 600 and self.on_ground and self.shoot_timer >= 40:
            self._shoot_at_player(player, enemy_bullets_group)
            self.shoot_timer = 0
    
    def _update_heavy(self, player, platforms, enemy_bullets_group):
        """重甲兵：慢速巡逻，近距离三连发"""
        self.vel_y += GRAVITY
        if self.vel_y > MAX_FALL_SPEED:
            self.vel_y = MAX_FALL_SPEED
        
        # 慢速巡逻
        if self.rect.left < 0:
            self.vel_x = self.speed
            self.facing_right = True
        elif self.rect.right > LEVEL_LENGTH:
            self.vel_x = -self.speed
            self.facing_right = False
        
        self.rect.x += self.vel_x
        for plat in platforms:
            if self.rect.colliderect(plat.rect):
                if self.vel_x > 0:
                    self.rect.right = plat.rect.left
                    self.vel_x = -self.speed
                    self.facing_right = False
                elif self.vel_x < 0:
                    self.rect.left = plat.rect.right
                    self.vel_x = self.speed
                    self.facing_right = True
        
        self.rect.y += self.vel_y
        self.on_ground = False
        for plat in platforms:
            if self.rect.colliderect(plat.rect):
                if self.vel_y > 0:
                    self.rect.bottom = plat.rect.top
                    self.on_ground = True
                    self.vel_y = 0
                elif self.vel_y < 0:
                    self.rect.top = plat.rect.bottom
                    self.vel_y = 0
        
        if self.rect.top > SCREEN_HEIGHT + 50:
            self.kill()
            return
        
        # 近距离三连发
        self.shoot_timer += 1
        dist = abs(player.rect.centerx - self.rect.centerx)
        if dist < 350 and self.shoot_timer >= 50:
            for i in range(3):
                dx = player.rect.centerx - self.rect.centerx
                dy = player.rect.centery - self.rect.centery
                angle = math.atan2(dy + (i - 1) * 20, dx)
                bullet = Bullet(self.rect.centerx, self.rect.centery, angle, 5, 1,
                              "normal", self.assets, is_player=False)
                enemy_bullets_group.add(bullet)
            self.shoot_timer = 0
    
    def _update_runner(self, player, platforms):
        """快跑敌人：在近距离内追逐玩家，远距离时自行巡逻"""
        self.vel_y += GRAVITY
        if self.vel_y > MAX_FALL_SPEED:
            self.vel_y = MAX_FALL_SPEED

        # 只在300像素内追逐玩家，且偶尔停顿
        dist = abs(player.rect.centerx - self.rect.centerx)
        chase_speed = self.speed * 0.7  # 略慢于玩家
        
        if dist < 300 and random.random() < 0.92:
            # 追逐玩家
            if player.rect.centerx < self.rect.centerx:
                self.vel_x = -chase_speed
                self.facing_right = False
            else:
                self.vel_x = chase_speed
                self.facing_right = True
        else:
            # 自行巡逻
            if not hasattr(self, "_patrol_dir"):
                self._patrol_dir = random.choice([-1, 1])
            self.vel_x = self._patrol_dir * chase_speed * 0.6
            # 碰到障碍物或边界就掉头
            if random.random() < 0.02:
                self._patrol_dir *= -1
        
        self.rect.x += self.vel_x
        self.rect.y += self.vel_y
        self.on_ground = False
        
        for plat in platforms:
            if self.rect.colliderect(plat.rect):
                if self.vel_y > 0:
                    self.rect.bottom = plat.rect.top
                    self.on_ground = True
                    self.vel_y = 0
                elif self.vel_y < 0:
                    self.rect.top = plat.rect.bottom
                    self.vel_y = 0
        
        if self.rect.top > SCREEN_HEIGHT + 50:
            self.kill()
    
    def _update_flyer(self, player, enemy_bullets_group):
        """飞行敌人：正弦波飞行并射击"""
        self.fly_timer += 0.05
        self.rect.y = self.fly_base_y + math.sin(self.fly_timer) * 30
        
        if player.rect.centerx < self.rect.centerx:
            self.rect.x -= self.speed * 0.5
        else:
            self.rect.x += self.speed * 0.5
        
        self.shoot_timer += 1
        if self.shoot_timer >= self.shoot_cooldown:
            self._shoot_at_player(player, enemy_bullets_group)
            self.shoot_timer = 0
    
    def _shoot_at_player(self, player, enemy_bullets_group):
        """向玩家方向射击"""
        dx = player.rect.centerx - self.rect.centerx
        dy = player.rect.centery - self.rect.centery
        angle = math.atan2(dy, dx)
        
        bullet = Bullet(self.rect.centerx, self.rect.centery, angle, 4, 1,
                       "normal", self.assets, is_player=False)
        enemy_bullets_group.add(bullet)
    
    def hit(self, damage):
        """受到伤害"""
        self.health -= damage
        if self.health <= 0:
            self.kill()
            return self.score_value
        return 0
    
    def flip_sprite(self):
        """翻转精灵"""
        if self.enemy_type != "turret":
            self.image = pygame.transform.flip(
                self.assets.get(f"enemy_{self.enemy_type}"), not self.facing_right, False)


class Boss(pygame.sprite.Sprite):
    """Boss敌人 - 双头巨人守护者"""
    
    def __init__(self, x, y, assets):
        super().__init__()
        self.assets = assets
        
        self.max_health = BOSS_HEALTH
        self.health = BOSS_HEALTH
        self.score_value = BOSS_SCORE
        
        self.image = assets.get("boss")
        self.orig_image = self.image
        self.rect = self.image.get_rect()
        self.rect.x = x
        self.rect.y = y
        
        # Boss行为
        self.active = False  # 玩家靠近才激活
        self.phase = 1
        self.prev_phase = 1
        self.pattern_timer = 0
        self.pattern = "idle"
        self.pattern_duration = 0
        self.shoot_timer = 0

        # 移动
        self.target_y = y
        self.move_speed = 1.5
        self.vel_x = 0
        self.walk_speed = 1.2
        self.facing_right = False
        self.start_x = x

        # 闪烁效果
        self.hurt_timer = 0

        # 弱点位置
        self.weak_point = pygame.Rect(0, 0, 40, 30)

        # 动画系统
        self.anim_timer = 0
        self.anim_frame = 0
        self.anim_state = "idle"  # idle, walk, attack, transform
        self.transform_timer = 0
        self.transform_duration = 60
    
    def update(self, player, platforms, enemy_bullets_group, particles, camera_x):
        """更新Boss AI"""
        if not self.active:
            if abs(player.rect.centerx - self.rect.centerx) < 600:
                self.active = True
            return

        # 阶段切换检测
        hp_ratio = self.health / self.max_health
        if hp_ratio > 0.5:
            self.phase = 1
        elif hp_ratio > 0.25:
            self.phase = 2
        else:
            self.phase = 3

        # 阶段变化 → 触发变身动画
        if self.phase != self.prev_phase:
            self.transform_timer = self.transform_duration
            self.anim_state = "transform"
            self.anim_timer = 0
            self.prev_phase = self.phase
            self.vel_x = 0
            spawn_explosion(self.rect.centerx, self.rect.centery, particles)
            spawn_explosion(self.rect.centerx - 20, self.rect.centery + 20, particles)
            spawn_explosion(self.rect.centerx + 20, self.rect.centery - 20, particles)

        # 变身动画期间：只播放变身帧，不执行其他行为
        if self.transform_timer > 0:
            self.transform_timer -= 1
            self._update_animation()
            return

        # 受伤闪烁（优先级高于普通动画，但不打断当前anim_state）
        if self.hurt_timer > 0:
            self.hurt_timer -= 1
            if self.hurt_timer % 4 < 2:
                self.image = self.assets.get("boss_hurt")
                if self.facing_right:
                    self.image = pygame.transform.flip(self.image, True, False)
            else:
                self._update_animation()
        else:
            self._update_animation()

        # 行为模式
        self.pattern_timer += 1
        if self.pattern_timer >= self.pattern_duration:
            self._next_pattern()

        self._execute_pattern(player, enemy_bullets_group, particles)

        # Boss移动（水平+垂直）
        self._update_movement(player, platforms)
    
    def _next_pattern(self):
        """选择下一个攻击模式"""
        patterns = ["shoot_spread", "shoot_aimed", "shoot_barrage", "walk", "fireball"]
        if self.phase >= 2:
            patterns.append("rapid_fire")
            patterns.append("walk")
            patterns.append("fireball")
        if self.phase >= 3:
            patterns.append("laser_beam")
            patterns.append("missile_rain")
            patterns.append("fireball")

        self.pattern = random.choice(patterns)
        self.pattern_timer = 0
        self.shoot_timer = 0

        durations = {
            "shoot_spread": 60,
            "shoot_aimed": 45,
            "shoot_barrage": 50,
            "rapid_fire": 40,
            "laser_beam": 30,
            "missile_rain": 55,
            "walk": 90,
            "fireball": 70,
        }
        self.pattern_duration = durations.get(self.pattern, 60)
    
    def _execute_pattern(self, player, enemy_bullets_group, particles):
        """执行当前攻击模式"""
        # 行走模式：不射击，动画状态由_update_movement设置
        if self.pattern == "walk":
            return

        # 火球模式：设置攻击动画，发射火球
        if self.pattern == "fireball":
            if self.anim_state != "transform":
                self.anim_state = "attack"
                self.anim_timer += 1
                if self.anim_timer >= 10:
                    self.anim_timer = 0
                    self.anim_frame = (self.anim_frame + 1) % 2

            self.shoot_timer += 1
            if self.shoot_timer >= 25:
                self._shoot_fireball(player, enemy_bullets_group, particles)
                self.shoot_timer = 0
            return

        # 射击模式：设置攻击动画状态
        if self.anim_state != "transform":
            self.anim_state = "attack"
            self.anim_timer += 1
            if self.anim_timer >= 10:
                self.anim_timer = 0
                self.anim_frame = (self.anim_frame + 1) % 2

        self.shoot_timer += 1

        if self.pattern == "shoot_spread":
            if self.shoot_timer >= 20:
                self._shoot_spread(enemy_bullets_group)
                self.shoot_timer = 0

        elif self.pattern == "shoot_aimed":
            if self.shoot_timer >= 30:
                self._shoot_aimed(player, enemy_bullets_group)
                self.shoot_timer = 0

        elif self.pattern == "shoot_barrage":
            if self.shoot_timer >= 15:
                self._shoot_barrage(enemy_bullets_group)
                self.shoot_timer = 0

        elif self.pattern == "rapid_fire":
            if self.shoot_timer >= 8:
                self._shoot_aimed(player, enemy_bullets_group)
                self.shoot_timer = 0

        elif self.pattern == "laser_beam":
            if self.shoot_timer == 15 and self.phase >= 3:
                self._shoot_laser(player, enemy_bullets_group, particles)

        elif self.pattern == "missile_rain":
            if self.shoot_timer >= 12:
                self._shoot_missile(enemy_bullets_group)
                self.shoot_timer = 0

    def _update_animation(self):
        """根据anim_state更新Boss动画帧"""
        if self.anim_state == "transform":
            self.image = self.assets.get("boss_transform")
        elif self.anim_state == "walk":
            self.image = self.assets.get("boss_walk1" if self.anim_frame == 0 else "boss_walk2")
        elif self.anim_state == "attack":
            self.image = self.assets.get("boss_attack1" if self.anim_frame == 0 else "boss_attack2")
        else:
            self.image = self.orig_image

        if self.facing_right:
            self.image = pygame.transform.flip(self.image, True, False)

    def _update_movement(self, player, platforms):
        """Boss水平+垂直移动AI"""
        dx = player.rect.centerx - self.rect.centerx

        # 设置朝向
        self.facing_right = dx > 0

        # 行走模式：向玩家方向移动
        if self.pattern == "walk":
            self.anim_state = "walk"
            self.anim_timer += 1
            if self.anim_timer >= 15:
                self.anim_timer = 0
                self.anim_frame = (self.anim_frame + 1) % 2

            # 根据阶段决定移动速度
            speed = self.walk_speed * (1 + (self.phase - 1) * 0.5)
            if abs(dx) > 80:
                self.vel_x = speed * (1 if dx > 0 else -1)
            else:
                self.vel_x = 0
                # 到达玩家附近后切换为idle姿态
                self.anim_state = "idle"
        else:
            # 射击模式：不水平移动
            self.vel_x = 0

        # 水平移动
        self.rect.x += int(self.vel_x)

        # 限制Boss活动范围（出生点前后300px）
        self.rect.x = max(self.start_x - 300, min(self.start_x + 300, self.rect.x))

        # 垂直追踪（阶段2+）
        if self.phase >= 2:
            dy = player.rect.centery - self.rect.centery
            if abs(dy) > 40:
                self.rect.y += self.move_speed * (1 if dy > 0 else -1)
            ground_top_y = SCREEN_HEIGHT - TILE_SIZE * 2 - GROUND_OFFSET_Y
            self.rect.y = max(20, min(ground_top_y - self.rect.height, self.rect.y))

    def _shoot_spread(self, enemy_bullets_group):
        """扇形射击"""
        for i in range(5):
            angle = math.radians(-30 + i * 15)
            bullet = Bullet(self.rect.centerx - 20, self.rect.centery + 40,
                          angle + math.pi, 5, 1, "normal",
                          self.assets, is_player=False)
            enemy_bullets_group.add(bullet)
    
    def _shoot_aimed(self, player, enemy_bullets_group):
        """瞄准玩家"""
        dx = player.rect.centerx - self.rect.centerx
        dy = player.rect.centery - self.rect.centery
        angle = math.atan2(dy, dx)
        
        bullet = Bullet(self.rect.centerx, self.rect.centery + 30,
                       angle, 6, 1, "normal",
                       self.assets, is_player=False)
        enemy_bullets_group.add(bullet)
        
        # 阶段3：三连发
        if self.phase >= 3:
            bullet2 = Bullet(self.rect.centerx, self.rect.centery + 30,
                           angle + 0.15, 6, 1, "normal",
                           self.assets, is_player=False)
            bullet3 = Bullet(self.rect.centerx, self.rect.centery + 30,
                           angle - 0.15, 6, 1, "normal",
                           self.assets, is_player=False)
            enemy_bullets_group.add(bullet2)
            enemy_bullets_group.add(bullet3)
    
    def _shoot_barrage(self, enemy_bullets_group):
        """弹幕攻击"""
        for i in range(8):
            angle = math.radians(i * 45 + self.pattern_timer * 5)
            bullet = Bullet(self.rect.centerx, self.rect.centery + 30,
                          angle, 4, 1, "normal",
                          self.assets, is_player=False)
            enemy_bullets_group.add(bullet)
    
    def _shoot_laser(self, player, enemy_bullets_group, particles):
        """激光攻击"""
        dx = player.rect.centerx - self.rect.centerx
        dy = player.rect.centery - self.rect.centery
        angle = math.atan2(dy, dx)
        
        for i in range(8):
            a = angle + (i - 3.5) * 0.05
            bullet = Bullet(self.rect.centerx, self.rect.centery + 30,
                          a, 8, 2, "laser",
                          self.assets, is_player=False)
            enemy_bullets_group.add(bullet)
    
    def _shoot_missile(self, enemy_bullets_group):
        """导弹攻击"""
        for side in [-1, 1]:
            angle = math.radians(60 * side)
            bullet = Bullet(self.rect.centerx, self.rect.centery + 30,
                          angle + math.pi/2, 4, 2, "normal",
                          self.assets, is_player=False)
            bullet.vel_y = abs(bullet.vel_y)  # 向下发射
            enemy_bullets_group.add(bullet)

    def _shoot_fireball(self, player, enemy_bullets_group, particles):
        """火球攻击 — 向玩家方向发射抛物线火球"""
        # 计算到玩家的角度（加一点上抬角度让火球有弧线）
        dx = player.rect.centerx - self.rect.centerx
        dy = player.rect.centery - (self.rect.centery + 30)
        angle = math.atan2(dy, dx)

        # 上抬角度（让火球呈抛物线飞向玩家）
        angle -= 0.25

        # 阶段1：1颗火球；阶段2：2颗；阶段3：3颗扇形
        count = self.phase
        for i in range(count):
            if count > 1:
                offset = (i - (count - 1) / 2) * 0.2
                a = angle + offset
            else:
                a = angle

            fireball = FireBall(
                self.rect.centerx, self.rect.centery + 30,
                a, 5, 2, self.assets, particles
            )
            enemy_bullets_group.add(fireball)

            # 发射时产生火花粒子
            for _ in range(4):
                spark_angle = a + random.uniform(-0.5, 0.5)
                p = Particle(self.rect.centerx, self.rect.centery + 30,
                             random.choice([(255, 100, 0), (255, 200, 0)]),
                             vel_x=math.cos(spark_angle) * random.uniform(1, 3),
                             vel_y=math.sin(spark_angle) * random.uniform(1, 3),
                             life=10, size=random.randint(2, 3))
                particles.add(p)

    def hit(self, damage):
        """受到伤害"""
        self.health -= damage
        self.hurt_timer = 8
        
        if self.health <= 0:
            self.kill()
            return self.score_value
        return 0


class FireBall(pygame.sprite.Sprite):
    """Boss火球 — 抛物线轨迹 + 粒子拖尾 + 高伤害"""

    def __init__(self, x, y, angle, speed, damage, assets, particles_group):
        super().__init__()
        self.assets = assets
        self.damage = damage
        self.life = 240
        self.particles_group = particles_group

        self.image = assets.get("bullet_fireball")
        self.rect = self.image.get_rect()
        self.rect.centerx = x
        self.rect.centery = y

        self.vel_x = math.cos(angle) * speed
        self.vel_y = math.sin(angle) * speed

        self.trail_timer = 0

    def update(self):
        self.life -= 1
        if self.life <= 0:
            self.kill()
            return

        # 重力（抛物线）
        self.vel_y += 0.15

        self.rect.x += int(self.vel_x)
        self.rect.y += int(self.vel_y)

        # 粒子拖尾
        self.trail_timer += 1
        if self.trail_timer >= 2:
            self.trail_timer = 0
            p = Particle(self.rect.centerx, self.rect.centery,
                         random.choice([(255, 100, 0), (255, 200, 0), (180, 40, 0)]),
                         vel_x=random.uniform(-1, 1), vel_y=random.uniform(-1, 0.5),
                         life=12, size=random.randint(2, 4))
            self.particles_group.add(p)

    def kill(self):
        # 火球消失时产生爆炸粒子
        if self.particles_group is not None:
            for _ in range(8):
                angle = random.random() * 6.28
                speed = random.uniform(1, 3)
                p = Particle(self.rect.centerx, self.rect.centery,
                             random.choice([(255, 100, 0), (255, 200, 0), (255, 50, 0)]),
                             vel_x=math.cos(angle) * speed, vel_y=math.sin(angle) * speed - 1,
                             life=15, size=random.randint(2, 5))
                self.particles_group.add(p)
        super().kill()


class Particle(pygame.sprite.Sprite):
    """粒子特效"""
    
    def __init__(self, x, y, color, vel_x=0, vel_y=0, life=20, size=3):
        super().__init__()
        self.life = life
        self.max_life = life
        
        self.image = pygame.Surface((size*2, size*2), pygame.SRCALPHA)
        pygame.draw.circle(self.image, color, (size, size), size)
        self.rect = self.image.get_rect()
        self.rect.centerx = x
        self.rect.centery = y
        
        self.vel_x = vel_x
        self.vel_y = vel_y
        self.color = color
    
    def update(self):
        """更新粒子"""
        self.life -= 1
        if self.life <= 0:
            self.kill()
            return
        
        self.rect.x += self.vel_x
        self.rect.y += self.vel_y
        self.vel_y += 0.2
        
        # 淡出
        alpha = int(255 * self.life / self.max_life)
        self.image.set_alpha(alpha)


def spawn_explosion(x, y, particles_group):
    """生成爆炸粒子"""
    colors = [RED, ORANGE, YELLOW, WHITE]
    for _ in range(12):
        angle = random.random() * 6.28
        speed = random.uniform(1, 4)
        vel_x = math.cos(angle) * speed
        vel_y = math.sin(angle) * speed - 2
        color = random.choice(colors)
        life = random.randint(10, 25)
        size = random.randint(2, 5)
        p = Particle(x, y, color, vel_x, vel_y, life, size)
        particles_group.add(p)


class PowerUp(pygame.sprite.Sprite):
    """道具类"""
    
    def __init__(self, x, y, powerup_type, assets):
        super().__init__()
        self.powerup_type = powerup_type
        self.image = assets.get(f"powerup_{powerup_type}")
        self.rect = self.image.get_rect()
        self.rect.centerx = x
        self.rect.centery = y
        
        self.bob_timer = random.random() * 6.28
        self.base_y = y
    
    def update(self):
        """浮动动画"""
        self.bob_timer += 0.05
        self.rect.y = self.base_y + math.sin(self.bob_timer) * 5
