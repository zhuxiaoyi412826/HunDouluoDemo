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
        self._load_beast_spritesheet()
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
        
        # 趴下帧（较宽较矮）— 战术匍匐姿势，2帧呼吸动画
        pw, ph = 56, 22
        prone1 = pygame.Surface((pw, ph), pygame.SRCALPHA)
        self._draw_soldier_prone(prone1, pw, ph, breath=False)
        self.sprites["player_prone"] = prone1
        prone2 = pygame.Surface((pw, ph), pygame.SRCALPHA)
        self._draw_soldier_prone(prone2, pw, ph, breath=True)
        self.sprites["player_prone2"] = prone2
    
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
        if dl >= 4 and not dead:
            # 极致：护目镜LED发光 + 面部伤疤 + 耳机通讯器
            pygame.draw.rect(surf, (0, 255, 100), (cx-2, head_y + breath_off + 3, 1, 1))
            pygame.draw.rect(surf, (0, 255, 100), (cx+2, head_y + breath_off + 3, 1, 1))
            pygame.draw.rect(surf, (255, 50, 50), (cx+4, head_y + breath_off + 5, 2, 1))  # 伤疤
            pygame.draw.rect(surf, (60, 60, 70), (cx-7, head_y + breath_off + 3, 2, 3))   # 耳机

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
        if dl >= 4 and not dead:
            # 极致：胸口战术挂件 + 臂章 + 防弹插板接缝
            pygame.draw.rect(surf, (50, 50, 55), (cx-5, body_top+2, 10, 8))  # 防弹插板
            pygame.draw.line(surf, (80, 80, 85), (cx, body_top+2), (cx, body_top+10), 1)  # 接缝
            pygame.draw.rect(surf, (200, 180, 0), (cx-5, body_top+4, 3, 2))  # 臂章
            pygame.draw.rect(surf, (255, 220, 0), (cx-4, body_top+4, 1, 1))  # 臂章星
            pygame.draw.rect(surf, (30, 30, 35), (cx+3, body_top+5, 2, 3))   # 手雷
            pygame.draw.rect(surf, (60, 60, 65), (cx+3, body_top+5, 1, 1))   # 手雷高光

        # 手臂已移除 — 由player.py中根据aim_angle动态绘制旋转手臂+枪管

        # 腿部 — 4帧奔跑每帧差异极大（大跨步+高抬膝）
        # 关键：所有帧的靴子底部都到 y=47（leg_top+18），确保高度一致不闪烁
        leg_top = body_top + 15  # = 29
        if run_frame == 1:
            # 帧1：左腿大幅前迈高抬膝，右腿向后蹬直
            # 左腿（前腿）：高抬膝，大腿水平，小腿垂直
            pygame.draw.rect(surf, pants, (cx+1, leg_top, 6, 5))       # 大腿水平前伸
            pygame.draw.rect(surf, pants, (cx+1, leg_top+4, 5, 6))     # 小腿垂直下弯
            pygame.draw.rect(surf, boots, (cx+1, leg_top+9, 7, 3))     # 左脚（悬空）
            # 右腿（后腿）：向后蹬直，脚贴地
            pygame.draw.rect(surf, pants, (cx-9, leg_top+2, 5, 14))    # 右腿后蹬伸直
            pygame.draw.rect(surf, boots, (cx-10, leg_top+15, 7, 3))   # 右脚贴地
            boots_y = leg_top + 15
        elif run_frame == 2:
            # 帧2：过渡 — 左脚下落着地，右腿提膝前迈
            # 左腿（前腿）：下落着地
            pygame.draw.rect(surf, pants, (cx-2, leg_top+4, 5, 12))    # 左腿下落
            pygame.draw.rect(surf, boots, (cx-3, leg_top+15, 7, 3))    # 左脚着地
            # 右腿（后腿）：提膝前迈（中等高度）
            pygame.draw.rect(surf, pants, (cx+3, leg_top+2, 5, 8))     # 右腿前提
            pygame.draw.rect(surf, boots, (cx+3, leg_top+9, 7, 3))     # 右脚（悬空）
            # 补充底部像素保持高度一致
            pygame.draw.rect(surf, boots, (cx-3, leg_top+15, 7, 3))
            boots_y = leg_top + 15
        elif run_frame == 3:
            # 帧3：右腿大幅前迈高抬膝，左腿向后蹬直
            # 右腿（前腿）：高抬膝
            pygame.draw.rect(surf, pants, (cx+1, leg_top, 6, 5))       # 大腿水平前伸
            pygame.draw.rect(surf, pants, (cx+1, leg_top+4, 5, 6))     # 小腿垂直下弯
            pygame.draw.rect(surf, boots, (cx+1, leg_top+9, 7, 3))     # 右脚（悬空）
            # 左腿（后腿）：向后蹬直
            pygame.draw.rect(surf, pants, (cx-9, leg_top+2, 5, 14))    # 左腿后蹬伸直
            pygame.draw.rect(surf, boots, (cx-10, leg_top+15, 7, 3))   # 左脚贴地
            boots_y = leg_top + 15
        elif run_frame == 4:
            # 帧4：过渡 — 右脚下落着地，左腿提膝前迈
            # 右腿（前腿）：下落着地
            pygame.draw.rect(surf, pants, (cx-2, leg_top+4, 5, 12))    # 右腿下落
            pygame.draw.rect(surf, boots, (cx-3, leg_top+15, 7, 3))    # 右脚着地
            # 左腿（后腿）：提膝前迈
            pygame.draw.rect(surf, pants, (cx+3, leg_top+2, 5, 8))     # 左腿前提
            pygame.draw.rect(surf, boots, (cx+3, leg_top+9, 7, 3))     # 左脚（悬空）
            # 补充底部像素保持高度一致
            pygame.draw.rect(surf, boots, (cx-3, leg_top+15, 7, 3))
            boots_y = leg_top + 15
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
        # 中等+: 裤腿侧阴影 + 靴底（跟随实际腿位置）
        if dl >= 2 and not dead:
            if run_frame in (1, 3):
                # 奔跑帧：后腿阴影
                pygame.draw.rect(surf, pants_lo, (cx-9, leg_top+2, 1, 14))
                pygame.draw.rect(surf, boots_lo, (cx-10, boots_y+2, 7, 1))
            elif run_frame in (2, 4):
                # 过渡帧：着地腿阴影
                pygame.draw.rect(surf, pants_lo, (cx-2, leg_top+4, 1, 12))
                pygame.draw.rect(surf, boots_lo, (cx-3, boots_y+2, 7, 1))
            else:
                pygame.draw.rect(surf, pants_lo, (cx-5, leg_top, 1, 12))
                pygame.draw.rect(surf, pants_lo, (cx+5, leg_top, 1, 12))
                pygame.draw.rect(surf, boots_lo, (cx-5, boots_y+2, 6, 1))
                pygame.draw.rect(surf, boots_lo, (cx+1, boots_y+2, 6, 1))
        # 精细: 护膝
        if dl >= 3 and not dead:
            pygame.draw.rect(surf, (90, 90, 90), (cx-5, leg_top+6, 5, 2))
            pygame.draw.rect(surf, (90, 90, 90), (cx+1, leg_top+6, 5, 2))
        # 极致: 靴底纹路 + 裤腿口袋 + 肌肉线条
        if dl >= 4 and not dead:
            if run_frame == 0 and not jump and not fall and not breath:
                # 站立时绘制靴底防滑纹
                pygame.draw.rect(surf, (40, 25, 10), (cx-5, leg_top+15, 6, 1))
                pygame.draw.rect(surf, (40, 25, 10), (cx+1, leg_top+15, 6, 1))
                # 裤腿侧袋
                pygame.draw.rect(surf, (35, 35, 100), (cx-6, leg_top+4, 2, 4))
                pygame.draw.rect(surf, (35, 35, 100), (cx+5, leg_top+4, 2, 4))
                # 大腿肌肉线
                pygame.draw.line(surf, (40, 40, 120), (cx-4, leg_top+1), (cx-4, leg_top+8), 1)
                pygame.draw.line(surf, (40, 40, 120), (cx+3, leg_top+1), (cx+3, leg_top+8), 1)
    
    def _draw_soldier_prone(self, surf, w, h, breath=False):
        """绘制趴下姿态的像素士兵 — 战术匍匐姿势匹配参考图
        人物平趴在地，双手前伸持枪，双腿向后伸直，头朝右"""
        # 颜色 — 深色战术装备风格
        skin = (255, 200, 150)
        skin_dark = (220, 170, 120)
        skin_hi = (255, 220, 180)
        gear = (25, 28, 35)        # 深色战术衣
        gear_hi = (45, 50, 60)     # 高光
        gear_dark = (15, 17, 22)   # 阴影
        pants = (20, 22, 30)       # 战术裤
        boots = (15, 15, 18)       # 靴子
        hair = (35, 25, 15)        # 黑发
        accent = (0, 200, 220)     # 青色科技点缀
        gun_body = (50, 52, 58)
        gun_dark = (30, 32, 38)
        gun_hi = (90, 92, 100)

        dl = self.detail_level
        # 呼吸动画：body_y 微微上抬1px
        body_y = 7 if not breath else 6

        # === 后腿（左侧，向后伸直贴地）===
        # 大腿
        pygame.draw.rect(surf, pants, (2, body_y + 2, 14, 5))
        if dl >= 2:
            pygame.draw.rect(surf, (35, 38, 48), (2, body_y + 2, 14, 1))
        # 小腿
        pygame.draw.rect(surf, pants, (0, body_y + 3, 8, 5))
        # 靴子
        pygame.draw.rect(surf, boots, (0, body_y + 6, 8, 3))
        if dl >= 2:
            pygame.draw.rect(surf, (25, 25, 28), (0, body_y + 6, 8, 1))

        # === 前腿（稍偏上，交错效果）===
        pygame.draw.rect(surf, pants, (10, body_y + 1, 16, 5))
        if dl >= 2:
            pygame.draw.rect(surf, (35, 38, 48), (10, body_y + 1, 16, 1))
        # 前腿靴
        pygame.draw.rect(surf, boots, (8, body_y + 4, 8, 3))

        # === 身体（水平躯干）===
        body_x = 14
        body_w = 26
        pygame.draw.rect(surf, gear, (body_x, body_y, body_w, 8))
        if dl >= 2:
            pygame.draw.rect(surf, gear_hi, (body_x, body_y, body_w, 1))    # 上边高光
            pygame.draw.rect(surf, gear_dark, (body_x, body_y + 7, body_w, 1))  # 下边阴影
        # 青色臂章/设备点缀（左肩处）
        if dl >= 2:
            pygame.draw.rect(surf, accent, (body_x + 2, body_y + 2, 3, 2))
        # 腰带
        pygame.draw.rect(surf, (40, 35, 25), (body_x + 14, body_y + 4, body_w - 14, 2))
        if dl >= 3:
            pygame.draw.rect(surf, (60, 55, 40), (body_x + 14, body_y + 4, body_w - 14, 1))

        # === 双手前伸持枪 ===
        # 上臂（从身体伸出）
        pygame.draw.rect(surf, gear, (body_x + body_w - 2, body_y + 1, 8, 3))
        pygame.draw.rect(surf, gear, (body_x + body_w - 2, body_y + 4, 8, 3))
        # 手（皮肤色）
        pygame.draw.rect(surf, skin, (body_x + body_w + 5, body_y + 1, 4, 3))
        pygame.draw.rect(surf, skin, (body_x + body_w + 5, body_y + 4, 4, 3))
        if dl >= 2:
            pygame.draw.rect(surf, skin_dark, (body_x + body_w + 5, body_y + 3, 4, 1))

        # === 枪（双手前方，朝右伸出）===
        gun_x = body_x + body_w + 8
        gun_y = body_y + 2
        # 枪身主体
        pygame.draw.rect(surf, gun_body, (gun_x, gun_y, 14, 4))
        if dl >= 2:
            pygame.draw.rect(surf, gun_hi, (gun_x, gun_y, 14, 1))     # 上边高光
            pygame.draw.rect(surf, gun_dark, (gun_x, gun_y + 3, 14, 1))  # 下边阴影
        # 枪管
        pygame.draw.rect(surf, gun_dark, (gun_x + 14, gun_y + 1, 6, 2))
        # 青色能量条（枪身上方）
        if dl >= 2:
            pygame.draw.rect(surf, accent, (gun_x + 2, gun_y, 8, 1))
        # 弹匣（下方凸出）
        pygame.draw.rect(surf, gun_dark, (gun_x + 4, gun_y + 4, 4, 3))
        # 枪口
        if dl >= 3:
            pygame.draw.rect(surf, (100, 100, 100), (gun_x + 19, gun_y + 1, 1, 2))
        if dl >= 4:
            # 极致：枪口火焰预览 + 瞄准镜 + 枪身刻线
            pygame.draw.rect(surf, (255, 200, 0), (gun_x + 20, gun_y + 1, 1, 1))  # 枪口火光
            pygame.draw.rect(surf, (40, 50, 60), (gun_x + 6, gun_y - 2, 4, 2))    # 瞄准镜
            pygame.draw.rect(surf, (80, 120, 160), (gun_x + 7, gun_y - 2, 2, 1))  # 镜片
            pygame.draw.line(surf, (30, 32, 38), (gun_x + 2, gun_y + 2), (gun_x + 12, gun_y + 2), 1)  # 刻线

        # === 头部（右侧，侧面趴着）===
        head_x = body_x + body_w - 4
        head_y = body_y - 4
        # 脸
        pygame.draw.ellipse(surf, skin, (head_x, head_y, 12, 9))
        if dl >= 2:
            pygame.draw.rect(surf, skin_hi, (head_x + 1, head_y + 1, 4, 2))
        # 头发（上方）
        pygame.draw.rect(surf, hair, (head_x, head_y, 12, 4))
        # 马尾（向后垂下）
        pygame.draw.rect(surf, hair, (head_x - 4, head_y + 2, 5, 6))
        if dl >= 2:
            pygame.draw.rect(surf, (50, 40, 25), (head_x - 4, head_y + 2, 5, 1))
        # 眼睛（朝右看）
        pygame.draw.rect(surf, (20, 20, 20), (head_x + 7, head_y + 4, 2, 2))
        if dl >= 2:
            pygame.draw.rect(surf, (60, 80, 100), (head_x + 7, head_y + 4, 1, 1))
        # 头巾/发带
        pygame.draw.rect(surf, (80, 30, 30), (head_x, head_y + 3, 12, 1))
        if dl >= 4:
            # 极致：面部细节 + 战术耳机 + 汗珠
            pygame.draw.rect(surf, (40, 30, 20), (head_x + 4, head_y + 6, 1, 1))  # 鼻孔
            pygame.draw.rect(surf, (100, 50, 50), (head_x + 9, head_y + 6, 1, 1)) # 嘴角
            pygame.draw.rect(surf, (50, 50, 60), (head_x - 1, head_y + 3, 2, 3))  # 耳机
            pygame.draw.rect(surf, (0, 200, 220), (head_x, head_y + 4, 1, 1))     # 耳机LED

        # === 地面阴影 ===
        if dl >= 2:
            shadow = pygame.Surface((w, 3), pygame.SRCALPHA)
            pygame.draw.ellipse(shadow, (0, 0, 0, 60), (4, 0, w - 8, 3))
            surf.blit(shadow, (0, h - 3))
        if dl >= 4:
            # 极致：身体周围尘土 + 装备反光
            for dx in range(0, w, 8):
                pygame.draw.rect(surf, (60, 50, 35), (dx + 1, h - 5, 1, 1))
            pygame.draw.rect(surf, (255, 255, 200), (body_x + 3, body_y + 1, 1, 1))  # 装备反光
    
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
        # 极致：炮管散热孔 + 红外瞄准器 + 弹链
        if self.detail_level >= 4:
            for ry in range(4, 12, 3):
                pygame.draw.rect(turret, (30, 30, 30), (15, ry, 6, 1))  # 散热孔
            pygame.draw.rect(turret, (255, 0, 0), (20, 3, 2, 1))  # 红外瞄准
            pygame.draw.rect(turret, (180, 160, 40), (6, 28, 2, 1))  # 弹链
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
        # 极致：蒸汽阀门 + 排气管 + 肩刺
        if self.detail_level >= 4:
            pygame.draw.circle(heavy, (100, 100, 110), (8, 16), 2)   # 肩刺
            pygame.draw.circle(heavy, (150, 150, 160), (8, 16), 1)
            pygame.draw.circle(heavy, (100, 100, 110), (35, 16), 2)
            pygame.draw.circle(heavy, (150, 150, 160), (35, 16), 1)
            pygame.draw.rect(heavy, (60, 60, 70), (30, 6, 3, 8))     # 排气管
            pygame.draw.rect(heavy, (100, 100, 110), (30, 6, 3, 1))
            pygame.draw.rect(heavy, (200, 200, 200), (31, 14, 1, 1)) # 蒸汽
            pygame.draw.rect(heavy, (180, 180, 180), (33, 12, 1, 1))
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
        if dl >= 4:
            # 极致：纹身 + 刀鞘 + 眼神光
            pygame.draw.rect(surf, (200, 50, 50), (cx-4, body_top+6, 2, 1))  # 纹身
            pygame.draw.rect(surf, (150, 40, 40), (cx-3, body_top+7, 1, 1))
            pygame.draw.rect(surf, (60, 50, 30), (cx+4, body_top+8, 2, 5))   # 刀鞘
            pygame.draw.rect(surf, (200, 180, 100), (cx+4, body_top+8, 1, 1)) # 刀柄
            pygame.draw.rect(surf, (255, 255, 200), (cx-1, head_y+8, 1, 1))   # 眼神光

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

        # ==== 极致: 符文光效 + 锁链 + 血痕 ====
        if dl >= 4:
            # 胸甲符文发光
            pygame.draw.rect(boss, (255, 200, 0), (cx - 2, plate_y + 14, 4, 2))
            pygame.draw.rect(boss, (255, 240, 100), (cx - 1, plate_y + 14, 2, 1))
            # 左拳锁链
            for cy in range(arm_top + 48, arm_top + 62, 4):
                pygame.draw.rect(boss, (70, 65, 50), (cx - body_w // 2 - 10, cy, 2, 2))
            # 右拳锁链
            for cy in range(arm_top + 48, arm_top + 62, 4):
                pygame.draw.rect(boss, (70, 65, 50), (cx + body_w // 2 + 8, cy, 2, 2))
            # 眼部强光
            pygame.draw.rect(boss, (100, 255, 240), (lx + 7, head_y + 10, 2, 1))
            pygame.draw.rect(boss, (100, 255, 240), (rx + 13, head_y + 10, 2, 1))
            # 胡须细节
            pygame.draw.line(boss, (100, 105, 95), (lx + 4, head_y + 18), (lx + 8, head_y + 22), 1)
            pygame.draw.line(boss, (100, 105, 95), (rx + 4, head_y + 18), (rx + 8, head_y + 22), 1)
            # 腿甲战损
            pygame.draw.rect(boss, (30, 35, 25), (cx - 22, leg_top + 6, 3, 2))
            pygame.draw.rect(boss, (30, 35, 25), (cx + 16, leg_top + 6, 3, 2))

        self.sprites["boss"] = boss

        # Boss受伤闪烁版本
        boss_hurt = boss.copy()
        hurt_overlay = pygame.Surface((w, h), pygame.SRCALPHA)
        hurt_overlay.fill((255, 100, 100, 120))
        boss_hurt.blit(hurt_overlay, (0, 0))
        self.sprites["boss_hurt"] = boss_hurt

        # ==== Boss动画帧 ====
        self._gen_boss_anim_frames(boss, w, h, cx, dl)

    def _gen_boss_anim_frames(self, base_boss, w, h, cx, dl):
        """生成Boss动画帧：行走2帧 + 攻击2帧 + 变身1帧"""
        leg_top = 95
        leg_h = 30
        body_top = 42
        arm_top = body_top + 6

        # --- 行走帧1：左腿前迈，右腿后蹬 ---
        walk1 = base_boss.copy()
        # 擦除原腿部区域
        leg_erase = pygame.Surface((w, leg_h + 5), pygame.SRCALPHA)
        walk1.blit(leg_erase, (0, leg_top), special_flags=pygame.BLEND_RGBA_SUB)
        # 重绘腿部（左腿前迈）
        skin = (74, 93, 63); skin_hi = (107, 123, 91); skin_lo = (47, 58, 40)
        armor = (90, 80, 60); armor_lo = (55, 48, 35)
        pygame.draw.rect(walk1, skin, (cx - 34, leg_top, 18, 30))
        pygame.draw.rect(walk1, skin_lo, (cx - 34, leg_top, 4, 30))
        pygame.draw.rect(walk1, skin_hi, (cx - 22, leg_top, 4, 20))
        pygame.draw.rect(walk1, armor, (cx - 36, leg_top + 12, 22, 6))
        pygame.draw.rect(walk1, skin, (cx + 10, leg_top + 4, 18, 26))
        pygame.draw.rect(walk1, skin_lo, (cx + 24, leg_top + 4, 4, 26))
        pygame.draw.rect(walk1, skin_hi, (cx + 12, leg_top + 4, 4, 16))
        pygame.draw.rect(walk1, armor, (cx + 8, leg_top + 14, 22, 6))
        # 脚部
        pygame.draw.rect(walk1, (30, 25, 15), (cx - 36, leg_top + 27, 22, 4))
        pygame.draw.rect(walk1, (30, 25, 15), (cx + 8, leg_top + 27, 22, 4))
        self.sprites["boss_walk1"] = walk1

        # --- 行走帧2：右腿前迈，左腿后蹬 ---
        walk2 = base_boss.copy()
        walk2.blit(leg_erase, (0, leg_top), special_flags=pygame.BLEND_RGBA_SUB)
        pygame.draw.rect(walk2, skin, (cx - 28, leg_top + 4, 18, 26))
        pygame.draw.rect(walk2, skin_lo, (cx - 28, leg_top + 4, 4, 26))
        pygame.draw.rect(walk2, skin_hi, (cx - 16, leg_top + 4, 4, 16))
        pygame.draw.rect(walk2, armor, (cx - 30, leg_top + 14, 22, 6))
        pygame.draw.rect(walk2, skin, (cx + 16, leg_top, 18, 30))
        pygame.draw.rect(walk2, skin_lo, (cx + 30, leg_top, 4, 30))
        pygame.draw.rect(walk2, skin_hi, (cx + 18, leg_top, 4, 20))
        pygame.draw.rect(walk2, armor, (cx + 14, leg_top + 12, 22, 6))
        pygame.draw.rect(walk2, (30, 25, 15), (cx - 30, leg_top + 27, 22, 4))
        pygame.draw.rect(walk2, (30, 25, 15), (cx + 14, leg_top + 27, 22, 4))
        self.sprites["boss_walk2"] = walk2

        # --- 攻击帧1：双臂前伸（施法姿态）---
        attack1 = base_boss.copy()
        # 擦除原手臂区域
        arm_erase = pygame.Surface((w, 70), pygame.SRCALPHA)
        attack1.blit(arm_erase, (0, arm_top), special_flags=pygame.BLEND_RGBA_SUB)
        # 重绘手臂（向前伸出）
        body_w = 80
        # 左臂前伸
        pygame.draw.rect(attack1, skin, (cx - body_w // 2 - 4, arm_top + 10, 20, 14))
        pygame.draw.rect(attack1, skin_lo, (cx - body_w // 2 - 4, arm_top + 10, 4, 14))
        pygame.draw.rect(attack1, skin_hi, (cx - body_w // 2 + 6, arm_top + 10, 3, 10))
        pygame.draw.rect(attack1, armor, (cx - body_w // 2 - 5, arm_top + 14, 22, 5))
        pygame.draw.rect(attack1, armor, (cx - body_w // 2 - 5, arm_top + 14, 22, 1))
        # 左拳前伸
        pygame.draw.rect(attack1, skin, (cx - body_w // 2 - 10, arm_top + 8, 16, 14))
        pygame.draw.rect(attack1, skin_lo, (cx - body_w // 2 - 10, arm_top + 14, 16, 8))
        # 右臂前伸
        pygame.draw.rect(attack1, skin, (cx + body_w // 2 - 16, arm_top + 10, 20, 14))
        pygame.draw.rect(attack1, skin_lo, (cx + body_w // 2 + 0, arm_top + 10, 4, 14))
        pygame.draw.rect(attack1, skin_hi, (cx + body_w // 2 - 10, arm_top + 10, 3, 10))
        pygame.draw.rect(attack1, armor, (cx + body_w // 2 - 17, arm_top + 14, 22, 5))
        pygame.draw.rect(attack1, armor, (cx + body_w // 2 - 17, arm_top + 14, 22, 1))
        # 右拳前伸
        pygame.draw.rect(attack1, skin, (cx + body_w // 2 - 6, arm_top + 8, 16, 14))
        pygame.draw.rect(attack1, skin_lo, (cx + body_w // 2 - 6, arm_top + 14, 16, 8))
        # 能量球（双拳之间）
        pygame.draw.circle(attack1, (0, 200, 220), (cx, arm_top + 15), 8)
        pygame.draw.circle(attack1, (100, 255, 255), (cx, arm_top + 15), 5)
        pygame.draw.circle(attack1, (255, 255, 255), (cx, arm_top + 15), 2)
        # 眼部发光（攻击时眼睛变红）
        lx = cx - 22 - 2; rx = cx + 2
        head_y = 4
        pygame.draw.rect(attack1, (255, 50, 50), (lx + 6, head_y + 10, 4, 3))
        pygame.draw.rect(attack1, (255, 150, 150), (lx + 7, head_y + 10, 2, 1))
        pygame.draw.rect(attack1, (255, 50, 50), (rx + 12, head_y + 10, 4, 3))
        pygame.draw.rect(attack1, (255, 150, 150), (rx + 13, head_y + 10, 2, 1))
        self.sprites["boss_attack1"] = attack1

        # --- 攻击帧2：双臂高举（咆哮姿态）---
        attack2 = base_boss.copy()
        attack2.blit(arm_erase, (0, arm_top), special_flags=pygame.BLEND_RGBA_SUB)
        # 左臂高举
        pygame.draw.rect(attack2, skin, (cx - body_w // 2 - 6, arm_top - 20, 14, 30))
        pygame.draw.rect(attack2, skin_lo, (cx - body_w // 2 - 6, arm_top - 20, 4, 30))
        pygame.draw.rect(attack2, skin_hi, (cx - body_w // 2 + 2, arm_top - 20, 3, 20))
        pygame.draw.rect(attack2, armor, (cx - body_w // 2 - 7, arm_top - 5, 16, 5))
        pygame.draw.rect(attack2, armor, (cx - body_w // 2 - 7, arm_top - 5, 16, 1))
        # 左拳高举
        pygame.draw.rect(attack2, skin, (cx - body_w // 2 - 8, arm_top - 28, 16, 12))
        pygame.draw.rect(attack2, skin_lo, (cx - body_w // 2 - 8, arm_top - 22, 16, 6))
        # 右臂高举
        pygame.draw.rect(attack2, skin, (cx + body_w // 2 - 8, arm_top - 20, 14, 30))
        pygame.draw.rect(attack2, skin_lo, (cx + body_w // 2 + 2, arm_top - 20, 4, 30))
        pygame.draw.rect(attack2, skin_hi, (cx + body_w // 2 - 4, arm_top - 20, 3, 20))
        pygame.draw.rect(attack2, armor, (cx + body_w // 2 - 9, arm_top - 5, 16, 5))
        pygame.draw.rect(attack2, armor, (cx + body_w // 2 - 9, arm_top - 5, 16, 1))
        # 右拳高举
        pygame.draw.rect(attack2, skin, (cx + body_w // 2 - 8, arm_top - 28, 16, 12))
        pygame.draw.rect(attack2, skin_lo, (cx + body_w // 2 - 8, arm_top - 22, 16, 6))
        # 咆哮能量波（头顶）
        for wy in range(arm_top - 35, arm_top - 25, 2):
            alpha = int(180 * (1 - (arm_top - 25 - wy) / 10))
            pygame.draw.rect(attack2, (255, 200, 0, alpha), (cx - 15, wy, 30, 2))
        # 眼部发光（红色）
        pygame.draw.rect(attack2, (255, 50, 50), (lx + 6, head_y + 10, 4, 3))
        pygame.draw.rect(attack2, (255, 50, 50), (rx + 12, head_y + 10, 4, 3))
        self.sprites["boss_attack2"] = attack2

        # --- 变身帧：全身能量爆发 ---
        transform = base_boss.copy()
        # 全身金色发光覆盖
        glow = pygame.Surface((w, h), pygame.SRCALPHA)
        for ty in range(h):
            alpha = int(80 * (1 - abs(ty - h // 2) / (h // 2)))
            pygame.draw.line(glow, (255, 200, 0, alpha), (0, ty), (w, ty))
        transform.blit(glow, (0, 0))
        # 能量环（身体周围）
        for ring_r in range(50, 75, 8):
            ring_alpha = max(0, 200 - (ring_r - 50) * 8)
            ring_surf = pygame.Surface((w, h), pygame.SRCALPHA)
            pygame.draw.circle(ring_surf, (255, 220, 100, ring_alpha), (cx, h // 2), ring_r, 2)
            transform.blit(ring_surf, (0, 0))
        # 眼部超强发光（金色）
        pygame.draw.rect(transform, (255, 255, 0), (lx + 5, head_y + 9, 6, 4))
        pygame.draw.rect(transform, (255, 255, 0), (rx + 11, head_y + 9, 6, 4))
        pygame.draw.rect(transform, (255, 255, 200), (lx + 6, head_y + 10, 4, 2))
        pygame.draw.rect(transform, (255, 255, 200), (rx + 12, head_y + 10, 4, 2))
        # 头顶能量柱
        for py in range(0, head_y + 5):
            pa = int(150 * (1 - py / (head_y + 5)))
            pygame.draw.rect(transform, (255, 220, 100, pa), (cx - 4, py, 8, 1))
            pygame.draw.rect(transform, (255, 255, 200, pa), (cx - 2, py, 4, 1))
        self.sprites["boss_transform"] = transform
    
    def _load_beast_spritesheet(self):
        """加载Beast角色精灵图集，提取各动画帧"""
        import os
        sheet_path = os.path.join(os.path.dirname(__file__), "beast_spritesheet.png")
        if not os.path.exists(sheet_path):
            return

        sheet = pygame.image.load(sheet_path).convert()
        bg_color = sheet.get_at((5, 5))[:3]
        sheet.set_colorkey(bg_color)

        # 精灵图集行布局（通过像素分析得到）
        rows = [
            # (y_start, y_end, [(x_start, x_end), ...])
            (3, 46, [(20, 50), (66, 103)]),           # Row1: idle/stand (2帧)
            (53, 105, [(8, 62), (70, 121), (131, 166), (175, 222), (234, 269), (278, 325)]),  # Row2: attack (6帧)
            (111, 153, [(9, 40), (61, 90), (108, 139), (152, 189), (204, 240), (257, 287)]),  # Row3: walk (6帧)
            (168, 264, [(9, 43)]),                     # Row4: crawl (1帧，第2个太宽跳过)
            (276, 315, [(2, 46), (58, 117), (129, 174), (185, 245), (264, 307), (318, 354), (365, 430)]),  # Row5: crouch/roll (7帧)
        ]

        # 统一帧高度（取每行实际高度）
        def extract(y_s, y_e, x_s, x_e):
            w = x_e - x_s + 1
            h = y_e - y_s + 1
            surf = pygame.Surface((w, h), pygame.SRCALPHA)
            surf.blit(sheet, (0, 0), (x_s, y_s, w, h))
            return surf

        # idle/stand 帧
        row1 = rows[0]
        self.sprites["beast_stand"] = extract(row1[0], row1[1], *row1[2][0])
        self.sprites["beast_idle"] = extract(row1[0], row1[1], *row1[2][1])

        # run 帧（取Row3的6帧，用前4帧做循环）
        row3 = rows[2]
        for i, (xs, xe) in enumerate(row3[2][:4]):
            self.sprites[f"beast_run{i+1}"] = extract(row3[0], row3[1], xs, xe)

        # attack 帧（取Row2的4帧）
        row2 = rows[1]
        for i, (xs, xe) in enumerate(row2[2][:4]):
            self.sprites[f"beast_attack{i+1}"] = extract(row2[0], row2[1], xs, xe)

        # prone/crawl 帧
        row4 = rows[3]
        self.sprites["beast_prone"] = extract(row4[0], row4[1], *row4[2][0])

        # roll/jump 帧（Row5的第3帧——蜷缩球形）
        row5 = rows[4]
        self.sprites["beast_jump"] = extract(row5[0], row5[1], *row5[2][2])
        self.sprites["beast_fall"] = extract(row5[0], row5[1], *row5[2][4])

        # dead 帧（使用prone帧灰化）
        dead_surf = extract(row4[0], row4[1], *row4[2][0]).copy()
        gray_surf = pygame.Surface(dead_surf.get_size(), pygame.SRCALPHA)
        gray_surf.fill((100, 100, 100, 180))
        dead_surf.blit(gray_surf, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
        self.sprites["beast_dead"] = dead_surf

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

        # 火球（Boss火球技能）
        fb_size = 16
        fireball = pygame.Surface((fb_size, fb_size), pygame.SRCALPHA)
        cx, cy = fb_size // 2, fb_size // 2
        # 外焰（暗红）
        pygame.draw.circle(fireball, (180, 40, 0), (cx, cy), 8)
        # 中焰（橙红）
        pygame.draw.circle(fireball, (255, 100, 0), (cx, cy), 6)
        # 内焰（黄色）
        pygame.draw.circle(fireball, (255, 200, 0), (cx, cy), 4)
        # 核心（白热）
        pygame.draw.circle(fireball, (255, 255, 200), (cx, cy), 2)
        self.sprites["bullet_fireball"] = fireball
    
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
        # 极致：树根 + 苔藓 + 裂缝深度
        if self.detail_level >= 4:
            pygame.draw.rect(ground, (40, 60, 20), (2, 3, 3, 8))  # 苔藓
            pygame.draw.rect(ground, (60, 80, 30), (3, 3, 1, 6))
            pygame.draw.rect(ground, (40, 60, 20), (26, 3, 3, 8))
            pygame.draw.rect(ground, (60, 80, 30), (27, 3, 1, 6))
            pygame.draw.line(ground, (60, 40, 15), (8, 10), (14, 20), 1)  # 深裂缝
            pygame.draw.line(ground, (60, 40, 15), (22, 14), (26, 24), 1)
            pygame.draw.rect(ground, (150, 100, 40), (0, 3, tile, 1))     # 亮边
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
        # 极致：锈迹 + 螺栓 + 警示条
        if self.detail_level >= 4:
            pygame.draw.rect(platform, (100, 70, 30), (2, 10, 4, 3))   # 锈迹
            pygame.draw.rect(platform, (120, 80, 35), (3, 11, 2, 1))
            pygame.draw.rect(platform, (100, 70, 30), (24, 18, 5, 4))
            pygame.draw.rect(platform, (120, 80, 35), (25, 19, 3, 2))
            pygame.draw.circle(platform, (180, 160, 50), (16, tile-6), 1)  # 螺栓
            pygame.draw.rect(platform, (200, 180, 0), (4, tile-8, 6, 1))   # 警示条
            pygame.draw.rect(platform, (200, 180, 0), (20, tile-8, 6, 1))
        self.sprites["platform"] = platform
    
    def _scale_sprites(self):
        """将所有精灵统一放大 SPRITE_SCALE 倍，并裁剪底部透明空白"""
        scale = SPRITE_SCALE
        # 角色精灵需要裁剪底部空白（防止视觉悬浮）
        # 注意：奔跑帧不裁剪 — 各帧底部需保持一致高度，否则高度差会导致on_ground闪烁
        trim_keys = {"player_stand", "player_idle",
                     "player_jump", "player_fall",
                     "player_dead", "player_prone", "player_prone2",
                     "enemy_soldier", "enemy_turret", "enemy_runner",
                     "enemy_flyer", "enemy_sniper", "enemy_heavy"}
        keys_to_scale = ["player_stand", "player_idle", "player_run1", "player_run2",
                        "player_run3", "player_run4", "player_jump", "player_fall",
                        "player_dead", "player_prone", "player_prone2",
                        "enemy_soldier", "enemy_turret", "enemy_runner",
                        "enemy_flyer", "enemy_sniper", "enemy_heavy",
                        "boss", "boss_hurt",
                        "boss_walk1", "boss_walk2",
                        "boss_attack1", "boss_attack2", "boss_transform",
                        "bullet_player", "bullet_laser", "bullet_enemy",
                        "bullet_boss", "bullet_fireball",
                        "beast_stand", "beast_idle",
                        "beast_run1", "beast_run2", "beast_run3", "beast_run4",
                        "beast_attack1", "beast_attack2", "beast_attack3", "beast_attack4",
                        "beast_prone", "beast_jump", "beast_fall", "beast_dead",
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
        # 极致：添加内发光 + 高对比度
        if self.detail_level >= 4:
            surf = self._add_glow(surf)
        return surf

    def _add_glow(self, surf):
        """极致精细度：添加内发光效果和高对比度增强"""
        w, h = surf.get_width(), surf.get_height()
        if w < 4 or h < 4:
            return surf
        mask = pygame.mask.from_surface(surf)
        result = surf.copy()
        for y in range(h):
            for x in range(w):
                if mask.get_at((x, y)):
                    r, g, b, a = surf.get_at((x, y))
                    # 高对比度：亮色更亮，暗色更暗
                    avg = (r + g + b) / 3
                    if avg > 120:
                        r = min(255, r + 15)
                        g = min(255, g + 15)
                        b = min(255, b + 15)
                    elif avg < 60:
                        r = max(0, r - 10)
                        g = max(0, g - 10)
                        b = max(0, b - 10)
                    # 边缘内发光（1px内边缘提亮）
                    is_inner_edge = False
                    for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                        nx, ny = x + dx, y + dy
                        if 0 <= nx < w and 0 <= ny < h and not mask.get_at((nx, ny)):
                            is_inner_edge = True
                            break
                    if is_inner_edge:
                        r = min(255, r + 25)
                        g = min(255, g + 25)
                        b = min(255, b + 25)
                    result.set_at((x, y), (r, g, b, a))
        return result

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
