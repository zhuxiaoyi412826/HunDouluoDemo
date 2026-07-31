"""
魂斗罗风格游戏 - 程序化像素素材生成
所有素材均通过pygame绘制，无需外部文件
"""
import pygame
import math
from settings import *

class Assets:
    """素材管理器 - 程序化生成所有游戏图形"""
    
    def __init__(self, detail_level=1):
        self.detail_level = detail_level
        self.sprites = {}
        self._generate_all()
    
    def regenerate(self, detail_level):
        """以新的精细度重新生成所有素材（原地更新，保持引用不变）"""
        self.detail_level = detail_level
        self.sprites.clear()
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
        """生成玩家精灵（像素风格肌肉男）— 含完整动画帧"""
        w, h = 40, 48
        # 站立帧（待机基础帧）
        stand = pygame.Surface((w, h), pygame.SRCALPHA)
        self._draw_soldier_body(stand, 20, 4)
        self.sprites["player_stand"] = stand
        
        # 待机呼吸帧（身体微沉1px）
        idle = pygame.Surface((w, h), pygame.SRCALPHA)
        self._draw_soldier_body(idle, 20, 4, breath=True)
        self.sprites["player_idle"] = idle
        
        # 跑动帧1-4（4帧循环：前伸→过渡→后伸→过渡）
        run1 = pygame.Surface((w, h), pygame.SRCALPHA)
        self._draw_soldier_body(run1, 20, 4, run_frame=1)
        self.sprites["player_run1"] = run1
        
        run2 = pygame.Surface((w, h), pygame.SRCALPHA)
        self._draw_soldier_body(run2, 20, 4, run_frame=2)
        self.sprites["player_run2"] = run2
        
        run3 = pygame.Surface((w, h), pygame.SRCALPHA)
        self._draw_soldier_body(run3, 20, 4, run_frame=3)
        self.sprites["player_run3"] = run3
        
        run4 = pygame.Surface((w, h), pygame.SRCALPHA)
        self._draw_soldier_body(run4, 20, 4, run_frame=4)
        self.sprites["player_run4"] = run4
        
        # 跳跃上升帧（双腿收起）
        jump = pygame.Surface((w, h), pygame.SRCALPHA)
        self._draw_soldier_body(jump, 20, 4, jump=True)
        self.sprites["player_jump"] = jump
        
        # 下落帧（双腿向下伸展）
        fall = pygame.Surface((w, h), pygame.SRCALPHA)
        self._draw_soldier_body(fall, 20, 4, fall=True)
        self.sprites["player_fall"] = fall
        
        # 死亡帧
        dead = pygame.Surface((w, h), pygame.SRCALPHA)
        self._draw_soldier_body(dead, 20, 4, dead=True)
        self.sprites["player_dead"] = dead
        
        # 趴下帧（较宽较矮）
        pw, ph = 50, 24
        prone = pygame.Surface((pw, ph), pygame.SRCALPHA)
        self._draw_soldier_prone(prone, pw, ph)
        self.sprites["player_prone"] = prone
    
    def _draw_soldier_body(self, surf, cx, head_y, run_frame=0, jump=False, dead=False, fall=False, breath=False):
        """绘制像素风格士兵身体 — 精细度越高细节越多"""
        # 肤色
        skin = (255, 200, 150)
        skin_dark = (220, 170, 120)
        skin_hi = (255, 220, 180)
        # 衣服颜色 - 蓝白风格
        shirt = (30, 80, 200)
        shirt_hi = (60, 120, 230)
        shirt_lo = (20, 55, 140)
        pants = (50, 50, 150)
        pants_lo = (35, 35, 110)
        boots = (80, 50, 30)
        boots_lo = (55, 35, 20)
        hair = (50, 30, 10)
        bandana = (200, 30, 30)

        if dead:
            skin = (150, 150, 150)
            shirt = (100, 100, 100)
            pants = (80, 80, 80)
            bandana = (120, 50, 50)

        dl = self.detail_level
        # 待机呼吸：头部整体下移1px模拟呼吸起伏
        breath_off = 1 if breath else 0

        # 头部
        pygame.draw.rect(surf, skin, (cx-6, head_y + breath_off, 12, 10))
        pygame.draw.rect(surf, hair, (cx-6, head_y + breath_off, 12, 4))
        pygame.draw.rect(surf, bandana, (cx-6, head_y + breath_off, 12, 2))
        # 护目镜
        pygame.draw.rect(surf, BLACK, (cx-3, head_y + breath_off + 2, 6, 3))
        if dl >= 2 and not dead:
            # 镜片高光
            pygame.draw.rect(surf, (180, 220, 255), (cx-2, head_y + breath_off + 3, 2, 1))
            pygame.draw.rect(surf, (180, 220, 255), (cx+1, head_y + breath_off + 3, 2, 1))
        if dl >= 3 and not dead:
            # 眉毛 + 嘴
            pygame.draw.rect(surf, hair, (cx-3, head_y + breath_off + 6, 2, 1))
            pygame.draw.rect(surf, hair, (cx+1, head_y + breath_off + 6, 2, 1))
            pygame.draw.rect(surf, (120, 60, 50), (cx-1, head_y + breath_off + 8, 2, 1))

        # 身体
        body_top = head_y + breath_off + 10
        pygame.draw.rect(surf, shirt, (cx-7, body_top, 14, 14))
        if dl >= 2 and not dead:
            # 衣服明暗
            pygame.draw.rect(surf, shirt_hi, (cx-7, body_top, 14, 2))
            pygame.draw.rect(surf, shirt_lo, (cx-7, body_top+11, 14, 1))
        # 腰带
        pygame.draw.rect(surf, BROWN, (cx-7, body_top+12, 14, 3))
        if dl >= 2 and not dead:
            pygame.draw.rect(surf, YELLOW, (cx-1, body_top+13, 2, 2))  # 腰带扣
        if dl >= 3 and not dead:
            # 弹夹包 + 斜挎装备带
            pygame.draw.rect(surf, (40, 40, 40), (cx-6, body_top+13, 2, 2))
            pygame.draw.rect(surf, (40, 40, 40), (cx+4, body_top+13, 2, 2))
            pygame.draw.line(surf, (70, 50, 30), (cx-7, body_top), (cx+5, body_top+11), 1)

        # 手臂 — 双手都朝右（持枪方向），上臂+下臂叠放
        arm_y = body_top + 1
        if not dead:
            # 上臂（原左臂，改为朝右伸出，在右臂上方）
            pygame.draw.rect(surf, shirt, (cx+6, arm_y, 13, 4))
            pygame.draw.rect(surf, skin, (cx+19, arm_y, 4, 4))
            if dl >= 2:
                pygame.draw.rect(surf, shirt_hi, (cx+6, arm_y, 13, 1))
            # 下臂（原右臂，持枪）
            pygame.draw.rect(surf, shirt, (cx+7, arm_y+4, 12, 4))
            pygame.draw.rect(surf, skin, (cx+19, arm_y+4, 4, 4))
            # 枪（双手共同持有）
            pygame.draw.rect(surf, DARK_GRAY, (cx+12, arm_y+3, 10, 3))
            if dl >= 2:
                pygame.draw.rect(surf, (120, 120, 120), (cx+12, arm_y+3, 10, 1))  # 枪管高光
                pygame.draw.rect(surf, BLACK, (cx+21, arm_y+4, 1, 1))             # 枪口
            if dl >= 3:
                pygame.draw.rect(surf, (60, 60, 60), (cx+15, arm_y+7, 3, 1))      # 扳机护圈
        else:
            pygame.draw.rect(surf, shirt, (cx+7, arm_y+5, 12, 4))
            pygame.draw.rect(surf, shirt, (cx+6, arm_y+5, 13, 4))

        # 腿部 — 4帧奔跑每帧差异明显
        leg_top = body_top + 15
        if run_frame == 1:
            # 帧1：左腿大幅前迈（x前移+缩短），右腿后蹬伸直
            pygame.draw.rect(surf, pants, (cx-2, leg_top, 5, 8))      # 左腿前迈（高抬膝）
            pygame.draw.rect(surf, pants, (cx-7, leg_top+4, 5, 10))   # 右腿后蹬
            pygame.draw.rect(surf, boots, (cx-2, leg_top+7, 6, 3))    # 左脚前
            pygame.draw.rect(surf, boots, (cx-7, leg_top+13, 6, 3))   # 右脚后
            boots_y = leg_top + 13
        elif run_frame == 2:
            # 帧2：过渡，左脚下落，右腿前提
            pygame.draw.rect(surf, pants, (cx-4, leg_top+2, 5, 11))   # 左腿下落
            pygame.draw.rect(surf, pants, (cx+1, leg_top, 5, 9))      # 右腿前提（高抬膝）
            pygame.draw.rect(surf, boots, (cx-4, leg_top+12, 6, 3))   # 左脚落地
            pygame.draw.rect(surf, boots, (cx+1, leg_top+8, 6, 3))    # 右脚抬起
            boots_y = leg_top + 12
        elif run_frame == 3:
            # 帧3：右腿大幅前迈（x前移+缩短），左腿后蹬伸直
            pygame.draw.rect(surf, pants, (cx-7, leg_top+4, 5, 10))   # 左腿后蹬
            pygame.draw.rect(surf, pants, (cx+2, leg_top, 5, 8))      # 右腿前迈（高抬膝）
            pygame.draw.rect(surf, boots, (cx-7, leg_top+13, 6, 3))   # 左脚后
            pygame.draw.rect(surf, boots, (cx+2, leg_top+7, 6, 3))    # 右脚前
            boots_y = leg_top + 13
        elif run_frame == 4:
            # 帧4：过渡，右脚下落，左腿前提
            pygame.draw.rect(surf, pants, (cx-5, leg_top, 5, 9))      # 左腿前提（高抬膝）
            pygame.draw.rect(surf, pants, (cx+1, leg_top+2, 5, 11))   # 右腿下落
            pygame.draw.rect(surf, boots, (cx-5, leg_top+8, 6, 3))    # 左脚抬起
            pygame.draw.rect(surf, boots, (cx+1, leg_top+12, 6, 3))   # 右脚落地
            boots_y = leg_top + 12
        elif fall:
            # 下落帧：双腿向下伸展，准备落地
            pygame.draw.rect(surf, pants, (cx-6, leg_top, 5, 13))
            pygame.draw.rect(surf, pants, (cx+1, leg_top, 5, 13))
            pygame.draw.rect(surf, boots, (cx-6, leg_top+12, 6, 3))
            pygame.draw.rect(surf, boots, (cx+1, leg_top+12, 6, 3))
            boots_y = leg_top + 12
        elif jump:
            # 上升帧：双腿收起
            pygame.draw.rect(surf, pants, (cx-5, leg_top, 5, 8))
            pygame.draw.rect(surf, pants, (cx+1, leg_top, 5, 8))
            pygame.draw.rect(surf, boots, (cx-5, leg_top+7, 6, 3))
            pygame.draw.rect(surf, boots, (cx+1, leg_top+7, 6, 3))
            boots_y = leg_top + 7
        elif breath:
            # 待机呼吸：身体微沉1px，双腿自然站立
            pygame.draw.rect(surf, pants, (cx-5, leg_top+1, 5, 13))
            pygame.draw.rect(surf, pants, (cx+1, leg_top+1, 5, 13))
            pygame.draw.rect(surf, boots, (cx-5, leg_top+13, 6, 3))
            pygame.draw.rect(surf, boots, (cx+1, leg_top+13, 6, 3))
            boots_y = leg_top + 13
        else:
            pygame.draw.rect(surf, pants, (cx-5, leg_top, 5, 14))
            pygame.draw.rect(surf, pants, (cx+1, leg_top, 5, 14))
            pygame.draw.rect(surf, boots, (cx-5, leg_top+13, 6, 3))
            pygame.draw.rect(surf, boots, (cx+1, leg_top+13, 6, 3))
            boots_y = leg_top + 13
        # 中等+: 裤腿侧阴影 + 靴底
        if dl >= 2 and not dead:
            pygame.draw.rect(surf, pants_lo, (cx-5, leg_top, 1, 12))
            pygame.draw.rect(surf, pants_lo, (cx+5, leg_top, 1, 12))
            pygame.draw.rect(surf, boots_lo, (cx-5, boots_y+2, 6, 1))
            pygame.draw.rect(surf, boots_lo, (cx+1, boots_y+2, 6, 1))
        # 精细: 护膝
        if dl >= 3 and not dead:
            pygame.draw.rect(surf, (90, 90, 90), (cx-5, leg_top+6, 5, 2))
            pygame.draw.rect(surf, (90, 90, 90), (cx+1, leg_top+6, 5, 2))
    
    def _draw_soldier_prone(self, surf, w, h):
        """绘制趴下姿态的像素士兵 — 双手朝右持枪"""
        skin = (255, 200, 150)
        shirt = (30, 80, 200)
        shirt_hi = (60, 120, 230)
        pants = (50, 50, 150)
        boots = (80, 50, 30)
        hair = (50, 30, 10)
        bandana = (200, 30, 30)

        dl = self.detail_level

        # 头部（侧面，趴下时头朝右）
        head_cx = w - 14
        head_y = 2
        pygame.draw.ellipse(surf, skin, (head_cx-6, head_y, 14, 10))
        pygame.draw.rect(surf, hair, (head_cx-6, head_y, 14, 4))
        pygame.draw.rect(surf, bandana, (head_cx-6, head_y, 14, 2))
        pygame.draw.rect(surf, BLACK, (head_cx+1, head_y+2, 6, 3))
        if dl >= 2:
            pygame.draw.rect(surf, (180, 220, 255), (head_cx+3, head_y+3, 2, 1))

        # 身体（水平）
        pygame.draw.rect(surf, shirt, (12, 8, w - 30, 12))
        if dl >= 2:
            pygame.draw.rect(surf, shirt_hi, (12, 8, w - 30, 1))

        # 双手都朝右伸出 + 枪
        # 上手（原后手，改为朝右）
        pygame.draw.rect(surf, shirt, (head_cx + 6, 8, 7, 4))
        pygame.draw.rect(surf, skin, (head_cx + 13, 8, 4, 4))
        # 下手（原前手，朝右）
        pygame.draw.rect(surf, shirt, (head_cx + 6, 12, 7, 4))
        pygame.draw.rect(surf, skin, (head_cx + 13, 12, 4, 4))
        # 枪（双手持有，朝右）
        pygame.draw.rect(surf, DARK_GRAY, (head_cx + 8, 10, 12, 3))
        if dl >= 2:
            pygame.draw.rect(surf, (120, 120, 120), (head_cx + 8, 10, 12, 1))
            pygame.draw.rect(surf, BLACK, (head_cx + 19, 11, 1, 1))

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
        # 精细度2+: 铆钉 + 装甲接缝
        if self.detail_level >= 2:
            for rx in (6, 28):
                pygame.draw.circle(turret, (100, 100, 100), (rx, 16), 2)
                pygame.draw.circle(turret, (160, 160, 160), (rx-1, 15), 1)
            pygame.draw.line(turret, (90, 90, 90), (4, 20), (32, 20), 1)
        # 精细度3: 警示条纹 + 磨损
        if self.detail_level >= 3:
            pygame.draw.rect(turret, (200, 180, 0), (14, 26, 8, 2))
            pygame.draw.rect(turret, (60, 60, 60), (8, 28, 4, 1))
            pygame.draw.rect(turret, (60, 60, 60), (24, 28, 4, 1))
        self.sprites["enemy_turret"] = turret
        
        # 快跑敌人
        w, h = 30, 38
        runner = pygame.Surface((w, h), pygame.SRCALPHA)
        pygame.draw.rect(runner, (200, 50, 50), (4, 4, 22, 30))
        pygame.draw.rect(runner, BLACK, (10, 8, 10, 8))
        pygame.draw.rect(runner, (150, 30, 30), (4, 32, 8, 5))
        pygame.draw.rect(runner, (150, 30, 30), (18, 32, 8, 5))
        if self.detail_level >= 2:
            # 身体高光 + 眼睛黄光
            pygame.draw.rect(runner, (230, 80, 80), (4, 4, 22, 2))
            pygame.draw.rect(runner, (255, 255, 100), (12, 10, 2, 2))
            pygame.draw.rect(runner, (255, 255, 100), (16, 10, 2, 2))
            # 腿底加深
            pygame.draw.rect(runner, (120, 20, 20), (4, 36, 8, 1))
            pygame.draw.rect(runner, (120, 20, 20), (18, 36, 8, 1))
        if self.detail_level >= 3:
            # 利爪 + 背刺
            pygame.draw.polygon(runner, (180, 180, 180), [(8, 4), (6, 0), (10, 3)])
            pygame.draw.polygon(runner, (180, 180, 180), [(22, 4), (24, 0), (20, 3)])
            pygame.draw.rect(runner, (100, 20, 20), (13, 20, 4, 6))
        self.sprites["enemy_runner"] = runner
        
        # 飞行敌人
        w, h = 32, 28
        flyer = pygame.Surface((w, h), pygame.SRCALPHA)
        pygame.draw.ellipse(flyer, (150, 50, 200), (4, 4, 24, 16))
        pygame.draw.rect(flyer, RED, (10, 8, 12, 4))
        # 翅膀
        pygame.draw.polygon(flyer, (200, 100, 255), [(0, 14), (4, 8), (4, 20)])
        pygame.draw.polygon(flyer, (200, 100, 255), [(32, 14), (28, 8), (28, 20)])
        if self.detail_level >= 2:
            # 翅膀纹路 + 眼睛高光 + 身体高光
            pygame.draw.line(flyer, (150, 80, 200), (1, 14), (4, 10), 1)
            pygame.draw.line(flyer, (150, 80, 200), (31, 14), (28, 10), 1)
            pygame.draw.rect(flyer, (255, 200, 200), (12, 9, 2, 1))
            pygame.draw.rect(flyer, (255, 200, 200), (18, 9, 2, 1))
            pygame.draw.ellipse(flyer, (180, 80, 220), (6, 5, 20, 4))
        if self.detail_level >= 3:
            # 触角 + 尾刺
            pygame.draw.line(flyer, (200, 100, 255), (14, 4), (13, 0), 1)
            pygame.draw.line(flyer, (200, 100, 255), (18, 4), (19, 0), 1)
            pygame.draw.polygon(flyer, (255, 80, 80), [(16, 20), (14, 26), (18, 26)])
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
        # 精细度2+: 装甲接缝 + 铆钉 + 头盔/肩甲高光
        if self.detail_level >= 2:
            pygame.draw.line(heavy, (100, 70, 60), (4, 22), (38, 22), 1)
            pygame.draw.line(heavy, (100, 70, 60), (4, 32), (38, 32), 1)
            for rx in (8, 16, 24, 32):
                pygame.draw.circle(heavy, (120, 90, 80), (rx, 18), 1)
            pygame.draw.rect(heavy, (80, 80, 65), (8, 2, 26, 2))
            pygame.draw.rect(heavy, (100, 100, 100), (2, 12, 5, 2))
            pygame.draw.rect(heavy, (100, 100, 100), (35, 12, 5, 2))
        # 精细度3: 胸口核心 + 磨损 + 警示标记
        if self.detail_level >= 3:
            pygame.draw.circle(heavy, (255, 100, 50), (21, 26), 3)
            pygame.draw.circle(heavy, (255, 200, 100), (21, 26), 1)
            pygame.draw.rect(heavy, (40, 25, 25), (10, 38, 4, 1))
            pygame.draw.rect(heavy, (40, 25, 25), (28, 38, 4, 1))
            pygame.draw.rect(heavy, (200, 180, 0), (16, 44, 10, 2))
        self.sprites["enemy_heavy"] = heavy
    
    def _draw_enemy_soldier(self, surf, cx, head_y):
        """绘制敌方士兵 — 精细度越高细节越多"""
        skin = (180, 140, 100)
        uniform = (180, 40, 40)
        uniform_hi = (210, 70, 70)
        uniform_lo = (130, 25, 25)
        pants = (100, 30, 30)
        pants_lo = (70, 20, 20)
        boots = (50, 30, 20)
        boots_lo = (30, 20, 10)
        helmet = (60, 60, 50)
        helmet_hi = (90, 90, 75)

        dl = self.detail_level

        # 头盔
        pygame.draw.rect(surf, helmet, (cx-6, head_y, 12, 7))
        pygame.draw.rect(surf, skin, (cx-4, head_y+7, 8, 4))
        pygame.draw.rect(surf, BLACK, (cx-2, head_y+8, 4, 2))
        if dl >= 2:
            # 头盔高光 + 帽檐
            pygame.draw.rect(surf, helmet_hi, (cx-6, head_y, 12, 1))
            pygame.draw.rect(surf, (40, 40, 35), (cx-6, head_y+6, 12, 1))
        if dl >= 3:
            # 面部伤痕
            pygame.draw.rect(surf, (60, 30, 20), (cx-1, head_y+9, 2, 1))

        # 身体
        body_top = head_y + 11
        pygame.draw.rect(surf, uniform, (cx-6, body_top, 12, 14))
        if dl >= 2:
            pygame.draw.rect(surf, uniform_hi, (cx-6, body_top, 12, 2))
            pygame.draw.rect(surf, uniform_lo, (cx-6, body_top+11, 12, 1))
        pygame.draw.rect(surf, BROWN, (cx-6, body_top+12, 12, 2))
        if dl >= 2:
            pygame.draw.rect(surf, YELLOW, (cx-1, body_top+12, 2, 1))  # 腰带扣
        if dl >= 3:
            # 弹药带
            pygame.draw.line(surf, (40, 40, 40), (cx-6, body_top+1), (cx+5, body_top+10), 1)
            pygame.draw.rect(surf, (80, 70, 30), (cx-5, body_top+5, 1, 1))
            pygame.draw.rect(surf, (80, 70, 30), (cx-3, body_top+6, 1, 1))
            pygame.draw.rect(surf, (80, 70, 30), (cx-1, body_top+7, 1, 1))

        # 腿
        leg_top = body_top + 14
        pygame.draw.rect(surf, pants, (cx-4, leg_top, 4, 12))
        pygame.draw.rect(surf, pants, (cx+1, leg_top, 4, 12))
        pygame.draw.rect(surf, boots, (cx-4, leg_top+11, 5, 3))
        pygame.draw.rect(surf, boots, (cx+1, leg_top+11, 5, 3))
        if dl >= 2:
            pygame.draw.rect(surf, pants_lo, (cx-4, leg_top, 1, 11))
            pygame.draw.rect(surf, pants_lo, (cx+4, leg_top, 1, 11))
            pygame.draw.rect(surf, boots_lo, (cx-4, leg_top+13, 5, 1))
            pygame.draw.rect(surf, boots_lo, (cx+1, leg_top+13, 5, 1))
        if dl >= 3:
            # 护膝
            pygame.draw.rect(surf, (90, 90, 90), (cx-4, leg_top+6, 4, 2))
            pygame.draw.rect(surf, (90, 90, 90), (cx+1, leg_top+6, 4, 2))
    
    def _gen_boss(self):
        """生成Boss精灵 — 双头巨人守护者"""
        w, h = 120, 140
        boss = pygame.Surface((w, h), pygame.SRCALPHA)

        # 色板（灰绿+铜锈+青蓝眼）
        skin      = (74, 93, 63)    # 灰绿主色
        skin_hi   = (107, 123, 91)  # 灰绿高光
        skin_lo   = (47, 58, 40)    # 灰绿深影
        armor     = (90, 80, 60)    # 铜锈装甲
        armor_hi  = (140, 125, 95)  # 铜锈高光
        armor_lo  = (55, 48, 35)    # 装甲深影
        dark      = (20, 24, 20)    # 黑褐最深处
        eye       = (78, 205, 196)  # 青蓝眼
        eye_hi    = (180, 255, 250) # 眼睛高光
        beard     = (138, 143, 132) # 灰白胡须
        gold      = (140, 110, 50)  # 暗金装饰
        bone      = (200, 190, 160) # 骨色（骷髅）

        dl = self.detail_level
        cx = w // 2  # 中心x

        # ==== 底部烟雾消散（最底层） ====
        import random as _r
        _r.seed(999)
        smoke_y = h - 20
        for sx in range(10, w - 10, 3):
            sh = _r.randint(8, 20)
            for sy in range(smoke_y, min(h, smoke_y + sh)):
                alpha = int(200 * (1 - (sy - smoke_y) / sh))
                boss.set_at((sx, sy), (15, 18, 15, alpha))

        # ==== 腿部（短粗，膝盖突出） ====
        leg_top = 95
        # 左腿
        pygame.draw.rect(boss, skin, (cx - 28, leg_top, 18, 30))
        pygame.draw.rect(boss, skin_lo, (cx - 28, leg_top, 4, 30))
        pygame.draw.rect(boss, skin_hi, (cx - 16, leg_top, 4, 20))
        pygame.draw.rect(boss, armor, (cx - 30, leg_top + 12, 22, 6))  # 膝甲
        # 右腿
        pygame.draw.rect(boss, skin, (cx + 10, leg_top, 18, 30))
        pygame.draw.rect(boss, skin_lo, (cx + 24, leg_top, 4, 30))
        pygame.draw.rect(boss, skin_hi, (cx + 12, leg_top, 4, 20))
        pygame.draw.rect(boss, armor, (cx + 8, leg_top + 12, 22, 6))  # 膝甲

        # ==== 身体（宽厚倒三角） ====
        body_top = 42
        body_w = 80
        pygame.draw.rect(boss, skin, (cx - body_w // 2, body_top, body_w, 55))
        # 身体明暗
        pygame.draw.rect(boss, skin_hi, (cx - body_w // 2, body_top, body_w, 4))  # 顶部高光
        pygame.draw.rect(boss, skin_lo, (cx - body_w // 2, body_top + 48, body_w, 7))  # 底部阴影

        # ==== 胸甲（中央方形护心镜） ====
        plate_w, plate_h = 36, 30
        plate_x = cx - plate_w // 2
        plate_y = body_top + 8
        pygame.draw.rect(boss, armor, (plate_x, plate_y, plate_w, plate_h))
        pygame.draw.rect(boss, armor_hi, (plate_x, plate_y, plate_w, 3))  # 上边高光
        pygame.draw.rect(boss, armor_lo, (plate_x, plate_y + plate_h - 3, plate_w, 3))  # 下边阴影
        pygame.draw.rect(boss, dark, (plate_x, plate_y, plate_w, plate_h), 1)  # 描边
        # 护心镜纹路
        if dl >= 2:
            pygame.draw.line(boss, armor_hi, (plate_x + 4, plate_y + 8), (plate_x + plate_w - 4, plate_y + 8), 1)
            pygame.draw.line(boss, armor_hi, (plate_x + 4, plate_y + 20), (plate_x + plate_w - 4, plate_y + 20), 1)
            pygame.draw.rect(boss, gold, (cx - 3, plate_y + 12, 6, 6))  # 中央符文
        if dl >= 3:
            pygame.draw.rect(boss, (180, 150, 80), (cx - 2, plate_y + 13, 4, 1))
            pygame.draw.rect(boss, (180, 150, 80), (cx - 1, plate_y + 15, 2, 1))

        # ==== 腰带（骷髅扣） ====
        belt_y = body_top + 42
        pygame.draw.rect(boss, armor_lo, (cx - body_w // 2, belt_y, body_w, 8))
        pygame.draw.rect(boss, armor, (cx - body_w // 2, belt_y, body_w, 2))
        # 骷髅扣
        pygame.draw.rect(boss, bone, (cx - 6, belt_y, 12, 8))
        pygame.draw.rect(boss, dark, (cx - 3, belt_y + 2, 2, 2))  # 左眼窝
        pygame.draw.rect(boss, dark, (cx + 1, belt_y + 2, 2, 2))  # 右眼窝
        pygame.draw.rect(boss, dark, (cx - 1, belt_y + 5, 2, 2))  # 嘴
        if dl >= 2:
            pygame.draw.rect(boss, (220, 210, 180), (cx - 5, belt_y + 1, 3, 1))  # 骨高光
        # 腰带下垂流苏
        for fx in range(cx - 30, cx + 31, 8):
            pygame.draw.rect(boss, armor_lo, (fx, belt_y + 8, 3, _r.randint(6, 12)))

        # ==== 肩甲（大型弧形+尖刺） ====
        # 左肩
        pygame.draw.ellipse(boss, armor, (cx - body_w // 2 - 8, body_top - 4, 26, 22))
        pygame.draw.ellipse(boss, armor_hi, (cx - body_w // 2 - 6, body_top - 2, 20, 6))
        pygame.draw.ellipse(boss, armor_lo, (cx - body_w // 2 - 8, body_top + 10, 26, 6))
        # 左肩尖刺
        pygame.draw.polygon(boss, armor_lo, [(cx - body_w // 2 - 4, body_top - 8), (cx - body_w // 2 - 2, body_top - 14), (cx - body_w // 2, body_top - 8)])
        # 右肩
        pygame.draw.ellipse(boss, armor, (cx + body_w // 2 - 18, body_top - 4, 26, 22))
        pygame.draw.ellipse(boss, armor_hi, (cx + body_w // 2 - 16, body_top - 2, 20, 6))
        pygame.draw.ellipse(boss, armor_lo, (cx + body_w // 2 - 18, body_top + 10, 26, 6))
        # 右肩尖刺
        pygame.draw.polygon(boss, armor_lo, [(cx + body_w // 2 + 4, body_top - 8), (cx + body_w // 2 + 2, body_top - 14), (cx + body_w // 2, body_top - 8)])
        if dl >= 2:
            # 肩甲铆钉
            for sx in (cx - body_w // 2 - 2, cx + body_w // 2 - 4):
                pygame.draw.circle(boss, armor_hi, (sx, body_top + 2), 2)
                pygame.draw.circle(boss, (180, 160, 120), (sx - 1, body_top + 1), 1)

        # ==== 手臂（长臂垂至膝下） ====
        arm_top = body_top + 6
        # 左臂
        pygame.draw.rect(boss, skin, (cx - body_w // 2 - 6, arm_top, 14, 55))
        pygame.draw.rect(boss, skin_lo, (cx - body_w // 2 - 6, arm_top, 4, 55))
        pygame.draw.rect(boss, skin_hi, (cx - body_w // 2 + 2, arm_top, 3, 40))
        # 臂甲环
        pygame.draw.rect(boss, armor, (cx - body_w // 2 - 7, arm_top + 20, 16, 5))
        pygame.draw.rect(boss, armor_hi, (cx - body_w // 2 - 7, arm_top + 20, 16, 1))
        # 左拳
        pygame.draw.rect(boss, skin, (cx - body_w // 2 - 8, arm_top + 52, 16, 12))
        pygame.draw.rect(boss, skin_lo, (cx - body_w // 2 - 8, arm_top + 58, 16, 6))

        # 右臂
        pygame.draw.rect(boss, skin, (cx + body_w // 2 - 8, arm_top, 14, 55))
        pygame.draw.rect(boss, skin_lo, (cx + body_w // 2 + 2, arm_top, 4, 55))
        pygame.draw.rect(boss, skin_hi, (cx + body_w // 2 - 4, arm_top, 3, 40))
        # 臂甲环
        pygame.draw.rect(boss, armor, (cx + body_w // 2 - 9, arm_top + 20, 16, 5))
        pygame.draw.rect(boss, armor_hi, (cx + body_w // 2 - 9, arm_top + 20, 16, 1))
        # 右拳
        pygame.draw.rect(boss, skin, (cx + body_w // 2 - 8, arm_top + 52, 16, 12))
        pygame.draw.rect(boss, skin_lo, (cx + body_w // 2 - 8, arm_top + 58, 16, 6))

        # ==== 项链/珠串 ====
        pygame.draw.rect(boss, gold, (cx - 20, body_top + 2, 40, 3))
        pygame.draw.circle(boss, gold, (cx, body_top + 5), 4)
        if dl >= 2:
            pygame.draw.circle(boss, (180, 150, 80), (cx, body_top + 5), 2)
            for bx in (cx - 15, cx - 8, cx + 8, cx + 15):
                pygame.draw.circle(boss, gold, (bx, body_top + 3), 2)

        # ==== 双头 ====
        head_y = 4
        head_w = 22
        head_h = 30
        gap = 4
        # 左头
        lx = cx - head_w - gap // 2
        pygame.draw.rect(boss, skin, (lx, head_y, head_w, head_h))
        # 头盔/冠帽
        pygame.draw.rect(boss, armor, (lx, head_y, head_w, 10))
        pygame.draw.rect(boss, armor_hi, (lx, head_y, head_w, 2))
        pygame.draw.circle(boss, gold, (lx + head_w // 2, head_y - 1), 3)  # 顶珠
        if dl >= 2:
            pygame.draw.circle(boss, (180, 150, 80), (lx + head_w // 2, head_y - 1), 2)
        # 头盔布帘
        pygame.draw.rect(boss, armor_lo, (lx - 1, head_y + 8, head_w + 2, 6))
        # 胡须
        pygame.draw.rect(boss, beard, (lx + 2, head_y + 12, head_w - 4, 14))
        if dl >= 2:
            pygame.draw.rect(boss, (165, 170, 155), (lx + 4, head_y + 13, head_w - 8, 2))
        # 青蓝眼
        pygame.draw.rect(boss, eye, (lx + 6, head_y + 10, 4, 3))
        pygame.draw.rect(boss, eye_hi, (lx + 7, head_y + 10, 2, 1))
        if dl >= 3:
            pygame.draw.rect(boss, (40, 100, 100), (lx + 6, head_y + 13, 4, 1))  # 眼下影

        # 右头
        rx = cx + gap // 2
        pygame.draw.rect(boss, skin, (rx, head_y, head_w, head_h))
        # 头盔/冠帽
        pygame.draw.rect(boss, armor, (rx, head_y, head_w, 10))
        pygame.draw.rect(boss, armor_hi, (rx, head_y, head_w, 2))
        pygame.draw.circle(boss, gold, (rx + head_w // 2, head_y - 1), 3)  # 顶珠
        if dl >= 2:
            pygame.draw.circle(boss, (180, 150, 80), (rx + head_w // 2, head_y - 1), 2)
        # 头盔布帘
        pygame.draw.rect(boss, armor_lo, (rx - 1, head_y + 8, head_w + 2, 6))
        # 胡须
        pygame.draw.rect(boss, beard, (rx + 2, head_y + 12, head_w - 4, 14))
        if dl >= 2:
            pygame.draw.rect(boss, (165, 170, 155), (rx + 4, head_y + 13, head_w - 8, 2))
        # 青蓝眼
        pygame.draw.rect(boss, eye, (rx + 12, head_y + 10, 4, 3))
        pygame.draw.rect(boss, eye_hi, (rx + 13, head_y + 10, 2, 1))
        if dl >= 3:
            pygame.draw.rect(boss, (40, 100, 100), (rx + 12, head_y + 13, 4, 1))

        # ==== 精细度2+: 整体装甲接缝+铆钉 ====
        if dl >= 2:
            # 胸甲接缝
            pygame.draw.line(boss, skin_lo, (cx - body_w // 2, body_top + 20), (cx - plate_x, body_top + 20), 1)
            pygame.draw.line(boss, skin_lo, (cx + plate_w, body_top + 20), (cx + body_w // 2, body_top + 20), 1)
            # 手臂铆钉
            for ay in (arm_top + 10, arm_top + 35):
                pygame.draw.circle(boss, armor_hi, (cx - body_w // 2 + 1, ay), 1)
                pygame.draw.circle(boss, armor_hi, (cx + body_w // 2 - 1, ay), 1)

        # ==== 精细度3: 磨损+裂纹+额外细节 ====
        if dl >= 3:
            # 胸甲裂纹
            pygame.draw.line(boss, dark, (plate_x + 8, plate_y + 4), (plate_x + 12, plate_y + 12), 1)
            pygame.draw.line(boss, dark, (plate_x + 12, plate_y + 12), (plate_x + 10, plate_y + 20), 1)
            # 肩甲锈蚀
            pygame.draw.rect(boss, (60, 50, 35), (cx - body_w // 2 - 4, body_top + 2, 3, 2))
            pygame.draw.rect(boss, (60, 50, 35), (cx + body_w // 2 + 1, body_top + 2, 3, 2))
            # 眼部外发光
            pygame.draw.rect(boss, (40, 120, 115), (lx + 5, head_y + 9, 6, 1))
            pygame.draw.rect(boss, (40, 120, 115), (rx + 11, head_y + 9, 6, 1))

        self.sprites["boss"] = boss

        # Boss受伤闪烁版本
        boss_hurt = boss.copy()
        hurt_overlay = pygame.Surface((w, h), pygame.SRCALPHA)
        hurt_overlay.fill((255, 100, 100, 120))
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
        # 精细度2+: 增加草地和裂纹细节
        if self.detail_level >= 2:
            for i in range(tile // 4):
                if i % 3 == 0:
                    pygame.draw.rect(ground, (50, 120, 30), (i*4+1, 0, 2, 4))
                    pygame.draw.rect(ground, (70, 140, 40), (i*4+2, 0, 1, 3))
            for i in range(3):
                import random as _r
                _r.seed(i * 100 + 7)
                cx = _r.randint(4, tile-6)
                cy = _r.randint(6, tile-6)
                pygame.draw.line(ground, (80, 50, 20), (cx, cy), (cx+3, cy+2), 1)
        # 精细度3: 增加小石子和颜色变化
        if self.detail_level >= 3:
            for i in range(6):
                import random as _r
                _r.seed(i * 50 + 13)
                cx = _r.randint(2, tile-4)
                cy = _r.randint(8, tile-4)
                pygame.draw.circle(ground, (90, 60, 25), (cx, cy), 1)
            pygame.draw.rect(ground, (130, 90, 35), (0, 3, tile, 1))
        self.sprites["ground"] = ground
        
        # 金属平台
        platform = pygame.Surface((tile, tile))
        platform.fill(GRAY)
        pygame.draw.rect(platform, DARK_GRAY, (0, 0, tile, 2))
        pygame.draw.rect(platform, LIGHT_GRAY, (0, 2, tile, 4))
        pygame.draw.rect(platform, DARK_GRAY, (0, tile-2, tile, 2))
        for i in range(tile//8):
            pygame.draw.line(platform, DARK_GRAY, (i*8, 0), (i*8, tile))
        # 精细度2+: 增加铆钉细节
        if self.detail_level >= 2:
            for i in range(2):
                for j in range(2):
                    rx = 6 + i * 18
                    ry = 8 + j * 16
                    pygame.draw.circle(platform, (100, 100, 100), (rx, ry), 2)
                    pygame.draw.circle(platform, (160, 160, 160), (rx-1, ry-1), 1)
        # 精细度3: 增加磨损痕迹
        if self.detail_level >= 3:
            pygame.draw.line(platform, (140, 140, 140), (4, 6), (tile-4, 6), 1)
            pygame.draw.line(platform, (120, 120, 120), (8, tile-4), (20, tile-4), 1)
        self.sprites["platform"] = platform
    
    def _scale_sprites(self):
        """将所有精灵统一放大 SPRITE_SCALE 倍，并裁剪底部透明空白"""
        scale = SPRITE_SCALE
        # 角色精灵需要裁剪底部空白（防止视觉悬浮）
        trim_keys = {"player_stand", "player_idle", "player_run1", "player_run2",
                     "player_run3", "player_run4", "player_jump", "player_fall",
                     "player_dead", "player_prone",
                     "enemy_soldier", "enemy_turret", "enemy_runner",
                     "enemy_flyer", "enemy_sniper", "enemy_heavy"}
        keys_to_scale = ["player_stand", "player_idle", "player_run1", "player_run2",
                        "player_run3", "player_run4", "player_jump", "player_fall",
                        "player_dead", "player_prone",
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
                # 精细度增强（在放大前应用，效果更好）
                img = self._enhance_sprite(img)
                w = int(img.get_width() * scale)
                h = int(img.get_height() * scale)
                scaled = pygame.transform.scale(img, (w, h))
                # 裁剪底部透明空白，让角色脚部紧贴 rect 底边
                if key in trim_keys:
                    scaled = self._trim_bottom(scaled)
                self.sprites[key] = scaled
        # 爆炸帧也放大
        if "explosion" in self.sprites:
            scaled_frames = []
            for img in self.sprites["explosion"]:
                w = int(img.get_width() * scale)
                h = int(img.get_height() * scale)
                scaled_frames.append(pygame.transform.scale(img, (w, h)))
            self.sprites["explosion"] = scaled_frames

    def _enhance_sprite(self, surf):
        """根据精细度等级增强精灵绘制"""
        if self.detail_level <= 1:
            return surf
        # 中等以上：添加边缘描边
        if self.detail_level >= 2:
            surf = self._add_edge_outline(surf)
        # 精细：添加渐变阴影和高光
        if self.detail_level >= 3:
            surf = self._add_shading(surf)
        return surf

    def _add_edge_outline(self, surf):
        """为精灵添加1px深色边缘描边（不改变尺寸）"""
        w, h = surf.get_width(), surf.get_height()
        if w < 4 or h < 4:
            return surf
        mask = pygame.mask.from_surface(surf)
        result = surf.copy()
        outline_color = (15, 15, 25)
        for y in range(h):
            for x in range(w):
                if mask.get_at((x, y)):
                    is_edge = False
                    for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                        nx, ny = x + dx, y + dy
                        if nx < 0 or nx >= w or ny < 0 or ny >= h or not mask.get_at((nx, ny)):
                            is_edge = True
                            break
                    if is_edge:
                        r, g, b, a = surf.get_at((x, y))
                        result.set_at((x, y), (max(0, r - 50), max(0, g - 50), max(0, b - 50), a))
        return result

    def _add_shading(self, surf):
        """添加垂直渐变阴影（上亮下暗）和水平高光"""
        w, h = surf.get_width(), surf.get_height()
        if w < 4 or h < 4:
            return surf
        mask = pygame.mask.from_surface(surf)
        result = surf.copy()
        for y in range(h):
            t = y / max(1, h - 1)  # 0=顶, 1=底
            for x in range(w):
                if mask.get_at((x, y)):
                    r, g, b, a = surf.get_at((x, y))
                    # 垂直阴影：底部变暗
                    shade = int((t - 0.4) * 35)
                    if shade > 0:
                        r = max(0, r - shade)
                        g = max(0, g - shade)
                        b = max(0, b - shade)
                    # 顶部高光
                    elif t < 0.25:
                        hl = int((0.25 - t) * 60)
                        r = min(255, r + hl)
                        g = min(255, g + hl)
                        b = min(255, b + hl)
                    result.set_at((x, y), (r, g, b, a))
        return result

    def _trim_bottom(self, surf):
        """裁剪 Surface 底部的透明像素，使内容紧贴底边"""
        w, h = surf.get_width(), surf.get_height()
        mask = pygame.mask.from_surface(surf)
        bottom = h - 1
        found = False
        for y in range(h - 1, -1, -1):
            for x in range(w):
                if mask.get_at((x, y)):
                    bottom = y
                    found = True
                    break
            if found:
                break
        trim = h - 1 - bottom
        if trim > 0:
            new_h = bottom + 1
            trimmed = pygame.Surface((w, new_h), pygame.SRCALPHA)
            trimmed.blit(surf, (0, 0))
            return trimmed
        return surf
    
    def get(self, name):
        """获取素材"""
        return self.sprites.get(name)
