import pygame
import os
import json
import datetime
from ui import Button, ScrollBar

SCORES_FILE = "quiz_scores.json"
DIFFICULTY_COLORS = {
    "easy": (50, 170, 70),
    "medium": (200, 160, 20),
    "hard": (200, 40, 40),
    "expert": (30, 30, 30),
    "łatwy": (50, 170, 70),
    "średni": (200, 160, 20),
    "trudny": (200, 40, 40),
    "ekspert": (30, 30, 30),
}
LEVEL_KEY_MAP = {
    "latwy": "easy", "łatwy": "easy", "easy": "easy",
    "sredni": "medium", "średni": "medium", "medium": "medium",
    "trudny": "hard", "hard": "hard",
    "ekspert": "expert", "expert": "expert"
}
LEVEL_DISPLAY_MAP = {
    "easy": "Łatwy",
    "medium": "Średni",
    "hard": "Trudny",
    "expert": "Ekspert"
}

class ScoreManager:
    def __init__(self, fname=SCORES_FILE):
        self.filename = fname

    def load_scores(self):
        if os.path.exists(self.filename):
            with open(self.filename, encoding='utf-8') as f:
                try:
                    return json.load(f)
                except Exception:
                    return []
        return []

    def add_score(self, points, level):
        now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
        scores = self.load_scores()
        scores.append({'date': now, 'points': points, 'level': level})
        with open(self.filename, 'w', encoding='utf-8') as f:
            json.dump(scores, f, ensure_ascii=False, indent=2)

class ScoreTable:
    def __init__(self, screen, score_manager):
        self.screen = screen
        self.score_manager = score_manager
        self.big_font = pygame.font.SysFont("Arial", 48, bold=True)
        self.question_font = pygame.font.SysFont("Arial", 36, bold=True)
        self.small_font = pygame.font.SysFont("Arial", 24)
        self.mid_font = pygame.font.SysFont("Arial", 36, bold=True)

    def run(self):
        width, height = self.screen.get_size()
        scores = self.score_manager.load_scores()
        title_surface = self.big_font.render("Wyniki", True, (30,30,30))
        column_x = [width//2-260, width//2-30, width//2+150]
        column_titles = ["Data", "Poziom", "Wynik"]
        column_widths = [220, 150, 140]
        table_top = 130
        row_height = 44
        visible_rows = 12
        table_height = visible_rows * row_height
        table_width = sum(column_widths)
        back_btn = Button(
            (width - 180 - 40, height - 100, 180, 56),
            "Powrót", self.mid_font,
            (90, 120, 220), (120, 160, 255)  # drugi kolor na hover
        )
        scroll_offset = 0

        slider_x = column_x[2] + column_widths[2] + 30
        slider_y = table_top + row_height + 6
        slider_height = row_height * visible_rows
        slider_width = 18

        scrollbar = ScrollBar(slider_x, slider_y, slider_width, slider_height, visible_rows, len(scores))

        while True:
            scores = self.score_manager.load_scores()
            display_scores = sorted(scores, key=lambda e: e['date'], reverse=True)
            total_rows = len(display_scores)
            scrollbar.update(visible_rows, total_rows)
            max_offset = max(0, total_rows - visible_rows)
            scroll_offset = min(max(scroll_offset, 0), max_offset)

            self.screen.fill((245,245,245))
            self.screen.blit(title_surface, (width//2-title_surface.get_width()//2, 50))

            for i, col in enumerate(column_titles):
                col_surface = self.question_font.render(col, True, (70,70,70))
                rect = pygame.Rect(column_x[i], table_top, column_widths[i], row_height)
                pygame.draw.rect(self.screen, (210,210,230) if i == 2 else (239,239,239), rect, border_radius=8)
                self.screen.blit(col_surface, (column_x[i]+10, table_top + (row_height-col_surface.get_height())//2))


            table_surface = pygame.Surface((table_width, table_height))
            table_surface.fill((245,245,245))

            for idx, entry in enumerate(display_scores[scroll_offset:scroll_offset+visible_rows]):
                y = idx * row_height
                date = entry['date']
                level_key_raw = entry['level']
                color_key = LEVEL_KEY_MAP.get(str(level_key_raw).lower(), "easy")
                level_display = LEVEL_DISPLAY_MAP.get(color_key, str(level_key_raw))
                points = str(entry['points'])
                level_color = DIFFICULTY_COLORS.get(color_key, (210,210,210))
                level_rect = pygame.Rect(column_widths[0]+10, y, column_widths[1]-20, row_height-6)
                if idx % 2 == 0:
                    pygame.draw.rect(table_surface, (235,235,245), (0, y, table_width, row_height))
                else:
                    pygame.draw.rect(table_surface, (245,245,245), (0, y, table_width, row_height))
                table_surface.blit(self.small_font.render(date, True, (30,30,30)), (14, y))
                pygame.draw.rect(table_surface, level_color, (level_rect.x, y+3, level_rect.w, row_height-12), border_radius=8)
                level_text_surface = self.small_font.render(level_display, True, (255,255,255))
                table_surface.blit(level_text_surface, (level_rect.x+level_rect.w//2-level_text_surface.get_width()//2, y + (row_height-level_text_surface.get_height())//2))
                table_surface.blit(self.small_font.render(points, True, (30,30,30)), (column_widths[0]+column_widths[1]+14, y))

            self.screen.blit(table_surface, (column_x[0], table_top + row_height + 6))

            # Scrollbar
            scrollbar.draw(self.screen, scroll_offset)

            mx, my = pygame.mouse.get_pos()
            mouse_down = False
            event_list = pygame.event.get()
            for event in event_list:
                if event.type == pygame.QUIT:
                    pygame.quit(); exit()
                scroll_offset = scrollbar.handle_event(event, scroll_offset)
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    mouse_down = True

            is_hover, _ = back_btn.draw(self.screen, (mx,my))
            if back_btn.is_clicked((mx,my), mouse_down):
                return

            pygame.display.flip()