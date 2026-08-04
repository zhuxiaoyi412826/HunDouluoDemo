"""
魂斗罗风格游戏 - 全局设置
"""

# 屏幕设置
SCREEN_WIDTH = 960
SCREEN_HEIGHT = 640
FPS = 60
TITLE = "魂斗罗 - Contra"
SPRITE_SCALE = 1.6  # 精灵放大比例

# 角色类型
CHAR_BILL = "bill"    # 比尔·雷泽（程序化绘制）
CHAR_BEAST = "beast"  # 野兽（精灵图集）
CHARACTERS = [CHAR_BILL, CHAR_BEAST]

# 物理常量
GRAVITY = 0.96       # 重力降低(1.2/1.25)，延长下落时间1.25倍
PLAYER_SPEED = 6
PLAYER_JUMP = -20    # 跳跃力增加1.25倍(-16*1.25)
MAX_FALL_SPEED = 18
JUMP_CUT_VELOCITY = -6  # 提前松键时减低上升速度，实现可变跳跃高度

# 颜色定义
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
ORANGE = (255, 165, 0)
CYAN = (0, 255, 255)
MAGENTA = (255, 0, 255)
GRAY = (128, 128, 128)
DARK_GRAY = (64, 64, 64)
LIGHT_GRAY = (192, 192, 192)
DARK_GREEN = (0, 100, 0)
BROWN = (139, 69, 19)
DARK_BROWN = (101, 67, 33)
SKY_BLUE = (100, 150, 255)
DARK_SKY = (20, 30, 60)

# 玩家设置
PLAYER_START_LIVES = 3
PLAYER_INVINCIBLE_TIME = 90  # 帧数
PLAYER_MAX_HEALTH = 5

# 武器设置
WEAPON_NORMAL = "normal"
WEAPON_SPREAD = "spread"
WEAPON_MACHINE = "machine"
WEAPON_LASER = "laser"

WEAPON_CONFIG = {
    "normal": {
        "name": "普通枪",
        "damage": 1,
        "cooldown": 15,
        "bullet_speed": 10,
        "bullets_per_shot": 1,
        "spread_angle": 0,
    },
    "spread": {
        "name": "散弹枪 S",
        "damage": 1,
        "cooldown": 25,
        "bullet_speed": 8,
        "bullets_per_shot": 5,
        "spread_angle": 25,
    },
    "machine": {
        "name": "机关枪 M",
        "damage": 1,
        "cooldown": 5,
        "bullet_speed": 12,
        "bullets_per_shot": 1,
        "spread_angle": 0,
    },
    "laser": {
        "name": "激光枪 L",
        "damage": 3,
        "cooldown": 30,
        "bullet_speed": 15,
        "bullets_per_shot": 1,
        "spread_angle": 0,
    },
}

# 子弹大小
BULLET_W = 10
BULLET_H = 6

# 关卡设置
LEVEL_LENGTH = 4800
TILE_SIZE = 32
GROUND_OFFSET_Y = 200  # 地形整体上移约2.5个人物高度（80+120=200，新增1.5个人物高度）

# 水域参数
WATER_GRAVITY = 0.3      # 水中重力
WATER_BUOYANCY = -1.5    # 浮力
WATER_MAX_FALL = 3       # 水中最大下落速度
WATER_SWIM_SPEED = 4     # 水中游泳速度

# 子弹最大存活帧数（防止漏网积累）
BULLET_MAX_LIFE = 180
MAX_PLAYER_BULLETS = 200
MAX_ENEMY_BULLETS = 300

# 敌人设置
ENEMY_TYPES = {
    "soldier": {"health": 2, "speed": 2, "score": 100},
    "turret": {"health": 4, "speed": 0, "score": 200},
    "runner": {"health": 1, "speed": 3.5, "score": 150},
    "flyer": {"health": 2, "speed": 3, "score": 200},
    "sniper": {"health": 2, "speed": 1, "score": 250},   # 狙击兵：站平台精准射击
    "heavy":  {"health": 6, "speed": 1.5, "score": 300},  # 重甲兵：厚血慢移三连发
}

# Boss设置
BOSS_HEALTH = 50
BOSS_SCORE = 5000

# 道具设置
POWERUP_TYPES = ["spread", "machine", "laser", "health", "life"]
POWERUP_SIZE = 40

# 屏幕震动参数
SCREEN_SHAKE_DECAY = 0.85
SCREEN_SHAKE_INTENSITY = 8

# ==== 商店系统 ====
START_GOLD = 500
START_DIAMONDS = 5

SHOP_ITEMS = [
    {"id": "ammo",      "name": "弹药包",       "desc": "切换到机关枪并恢复弹药",           "gold": 25,  "diamond": 0},
    {"id": "medkit",    "name": "急救包",       "desc": "立即恢复3点生命值",               "gold": 30,  "diamond": 0},
    {"id": "food",      "name": "罐头",         "desc": "恢复1点生命值",                   "gold": 22,  "diamond": 0},
    {"id": "water",     "name": "清水",         "desc": "恢复1点生命值",                   "gold": 18,  "diamond": 0},
    {"id": "maxhp",     "name": "生命上限 +2",  "desc": "永久增加生命上限2并回满",         "gold": 70,  "diamond": 0},
    {"id": "speed",     "name": "移速 +15%",   "desc": "永久增加移动速度",               "gold": 80,  "diamond": 0},
    {"id": "damage",    "name": "伤害 +30%",   "desc": "永久增加所有武器伤害",           "gold": 90,  "diamond": 1},
    {"id": "smg",       "name": "购买机关枪",   "desc": "立即切换到机关枪",               "gold": 160, "diamond": 1},
    {"id": "laser_buy", "name": "购买激光枪",   "desc": "立即切换到激光枪",               "gold": 200, "diamond": 2},
    {"id": "life_buy",  "name": "额外生命 +1",  "desc": "增加1条命",                      "gold": 150, "diamond": 0},
]

# 商店导航按钮
SHOP_NAV_BUTTONS = ["继续游戏", "设置", "重新开始", "返回主菜单"]

# ==== 绘制精细度 ====
DETAIL_LEVEL_OPTIONS = [
    {"value": 1, "label": "简单"},
    {"value": 2, "label": "中等"},
    {"value": 3, "label": "精细"},
    {"value": 4, "label": "极致"},
]
