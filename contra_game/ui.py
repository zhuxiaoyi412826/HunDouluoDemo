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
        # 角色选择索引
        self.char_select_idx = 0
    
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
        
        # 金币
        gold_text = self.normal_font.render(f"金币: {player.gold}", True, YELLOW)
        screen.blit(gold_text, (500, 12))
        
        # 钻石
        dia_text = self.normal_font.render(f"钻石: {player.diamonds}", True, CYAN)
        screen.blit(dia_text, (640, 12))
        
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
            "A/D:移动 | 空格:跳跃 | 鼠标左键/J:射击 | Q/W/E/Z/C:方向射击",
            "1-4:切换武器 | S(按住):趴下 | B:商店 | 鼠标准星瞄准"
        ]
        for i, hint in enumerate(hints):
            hint_text = self.tiny_font.render(hint, True, GRAY)
            hint_rect = hint_text.get_rect()
            hint_rect.right = SCREEN_WIDTH - 10
            hint_rect.bottom = SCREEN_HEIGHT - 25 + i * 16
            screen.blit(hint_text, hint_rect)

    def draw_char_select_screen(self, screen):
        """绘制角色选择界面"""
        screen.fill((10, 15, 30))

        # 标题
        title = self.big_font.render("选择角色", True, YELLOW)
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, 80))
        screen.blit(title, title_rect)

        # 两个角色卡片
        char_names = ["比尔·雷泽", "野兽 Beast"]
        char_descs = ["经典魂斗罗战士\n程序化像素绘制\n配备旋转枪管", "X-Men蓝色猛兽\n精灵图集动画\n近战格斗专家"]
        char_keys = ["player_stand", "beast_stand"]
        card_w = 300
        card_h = 360
        gap = 40
        total_w = card_w * 2 + gap
        start_x = (SCREEN_WIDTH - total_w) // 2
        card_y = 140

        for i in range(2):
            cx = start_x + i * (card_w + gap)
            selected = (i == self.char_select_idx)

            # 卡片背景
            bg_color = (40, 60, 100) if selected else (25, 30, 50)
            border_color = YELLOW if selected else (60, 70, 90)
            pygame.draw.rect(screen, bg_color, (cx, card_y, card_w, card_h), border_radius=8)
            pygame.draw.rect(screen, border_color, (cx, card_y, card_w, card_h), 3, border_radius=8)

            # 角色名
            name_color = YELLOW if selected else WHITE
            name_text = self.normal_font.render(char_names[i], True, name_color)
            name_rect = name_text.get_rect(center=(cx + card_w // 2, card_y + 30))
            screen.blit(name_text, name_rect)

            # 角色立绘
            sprite = self.assets.get(char_keys[i])
            if sprite:
                sw, sh = sprite.get_size()
                display_h = 160
                scale = display_h / sh
                display_w = int(sw * scale)
                scaled = pygame.transform.scale(sprite, (display_w, display_h))
                sprite_rect = scaled.get_rect(center=(cx + card_w // 2, card_y + 130))
                screen.blit(scaled, sprite_rect)

            # 角色描述
            for li, line in enumerate(char_descs[i].split("\n")):
                desc_color = (180, 200, 220) if selected else (120, 130, 150)
                desc_text = self.small_font.render(line, True, desc_color)
                screen.blit(desc_text, (cx + 30, card_y + 230 + li * 28))

            # 选中箭头
            if selected:
                arrow = self.normal_font.render("◄", True, YELLOW)
                screen.blit(arrow, (cx - 30, card_y + card_h // 2 - 16))
                arrow2 = self.normal_font.render("►", True, YELLOW)
                screen.blit(arrow2, (cx + card_w + 10, card_y + card_h // 2 - 16))

        # 操作提示
        self.blink_timer += 1
        if (self.blink_timer // 30) % 2 == 0:
            hint = self.normal_font.render("← → 切换角色    ENTER 确认    ESC 返回", True, WHITE)
            hint_rect = hint.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT - 50))
            screen.blit(hint, hint_rect)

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
            start_text = self.big_font.render("按 ENTER 选择角色", True, WHITE)
            start_rect = start_text.get_rect(center=(SCREEN_WIDTH//2, 390))
            screen.blit(start_text, start_rect)
        
        # 操作说明
        controls = [
            "操作说明:",
            "A D  -  左右移动",
            "S 键按住  -  趴下",
            "空格键   -  跳跃（二连跳）",
            "鼠标左键 / J键  -  射击",
            "Q W E Z C  -  方向射击",
            "  (左上/正上/右上/左下/右下)",
            "鼠标移动  -  瞄准方向",
            "1/2/3/4  -  切换武器",
            "B 键    -  打开商店",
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

    # ========== 商店界面 ==========
    def draw_shop(self, screen, player, mouse_pos, shop_msg=""):
        """绘制商店界面 — 返回 (click_areas, nav_buttons)"""
        # 全不透明背景，完全遮盖游戏画面
        screen.fill((12, 16, 28))

        # ---- 顶部标题栏 ----
        header_h = 70
        pygame.draw.rect(screen, (22, 28, 44), (0, 0, SCREEN_WIDTH, header_h))
        pygame.draw.line(screen, (60, 80, 130), (0, header_h), (SCREEN_WIDTH, header_h), 2)

        title = self.big_font.render("商  店", True, WHITE)
        screen.blit(title, (30, 12))
        sub = self.tiny_font.render("按 B 或 Esc 关闭", True, GRAY)
        screen.blit(sub, (30, 52))

        # 货币面板（右上角，带背景框）
        cur_x = SCREEN_WIDTH - 300
        cur_y = 14
        pygame.draw.rect(screen, (22, 32, 50), (cur_x, cur_y, 270, 42), border_radius=8)
        pygame.draw.rect(screen, (60, 80, 130), (cur_x, cur_y, 270, 42), 1, border_radius=8)

        gold_icon_x = cur_x + 16
        pygame.draw.circle(screen, YELLOW, (gold_icon_x, cur_y + 21), 8)
        pygame.draw.circle(screen, (180, 180, 0), (gold_icon_x, cur_y + 21), 8, 1)
        gold_txt = self.small_font.render(f"{player.gold}", True, YELLOW)
        screen.blit(gold_txt, (gold_icon_x + 14, cur_y + 10))

        dia_x = cur_x + 150
        pygame.draw.polygon(screen, CYAN, [
            (dia_x, cur_y + 13), (dia_x + 7, cur_y + 21),
            (dia_x, cur_y + 29), (dia_x - 7, cur_y + 21)
        ])
        pygame.draw.polygon(screen, (0, 180, 180), [
            (dia_x, cur_y + 13), (dia_x + 7, cur_y + 21),
            (dia_x, cur_y + 29), (dia_x - 7, cur_y + 21)
        ], 1)
        dia_txt = self.small_font.render(f"{player.diamonds}", True, CYAN)
        screen.blit(dia_txt, (dia_x + 14, cur_y + 10))

        # ---- 商品分类标签 ----
        self._shop_click_areas = []
        cat_y = header_h + 8
        cats = [("消耗品", 0, 4), ("永久升级", 4, 7), ("武器解锁", 7, 10)]
        for cat_name, start, end in cats:
            cat_items = SHOP_ITEMS[start:end]
            if not cat_items:
                continue
            # 分类标题
            cat_txt = self.small_font.render(cat_name, True, (120, 160, 220))
            screen.blit(cat_txt, (30, cat_y))
            pygame.draw.line(screen, (50, 60, 90),
                           (30 + cat_txt.get_width() + 10, cat_y + 12),
                           (SCREEN_WIDTH - 30, cat_y + 12), 1)

            # 商品卡片
            card_y_start = cat_y + 30
            self._draw_shop_items(screen, player, mouse_pos, cat_items,
                                  card_y_start, start)
            # 推进 Y 到下一个分类（双列布局，按行数计算）
            rows = (len(cat_items) + 1) // 2
            cat_y = card_y_start + rows * (44 + 5) + 12

        # ---- 底部信息栏 ----
        bot_y = SCREEN_HEIGHT - 90
        pygame.draw.rect(screen, (22, 28, 44), (0, bot_y, SCREEN_WIDTH, 90))
        pygame.draw.line(screen, (60, 80, 130), (0, bot_y), (SCREEN_WIDTH, bot_y), 2)

        # 购买消息
        if shop_msg:
            msg_color = (100, 220, 120) if "成功" in shop_msg else (220, 80, 80)
            msg_txt = self.small_font.render(shop_msg, True, msg_color)
            screen.blit(msg_txt, (30, bot_y + 8))

        # 导航按钮
        nav_buttons = self._draw_shop_nav(screen, mouse_pos, bot_y + 40)

        # 操作提示
        hint = self.tiny_font.render("左键点击 [购买] 交易", True, GRAY)
        screen.blit(hint, (SCREEN_WIDTH - hint.get_width() - 20, bot_y + 12))

        click_areas = getattr(self, '_shop_click_areas', [])
        return click_areas, nav_buttons

    def _draw_shop_items(self, screen, player, mouse_pos, items, y_start, id_offset):
        """绘制一组商品卡片（双列布局）"""
        card_w = 420
        card_h = 44
        gap_x = 16
        gap_y = 5
        total_w = 2 * card_w + gap_x
        card_x = (SCREEN_WIDTH - total_w) // 2

        # 分类颜色
        cat_colors = [
            (80, 140, 80),   # 消耗品-绿
            (140, 100, 180), # 升级-紫
            (180, 120, 60),  # 武器-橙
        ]
        cat_idx = 0 if id_offset < 4 else (1 if id_offset < 7 else 2)

        for i, item in enumerate(items):
            col = i % 2
            row = i // 2
            x = card_x + col * (card_w + gap_x)
            y = y_start + row * (card_h + gap_y)
            is_hover = self._point_in_rect(mouse_pos, (x, y, card_w, card_h))
            can_afford = player.gold >= item["gold"] and player.diamonds >= item["diamond"]

            # 卡片背景
            bg = (38, 46, 66) if not is_hover else (48, 60, 88)
            pygame.draw.rect(screen, bg, (x, y, card_w, card_h), border_radius=6)

            # 左侧分类色条
            bar_color = cat_colors[cat_idx]
            pygame.draw.rect(screen, bar_color, (x, y, 4, card_h), border_radius=2)

            # 边框
            border_color = (80, 100, 140) if is_hover else (55, 65, 95)
            pygame.draw.rect(screen, border_color, (x, y, card_w, card_h), 1, border_radius=6)

            # 商品名称
            name = self.small_font.render(item["name"], True, WHITE)
            screen.blit(name, (x + 14, y + 4))

            # 描述
            desc = self.tiny_font.render(item["desc"], True, (160, 170, 190))
            screen.blit(desc, (x + 14, y + 26))

            # 价格标签
            price_str = f"{item['gold']}"
            price_color = YELLOW if player.gold >= item["gold"] else (160, 60, 60)
            price_txt = self.small_font.render(price_str, True, price_color)
            price_x = x + card_w - 140
            screen.blit(price_txt, (price_x, y + 10))
            # 金币图标
            pygame.draw.circle(screen, YELLOW, (price_x - 12, y + 18), 5)

            if item["diamond"] > 0:
                dia_str = f"+{item['diamond']}"
                dia_color = CYAN if player.diamonds >= item["diamond"] else (160, 60, 60)
                dia_txt = self.small_font.render(dia_str, True, dia_color)
                screen.blit(dia_txt, (price_x + 50, y + 10))
                pygame.draw.polygon(screen, CYAN, [
                    (price_x + 44, y + 14), (price_x + 48, y + 18),
                    (price_x + 44, y + 22), (price_x + 40, y + 18)
                ])

            # 购买按钮
            btn_w, btn_h = 56, 28
            btn_x = x + card_w - btn_w - 12
            btn_y = y + (card_h - btn_h) // 2
            if can_afford and is_hover:
                btn_color = (60, 140, 220)
            elif can_afford:
                btn_color = (40, 90, 150)
            else:
                btn_color = (45, 45, 50)
            pygame.draw.rect(screen, btn_color, (btn_x, btn_y, btn_w, btn_h), border_radius=5)
            btn_txt = self.tiny_font.render("购买", True, WHITE if can_afford else GRAY)
            screen.blit(btn_txt, btn_txt.get_rect(center=(btn_x + btn_w // 2, btn_y + btn_h // 2)))

            self._shop_click_areas.append({
                "rect": (btn_x, btn_y, btn_w, btn_h),
                "item_id": item["id"],
                "can_buy": can_afford,
            })

    def _draw_shop_nav(self, screen, mouse_pos, y):
        """绘制导航按钮 — 返回 [(rect, action)]"""
        buttons = []
        btn_w, btn_h = 120, 32
        gap = 8
        total_w = len(SHOP_NAV_BUTTONS) * btn_w + (len(SHOP_NAV_BUTTONS) - 1) * gap
        start_x = (SCREEN_WIDTH - total_w) // 2

        for i, name in enumerate(SHOP_NAV_BUTTONS):
            x = start_x + i * (btn_w + gap)
            is_hover = self._point_in_rect(mouse_pos, (x, y, btn_w, btn_h))
            if name == "继续游戏":
                color = (50, 140, 80) if is_hover else (35, 90, 55)
            elif name == "重新开始":
                color = (140, 100, 50) if is_hover else (90, 65, 35)
            elif name == "返回主菜单":
                color = (120, 50, 50) if is_hover else (75, 35, 35)
            else:
                color = (50, 100, 160) if is_hover else (35, 65, 110)
            pygame.draw.rect(screen, color, (x, y, btn_w, btn_h), border_radius=6)
            pygame.draw.rect(screen, (80, 100, 140), (x, y, btn_w, btn_h), 1, border_radius=6)
            text = self.tiny_font.render(name, True, WHITE)
            screen.blit(text, text.get_rect(center=(x + btn_w // 2, y + btn_h // 2)))
            buttons.append(((x, y, btn_w, btn_h), name))
        return buttons

    def draw_settings_menu(self, screen, settings, mouse_pos):
        """绘制设置界面 — 返回可交互区域"""
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill((12, 16, 28, 250))
        screen.blit(overlay, (0, 0))

        title = self.big_font.render("设置", True, WHITE)
        screen.blit(title, (40, 25))

        areas = {"checkboxes": [], "sliders": [], "cyclers": [], "back": None}

        # 三栏布局
        col_w = 280
        gap = 20
        start_x = 40
        start_y = 90

        # === 画面 ===
        x = start_x
        panel_h = 250
        pygame.draw.rect(screen, (22, 28, 44), (x, start_y, col_w, panel_h), border_radius=8)
        pygame.draw.rect(screen, (60, 80, 130), (x, start_y, col_w, panel_h), 1, border_radius=8)
        screen.blit(self.normal_font.render("画面", True, WHITE), (x + 16, start_y + 12))

        opts_display = [
            ("show_fps", "显示 FPS"),
            ("keep_screen", "亮屏"),
        ]
        for i, (key, label) in enumerate(opts_display):
            cy = start_y + 60 + i * 36
            checked = settings.get(key, False)
            self._draw_checkbox(screen, x + 16, cy, label, checked, mouse_pos)
            areas["checkboxes"].append((key, (x + 16, cy, 20, 20)))

        # 精细度选择器
        ps_y = start_y + 60 + 2 * 36 + 12
        screen.blit(self.tiny_font.render("绘制精细度", True, (160, 170, 190)), (x + 16, ps_y))
        cur_level = settings.get("detail_level", 1)
        cur_label = "简单"
        for opt in DETAIL_LEVEL_OPTIONS:
            if opt["value"] == cur_level:
                cur_label = opt["label"]
                break
        cycler_rect = self._draw_cycler(screen, x + 16, ps_y + 22, col_w - 32, cur_label, mouse_pos)
        areas["cyclers"].append(("detail_level", cycler_rect))

        # === 音频 ===
        x2 = start_x + col_w + gap
        pygame.draw.rect(screen, (22, 28, 44), (x2, start_y, col_w, panel_h), border_radius=8)
        pygame.draw.rect(screen, (60, 80, 130), (x2, start_y, col_w, panel_h), 1, border_radius=8)
        screen.blit(self.normal_font.render("音频", True, WHITE), (x2 + 16, start_y + 12))

        for i, (key, label) in enumerate([("master_vol", "主音量"), ("ambient_vol", "环境音量")]):
            sy = start_y + 60 + i * 50
            screen.blit(self.tiny_font.render(label, True, (160, 170, 190)), (x2 + 16, sy))
            slider_rect = self._draw_slider(screen, x2 + 16, sy + 22, col_w - 32, settings.get(key, 0.7))
            areas["sliders"].append((key, slider_rect))

        # === 调试 ===
        x3 = start_x + (col_w + gap) * 2
        pygame.draw.rect(screen, (22, 28, 44), (x3, start_y, col_w, panel_h), border_radius=8)
        pygame.draw.rect(screen, (60, 80, 130), (x3, start_y, col_w, panel_h), 1, border_radius=8)
        screen.blit(self.normal_font.render("调试", True, WHITE), (x3 + 16, start_y + 12))

        opts_debug = [
            ("inf_gold", "无限金币"),
            ("inf_diamond", "无限钻石"),
            ("inf_ammo", "无限弹药"),
            ("god_mode", "无敌"),
        ]
        for i, (key, label) in enumerate(opts_debug):
            cy = start_y + 50 + i * 35
            checked = settings.get(key, False)
            self._draw_checkbox(screen, x3 + 16, cy, label, checked, mouse_pos)
            areas["checkboxes"].append((key, (x3 + 16, cy, 20, 20)))

        # 返回按钮
        bx, by, bw, bh = SCREEN_WIDTH // 2 - 60, SCREEN_HEIGHT - 60, 120, 36
        is_hover = self._point_in_rect(mouse_pos, (bx, by, bw, bh))
        color = (50, 120, 200) if is_hover else (35, 80, 140)
        pygame.draw.rect(screen, color, (bx, by, bw, bh), border_radius=6)
        text = self.tiny_font.render("返回 (B/Esc)", True, WHITE)
        screen.blit(text, text.get_rect(center=(bx + bw // 2, by + bh // 2)))
        areas["back"] = (bx, by, bw, bh)

        return areas

    def _draw_checkbox(self, screen, x, y, label, checked, mouse_pos):
        """绘制复选框"""
        is_hover = self._point_in_rect(mouse_pos, (x, y, 20, 20))
        bg = (50, 120, 200) if checked else ((50, 55, 70) if is_hover else (35, 40, 55))
        pygame.draw.rect(screen, bg, (x, y, 20, 20), border_radius=4)
        pygame.draw.rect(screen, (80, 90, 120), (x, y, 20, 20), 1, border_radius=4)
        if checked:
            pygame.draw.line(screen, WHITE, (x + 5, y + 10), (x + 9, y + 14), 2)
            pygame.draw.line(screen, WHITE, (x + 9, y + 14), (x + 15, y + 6), 2)
        text = self.tiny_font.render(label, True, WHITE)
        screen.blit(text, (x + 28, y + 2))

    def _draw_slider(self, screen, x, y, w, ratio):
        """绘制滑块 — 返回滑块轨道rect"""
        h = 6
        pygame.draw.rect(screen, (50, 55, 70), (x, y, w, h), border_radius=3)
        fill_w = int(w * ratio)
        pygame.draw.rect(screen, (50, 120, 200), (x, y, fill_w, h), border_radius=3)
        # 把手
        handle_x = x + fill_w - 6
        pygame.draw.circle(screen, WHITE, (handle_x + 6, y + 3), 8)
        pygame.draw.circle(screen, (50, 120, 200), (handle_x + 6, y + 3), 6)
        return (x, y - 6, w, h + 12)

    def _draw_cycler(self, screen, x, y, w, label, mouse_pos):
        """绘制循环选择器按钮 — 返回按钮rect"""
        h = 32
        is_hover = self._point_in_rect(mouse_pos, (x, y, w, h))
        bg = (48, 60, 88) if is_hover else (35, 42, 60)
        pygame.draw.rect(screen, bg, (x, y, w, h), border_radius=6)
        pygame.draw.rect(screen, (60, 80, 130), (x, y, w, h), 1, border_radius=6)

        # 左右箭头
        arrow_color = (120, 160, 220) if is_hover else (80, 100, 140)
        # 左箭头
        pygame.draw.polygon(screen, arrow_color, [
            (x + 12, y + h // 2), (x + 20, y + 8), (x + 20, y + h - 8)])
        # 右箭头
        pygame.draw.polygon(screen, arrow_color, [
            (x + w - 12, y + h // 2), (x + w - 20, y + 8), (x + w - 20, y + h - 8)])

        # 当前值文字
        text = self.tiny_font.render(label, True, WHITE)
        screen.blit(text, text.get_rect(center=(x + w // 2, y + h // 2)))
        return (x, y, w, h)

    @staticmethod
    def _point_in_rect(pt, rect):
        """检测点是否在rect内"""
        return rect[0] <= pt[0] <= rect[0] + rect[2] and rect[1] <= pt[1] <= rect[1] + rect[3]
