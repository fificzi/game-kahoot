import pygame
import random
import json
import os
from ui import Button
from score import ScoreManager
from utils import wrap_text, fit_text_to_rect

WINDOW_WIDTH, WINDOW_HEIGHT = 1200, 700
LEFT_PANEL_WIDTH = 700
RIGHT_PANEL_WIDTH = 500
MARGIN = 30
IMAGES_FOLDER = "question_images"
POINTS_PER_LEVEL = {"easy": 10, "medium": 20, "hard": 30, "expert": 40}
DIFFICULTY_COLORS = {"easy": (50, 170, 70), "medium": (200, 160, 20), "hard": (200, 40, 40), "expert": (30, 30, 30)}
TIME_PER_LEVEL = {"expert": 6, "hard": 8, "medium": 10, "easy": 12}
ANSWER_COLORS = {'red': (220, 50, 50), 'blue': (50, 90, 220), 'yellow': (230, 180, 30), 'green': (50, 170, 70)}
COLOR_ORDER = ["red", "blue", "yellow", "green"]
SHAPE_FOR_COLOR = {"red": "square", "blue": "diamond", "yellow": "triangle", "green": "circle"}
DIFFICULTY_LEVELS = [("Łatwy", "easy"), ("Średni", "medium"), ("Trudny", "hard"), ("Ekspert", "expert")]

class Question:
    def __init__(self, qdict):
        self.text = qdict["question"]
        self.level = qdict.get("level", "easy")
        self.answers = qdict["answers"]
        self.correct = qdict.get("correct", 0)
        self.image = qdict.get("image")
        self.shuffled = False
        self.shuffled_answers = []
        self.shuffled_correct = 0

    def shuffle_answers(self):
        texts = [a["text"] for a in self.answers]
        original_correct = self.answers[self.correct]["text"]
        random.shuffle(texts)
        self.shuffled_answers = []
        for i, color in enumerate(COLOR_ORDER):
            self.shuffled_answers.append({
                "text": texts[i],
                "color": color,
                "shape": SHAPE_FOR_COLOR[color]
            })
        self.shuffled_correct = next(i for i,a in enumerate(self.shuffled_answers) if a["text"] == original_correct)
        self.shuffled = True

    def get_image(self):
        if not self.image: return None
        path = os.path.join(IMAGES_FOLDER, self.image)
        if os.path.isfile(path):
            try: return pygame.image.load(path)
            except Exception: return None
        return None

class QuizManager:
    def __init__(self, screen):
        self.screen = screen
        self.score_manager = ScoreManager()
        self.question_font = pygame.font.SysFont("Arial", 36, bold=True)
        self.answer_font = pygame.font.SysFont("Arial", 28, bold=True)
        self.small_font = pygame.font.SysFont("Arial", 24)
        self.mid_font = pygame.font.SysFont("Arial", 36, bold=True)
        self.big_font = pygame.font.SysFont("Arial", 48, bold=True)

    def choose_difficulty(self):        #wyswietla ekran wyboru trudnosci
        width, height = self.screen.get_size()
        button_width, button_height = 320, 90
        gap = 35
        title_y = 60
        start_x = width//2 - button_width//2
        start_y = title_y + self.big_font.get_height() + 36
        buttons = []
        for i, (label, key) in enumerate(DIFFICULTY_LEVELS):
            color = DIFFICULTY_COLORS.get(key, (60,120,220))
            hover_color = tuple(min(255, c + 40) for c in color)
            buttons.append(
                Button((start_x, start_y + i * (button_height + gap), button_width, button_height),
                       label, self.question_font, color, hover_color)
            )
        back_btn = Button(
            (width - 180 - 40, height - 100, 180, 56),
            "Powrót", self.mid_font,
            (90, 120, 220), (120, 160, 255)
        )
        while True:
            self.screen.fill((245,245,245))
            title_surface = pygame.font.SysFont("Arial", 48, bold=True).render("Wybierz poziom trudności", True, (30,30,30))
            self.screen.blit(title_surface, (width//2-title_surface.get_width()//2, title_y))
            mx, my = pygame.mouse.get_pos()
            event_list = pygame.event.get()
            mouse_clicked = False
            for event in event_list:
                if event.type == pygame.QUIT:
                    pygame.quit(); exit()
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    mouse_clicked = True
            for btn, (_, key) in zip(buttons, DIFFICULTY_LEVELS):
                is_hover, btn_rect = btn.draw(self.screen, (mx,my))
                if btn.is_clicked((mx,my), mouse_clicked):
                    return key
            is_hover, _ = back_btn.draw(self.screen, (mx,my))
            if back_btn.is_clicked((mx,my), mouse_clicked):
                return None
            pygame.display.flip()

    def load_questions(self):
        with open('questions.json', encoding='utf-8') as f:
            data = json.load(f)
            return [Question(q) for q in data]

    def run_quiz(self):
        difficulty = self.choose_difficulty()
        if difficulty is None:
            return
        questions = self.load_questions()
        questions = [q for q in questions if q.level == difficulty]
        random.shuffle(questions)
        if not questions:
            err = self.question_font.render("Brak pytań dla wybranego poziomu!", True, (200,40,40))
            self.screen.fill((245,245,245))
            self.screen.blit(err, (WINDOW_WIDTH//2-err.get_width()//2, WINDOW_HEIGHT//2-err.get_height()//2))
            pygame.display.flip()
            pygame.time.wait(2500)
            return
        question_index = 0
        clock = pygame.time.Clock()
        selected_answer = None
        feedback_time = 0
        score = 0
        time_for_this_level = TIME_PER_LEVEL.get(difficulty, 10)
        for q in questions:
            q.shuffle_answers()
        question_start_time = None
        while question_index < len(questions):
            question = questions[question_index]
            if selected_answer is None:
                if question_start_time is None:
                    question_start_time = pygame.time.get_ticks()
            self.screen.fill((245,245,245))
            pygame.draw.rect(self.screen, (235, 235, 235), (0, 0, LEFT_PANEL_WIDTH, WINDOW_HEIGHT))
            question_lines = wrap_text(question.text, self.question_font, LEFT_PANEL_WIDTH - 2 * MARGIN)
            y = 40
            for line in question_lines:
                question_surface = self.question_font.render(line.strip(), True, (30, 30, 30))
                self.screen.blit(question_surface, (LEFT_PANEL_WIDTH // 2 - question_surface.get_width() // 2, y))
                y += question_surface.get_height() + 5
            answer_height = 70
            gap = 16
            answers_per_row = 2
            num_answers = len(question.shuffled_answers)
            answer_width = (LEFT_PANEL_WIDTH - 3 * MARGIN) // answers_per_row
            total_answer_rows = (num_answers + answers_per_row - 1) // answers_per_row
            total_answers_height = total_answer_rows * answer_height + (total_answer_rows - 1) * gap
            bottom_margin = 40
            default_answers_start_y = y + 60
            frame_margin_x = 55
            frame_width = LEFT_PANEL_WIDTH - 2 * frame_margin_x
            frame_height = 280
            max_answers_start_y = WINDOW_HEIGHT - bottom_margin - total_answers_height
            space_top = y
            space_bottom = max_answers_start_y
            free_space = space_bottom - space_top
            image_y = space_top + (free_space - frame_height) // 2
            if image_y < y + 10:
                image_y = y + 10
            question_image = question.get_image()
            if question_image is not None:
                pygame.draw.rect(self.screen, (0, 0, 0), (frame_margin_x, image_y, frame_width, frame_height), 5)
                image_surface = pygame.transform.smoothscale(question_image, (frame_width, frame_height))
                self.screen.blit(image_surface, (frame_margin_x, image_y))
                answers_start_y = image_y + frame_height + 30
            else:
                answers_start_y = default_answers_start_y
            #rysowanie odp itd
            start_y = max(WINDOW_HEIGHT - bottom_margin - total_answers_height, answers_start_y)
            answer_rects = []
            mx, my = pygame.mouse.get_pos()
            for i, answer in enumerate(question.shuffled_answers):
                row = i // answers_per_row
                col = i % answers_per_row
                rx = MARGIN + col * (answer_width + MARGIN)
                ry = start_y + row * (answer_height + gap)
                rect = pygame.Rect(rx, ry, answer_width, answer_height)
                answer_rects.append(rect)
                color = ANSWER_COLORS[answer["color"]]
                is_hover = rect.collidepoint(mx, my) and selected_answer is None
                scale = 1.04 if is_hover else 1.0
                w = int(rect.w * scale)
                h = int(rect.h * scale)
                new_rect = pygame.Rect(rect.centerx - w//2, rect.centery - h//2, w, h)
                draw_color = tuple(min(255, c+40) for c in color) if is_hover else color
                pygame.draw.rect(self.screen, draw_color, new_rect, border_radius=16)
                icon_rect = pygame.Rect(new_rect.x + 18, new_rect.y + answer_height//2 - 18, 36, 36)
                self.draw_shape(self.screen, answer["shape"], (255,255,255), icon_rect)
                max_txt_width = new_rect.w - (18+36+16) - 10
                max_txt_height = new_rect.h - 12
                fitfont, lines = fit_text_to_rect(answer["text"], "Arial", 28, True, max_txt_width, max_txt_height)
                line_y = new_rect.y + (new_rect.h - (len(lines)*fitfont.get_height()))//2
                for line in lines:
                    txt_surface = fitfont.render(line, True, (255,255,255))
                    txt_x = new_rect.x + 18 + 36 + 16
                    self.screen.blit(txt_surface, (txt_x, line_y))
                    line_y += fitfont.get_height()
                if selected_answer == i:
                    pygame.draw.rect(self.screen, (30,255,30), new_rect, 6, border_radius=18)

            #tworzenie prawego panelu
            pygame.draw.rect(self.screen, (210, 210, 218), (LEFT_PANEL_WIDTH, 0, RIGHT_PANEL_WIDTH, WINDOW_HEIGHT))
            score_surface = self.small_font.render(f"Punkty: {score}", True, (30,90,30))
            self.screen.blit(score_surface, (LEFT_PANEL_WIDTH + RIGHT_PANEL_WIDTH - score_surface.get_width() - 25, 20))
            instruction_text = "Kliknij figurę w kolorze po prawej, by wybrać odpowiedź."
            instruction_max_width = RIGHT_PANEL_WIDTH - 2*MARGIN
            instruction_lines = wrap_text(instruction_text, self.small_font, instruction_max_width)
            ins_y = 60
            for line in instruction_lines:
                ins_surface = self.small_font.render(line.strip(), True, (50,50,50))
                self.screen.blit(ins_surface, (LEFT_PANEL_WIDTH + (RIGHT_PANEL_WIDTH-ins_surface.get_width())//2, ins_y))
                ins_y += ins_surface.get_height() + 2
            fields = []
            field_width, field_height = 160, 90
            field_gap_x = 35
            field_gap_y = 20
            row_fields = 2
            total_width = field_width*2 + field_gap_x
            left_margin = LEFT_PANEL_WIDTH + (RIGHT_PANEL_WIDTH - total_width)//2
            bottom_margin = 50
            start_y_fields = WINDOW_HEIGHT - bottom_margin - 2*field_height - field_gap_y
            for i, answer in enumerate(question.shuffled_answers):
                row = i // row_fields
                col = i % row_fields
                fx = left_margin + col*(field_width+field_gap_x)
                fy = start_y_fields + row*(field_height+field_gap_y)
                field_rect = pygame.Rect(fx, fy, field_width, field_height)
                fields.append(field_rect)
            for i, field_rect in enumerate(fields):
                color = ANSWER_COLORS[question.shuffled_answers[i]["color"]]
                shape = question.shuffled_answers[i]["shape"]
                is_hover = field_rect.collidepoint(mx, my) and selected_answer is None
                scale = 1.04 if is_hover else 1.0
                w = int(field_rect.w * scale)
                h = int(field_rect.h * scale)
                new_rect = pygame.Rect(field_rect.centerx - w//2, field_rect.centery - h//2, w, h)
                draw_color = tuple(min(255, c+40) for c in color) if is_hover else color
                pygame.draw.rect(self.screen, draw_color, new_rect, border_radius=18)
                self.draw_shape(self.screen, shape, (255,255,255), new_rect.inflate(-60, -30))
                if selected_answer == i:
                    pygame.draw.rect(self.screen, (30,255,30), new_rect, 6, border_radius=18)
            # TIMER
            if selected_answer is None:
                elapsed_time = (pygame.time.get_ticks() - question_start_time) / 1000 if question_start_time else 0
                time_left = max(0, time_for_this_level - elapsed_time)
                bar_max_width = RIGHT_PANEL_WIDTH - 2*MARGIN
                bar_height = 22
                bar_x = LEFT_PANEL_WIDTH + MARGIN
                bar_y = start_y_fields + 2 * field_height + field_gap_y + 20
                bar_y = min(bar_y, WINDOW_HEIGHT - bar_height - 10)
                pygame.draw.rect(self.screen, (210,210,210), (bar_x, bar_y, bar_max_width, bar_height), border_radius=10)
                fill_width = int(bar_max_width * (time_left / time_for_this_level))
                if fill_width > 0:
                    pygame.draw.rect(self.screen, (90,120,220), (bar_x, bar_y, fill_width, bar_height), border_radius=10)
                timer_font = pygame.font.SysFont("Arial", 22, bold=True)
                timer_surface = timer_font.render(f"{int(time_left)+1}s", True, (30,30,30))
                self.screen.blit(timer_surface, (bar_x + bar_max_width//2 - timer_surface.get_width()//2, bar_y + bar_height//2 - timer_surface.get_height()//2))

           #sprawdzanie odpowiedzi
            if selected_answer is not None:
                if selected_answer == question.shuffled_correct:
                    msg = "Poprawna odpowiedź!"
                    color = (30,160,30)
                elif selected_answer == -1:
                    msg = f"Czas się skończył! Poprawna to: {question.shuffled_answers[question.shuffled_correct]['text']}"
                    color = (200,40,40)
                else:
                    msg = f"Błędna odpowiedź! Poprawna to: {question.shuffled_answers[question.shuffled_correct]['text']}"
                    color = (200,40,40)
                feedback_lines = wrap_text(msg, self.answer_font, RIGHT_PANEL_WIDTH - 2*MARGIN)
                feedback_height = sum(self.answer_font.get_height() for _ in feedback_lines) + (len(feedback_lines)-1)*2
                feedback_y = start_y_fields - feedback_height - 18
                for line in feedback_lines:
                    feedback_surface = self.answer_font.render(line.strip(), True, color)
                    self.screen.blit(feedback_surface, (LEFT_PANEL_WIDTH + (RIGHT_PANEL_WIDTH - feedback_surface.get_width())//2, feedback_y))
                    feedback_y += feedback_surface.get_height() + 2
            pygame.display.flip()
            event_list = pygame.event.get()
            for event in event_list:
                if event.type == pygame.QUIT:
                    pygame.quit(); exit()
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and selected_answer is None:
                    mx, my = event.pos
                    for i, field_rect in enumerate(fields):
                        if field_rect.collidepoint(mx, my):
                            selected_answer = i
                            feedback_time = pygame.time.get_ticks()
                            if i == question.shuffled_correct:
                                score += POINTS_PER_LEVEL[difficulty]
            if selected_answer is None:
                elapsed_time = (pygame.time.get_ticks() - question_start_time) / 1000 if question_start_time else 0
                if elapsed_time >= time_for_this_level:
                    selected_answer = -1
                    feedback_time = pygame.time.get_ticks()
            if selected_answer is not None and pygame.time.get_ticks() - feedback_time > 1500:
                selected_answer = None
                question_index += 1
                question_start_time = None
                feedback_time = 0
            clock.tick(60)
        self.screen.fill((245,245,245))
        end_font = pygame.font.SysFont("Arial", 44, bold=True)
        end_surface = end_font.render("KONIEC QUIZU!", True, (50,120,50))
        score_surface = pygame.font.SysFont("Arial", 36, bold=True).render(f"Twój wynik: {score} pkt", True, (30,70,180))
        self.screen.blit(end_surface, (WINDOW_WIDTH//2 - end_surface.get_width()//2, WINDOW_HEIGHT//2 - end_surface.get_height()//2 - 40))
        self.screen.blit(score_surface, (WINDOW_WIDTH//2 - score_surface.get_width()//2, WINDOW_HEIGHT//2 + 40))
        pygame.display.flip()
        pygame.time.wait(3200)
        self.score_manager.add_score(score, difficulty)

    def draw_shape(self, screen, shape, color, rect):
        center_x = rect.x + rect.w // 2
        center_y = rect.y + rect.h // 2
        size = min(rect.w, rect.h) // 3
        if shape == 'triangle':
            pygame.draw.polygon(screen, color, [
                (center_x, center_y - size),
                (center_x - size, center_y + size),
                (center_x + size, center_y + size)
            ])
        elif shape == 'diamond':
            pygame.draw.polygon(screen, color, [
                (center_x, center_y - size),
                (center_x - size, center_y),
                (center_x, center_y + size),
                (center_x + size, center_y)
            ])
        elif shape == 'circle':
            pygame.draw.circle(screen, color, (center_x, center_y), size)
        elif shape == 'square':
            pygame.draw.rect(screen, color, (center_x - size, center_y - size, 2*size, 2*size), border_radius=8)