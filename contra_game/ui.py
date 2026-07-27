"""
魂斗罗风格游戏 - UI系统（HUD、菜单、屏幕过渡）
"""
import pygame
from settings import *

class UI:
    """UI管理器"""
    
    def __init__(self, assets):
        self.assets = assets
        
        # 使用系统中文字体，避免乱码
        cn_font = self._get_chinese_font()
        
        self.title_font = pygame.font.Font(cn_font, 72)
        self.big_font = pygame.font.Font(cn_font, 48)
        self.normal_font = pygame.font.Font(cn_font, 32)
        self.small_font = pygame.font.Font(cn_font, 24)
        self.tiny_font = pygame.font.Font(cn_font, 18)
        
        # 闪烁计时器
        self.blink_timer = 0
    
    @staticmethod
    def _get_chinese_font():
        """获取系统可用的中文字体路径"""
        candidates = ["microsoftyahei", "simhei", "simsun", "msyh", "fangsong", "kaiti"]
        for name in candidates:
            try:
                path = pygame.font.match_font(name)
                if path:
                    return path
            except:
                continue
        # 最后回退到默认字体
        return None
    
    def draw_hud(self, screen, player, score, level_name=""):
        """绘制游戏HUD"""
        # 半透明背景条
        hud_bg = pygame.Surface((SCREEN_WIDTH, 50), pygame.SRCALPHA)
        hud_bg.fill((0, 0, 0, 150))
        screen.blit(hud_bg, (0, 0))
        
        # 生命数
        lives_text = self.normal_font.render(f"生命 x {player.lives}", True, WHITE)
        screen.blit(lives_text, (15, 12))
        
        # 血量条
        hp_bar_w = 150
        hp_bar_h = 14
        hp_x = 130
        hp_y = 18
        hp_ratio = player.health / PLAYER_MAX_HEALTH
        
        pygame.draw.rect(screen, DARK_GRAY, (hp_x-1, hp_y-1, hp_bar_w+2, hp_bar_h+2))
        pygame.draw.rect(screen, RED, (hp_x, hp_y, hp_bar_w, hp_bar_h))
        hp_color = GREEN if hp_ratio > 0.5 else (YELLOW if hp_ratio > 0.25 else RED)
        pygame.draw.rect(screen, hp_color, (hp_x, hp_y, int(hp_bar_w * hp_ratio), hp_bar_h))
        
        # 武器
        weapon_name = WEAPON_CONFIG[player.current_weapon]["name"]
        weapon_text = self.normal_font.render(f"武器: {weapon_name}", True, YELLOW)
        screen.blit(weapon_text, (300, 12))
        
        # 分数
        score_text = self.normal_font.render(f"分数: {score}", True, WHITE)
        score_rect = score_text.get_rect()
        score_rect.right = SCREEN_WIDTH - 20
        score_rect.y = 12
        screen.blit(score_text, score_rect)
        
        # 关卡名（底部）
        if level_name:
            level_text = self.small_font.render(level_name, True, LIGHT_GRAY)
            level_rect = level_text.get_rect()
            level_rect.centerx = SCREEN_WIDTH // 2
            level_rect.bottom = SCREEN_HEIGHT - 5
            screen.blit(level_text, level_rect)
        
        # 操作提示（右下角）
        hints = [
            "WASD:移动/瞄准 | 空格:跳跃 | 鼠标左键/J:射击",
            "1-4:切换武器 | S(停留):趴下 | 鼠标准星瞄准"
        ]
        for i, hint in enumerate(hints):
            hint_text = self.tiny_font.render(hint, True, GRAY)
            hint_rect = hint_text.get_rect()
            hint_rect.right = SCREEN_WIDTH - 10
            hint_rect.bottom = SCREEN_HEIGHT - 25 + i * 16
            screen.blit(hint_text, hint_rect)
    
    def draw_start_screen(self, screen):
        """绘制开始界面"""
        screen.fill(BLACK)
        
        # 背景装饰
        for i in range(20):
            x = (i * 53 + self.blink_timer * 2) % SCREEN_WIDTH
            pygame.draw.rect(screen, (20, 30, 10), (x, SCREEN_HEIGHT-100, 30, 100))
        
        # 标题
        title = self.title_font.render("魂 斗 罗", True, RED)
        title_rect = title.get_rect(center=(SCREEN_WIDTH//2, 150))
        
        # 标题发光效果
        glow = self.title_font.render("魂 斗 罗", True, (100, 0, 0))
        screen.blit(glow, (title_rect.x+3, title_rect.y+3))
        screen.blit(title, title_rect)
        
        # 副标题
        subtitle = self.big_font.render("CONTRA", True, WHITE)
        sub_rect = subtitle.get_rect(center=(SCREEN_WIDTH//2, 220))
        screen.blit(subtitle, sub_rect)
        
        # 装饰线
        pygame.draw.line(screen, RED, (SCREEN_WIDTH//4, 250), (SCREEN_WIDTH*3//4, 250), 2)
        
        # 玩家角色展示
        player_sprite = self.assets.get("player_stand")
        screen.blit(pygame.transform.scale(player_sprite, (60, 72)), (SCREEN_WIDTH//2-30, 280))
        
        # 闪烁提示
        self.blink_timer += 1
        if (self.blink_timer // 30) % 2 == 0:
            start_text = self.big_font.render("按 ENTER 开始游戏", True, WHITE)
            start_rect = start_text.get_rect(center=(SCREEN_WIDTH//2, 390))
            screen.blit(start_text, start_rect)
        
        # 操作说明
        controls = [
            "操作说明:",
            "W A S D  -  移动 / 瞄准方向",
            "S 键按住  -  趴下",
            "空格键   -  跳跃",
            "鼠标左键 / J键  -  射击",
            "鼠标移动  -  瞄准方向",
            "1/2/3/4  -  切换武器",
            "",
            "收集道具图标获得强力武器!",
            "S=散弹  M=机关枪  L=激光",
            "红心=回血  1UP=加命",
        ]
        for i, line in enumerate(controls):
            color = WHITE if i == 0 else GRAY
            text = self.small_font.render(line, True, color)
            screen.blit(text, (SCREEN_WIDTH//2 - 200, 440 + i * 25))
        
        # 底部版权
        credit = self.tiny_font.render("Python Pygame 魂斗罗风格游戏", True, DARK_GRAY)
        screen.blit(credit, (SCREEN_WIDTH//2 - 120, SCREEN_HEIGHT - 30))
    
    def draw_game_over_screen(self, screen, score):
        """绘制游戏结束界面"""
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 200))
        screen.blit(overlay, (0, 0))
        
        gameover = self.title_font.render("游戏结束", True, RED)
        go_rect = gameover.get_rect(center=(SCREEN_WIDTH//2, 180))
        
        glow = self.title_font.render("游戏结束", True, (100, 0, 0))
        screen.blit(glow, (go_rect.x+3, go_rect.y+3))
        screen.blit(gameover, go_rect)
        
        score_text = self.big_font.render(f"最终分数: {score}", True, WHITE)
        score_rect = score_text.get_rect(center=(SCREEN_WIDTH//2, 270))
        screen.blit(score_text, score_rect)
        
        self.blink_timer += 1
        if (self.blink_timer // 30) % 2 == 0:
            restart_text = self.normal_font.render("按 ENTER 重新开始", True, YELLOW)
            restart_rect = restart_text.get_rect(center=(SCREEN_WIDTH//2, 350))
            screen.blit(restart_text, restart_rect)
        
        quit_text = self.small_font.render("按 ESC 退出游戏", True, GRAY)
        quit_rect = quit_text.get_rect(center=(SCREEN_WIDTH//2, 390))
        screen.blit(quit_text, quit_rect)
    
    def draw_level_complete(self, screen, score):
        """绘制通关界面"""
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 50, 200))
        screen.blit(overlay, (0, 0))
        
        complete_text = self.title_font.render("关卡通过!", True, GREEN)
        comp_rect = complete_text.get_rect(center=(SCREEN_WIDTH//2, 180))
        screen.blit(complete_text, comp_rect)
        
        score_text = self.big_font.render(f"总分: {score}", True, WHITE)
        score_rect = score_text.get_rect(center=(SCREEN_WIDTH//2, 260))
        screen.blit(score_text, score_rect)
        
        self.blink_timer += 1
        if (self.blink_timer // 30) % 2 == 0:
            continue_text = self.normal_font.render("按 ENTER 继续", True, YELLOW)
            cont_rect = continue_text.get_rect(center=(SCREEN_WIDTH//2, 340))
            screen.blit(continue_text, cont_rect)
    
    def draw_pause_screen(self, screen):
        """绘制暂停界面"""
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        screen.blit(overlay, (0, 0))
        
        pause_text = self.title_font.render("暂停", True, WHITE)
        pause_rect = pause_text.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 - 30))
        screen.blit(pause_text, pause_rect)
        
        hint_text = self.normal_font.render("按 P 继续游戏", True, LIGHT_GRAY)
        hint_rect = hint_text.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT//2 + 30))
        screen.blit(hint_text, hint_rect)
    
    def draw_death_transition(self, screen, alpha):
        """死亡过渡效果"""
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(alpha)
        overlay.fill(RED)
        screen.blit(overlay, (0, 0))
