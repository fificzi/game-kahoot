import pygame
from ui import Button
from quiz import QuizManager
from score import ScoreManager, ScoreTable

WINDOW_WIDTH, WINDOW_HEIGHT = 1200, 700
BACKGROUND_IMG = "background.png"
QUIZ_MUSIC = "quiz.mp3"
LOBBY_MUSIC = "lobby.mp3"

class QuizApp:      #Główna klasa aplikacji quizu. Zarządza uruchomieniem gry, przełączaniem ekranów oraz muzyką.
    def __init__(self):     #Inicjalizuje okno gry, tło, muzykę oraz menedżery quizu i wyników.
        pygame.init()
        pygame.mixer.init()
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("Quiz aka Kahoot")
        self.background = pygame.image.load(BACKGROUND_IMG)
        self.quiz_manager = QuizManager(self.screen)
        self.score_manager = ScoreManager()
        self.score_table = ScoreTable(self.screen, self.score_manager)
        self.volume = 0.1
        self.current_music = None

    def play_music(self, filename, volume=0.7):     #Odtwarza określony plik muzyczny, jeśli nie gra już ten sam.
        if self.current_music == filename and pygame.mixer.music.get_busy():
            pygame.mixer.music.set_volume(volume)
            return
        pygame.mixer.music.load(filename)
        pygame.mixer.music.set_volume(volume)
        pygame.mixer.music.play(-1)
        self.current_music = filename

    def stop_music(self):       #Zatrzymuje aktualnie odtwarzaną muzykę
        pygame.mixer.music.stop()
        self.current_music = None

    def main_menu(self):        #Wyświetla menu główne wraz z przyciskami i suwakiem głośności. Obsługuje wybór akcji przez użytkownika.
        width, height = self.screen.get_size()
        big_font = pygame.font.SysFont("Arial", 48, bold=True)
        title_font = pygame.font.SysFont("Arial", 84, bold=True)
        button_width, button_height = 420, 110
        button_gap = 38

        buttons = [
            Button((width//2 - button_width//2, 170 + i*(button_height+button_gap), button_width, button_height),
                   label, big_font, (60,120,220), (90,160,255))
            for i,label in enumerate(["Graj", "Wyniki", "Wyjdź"])
        ]
        slider_width, slider_height = 230, 12
        slider_x = 40
        slider_y = height - 60
        knob_radius = 10
        slider_rect = pygame.Rect(slider_x, slider_y, slider_width, slider_height)
        dragging_slider = False
        slider_label_font = pygame.font.SysFont("Arial", 22, bold=False)
        slider_label = slider_label_font.render("Głośność muzyki", True, (60,60,60))
        slider_label_x = slider_x
        slider_label_y = slider_y - slider_label.get_height() - 2

        def get_volume_from_mouse(mx):
            ratio = min(max(mx - slider_x, 0), slider_width) / slider_width
            return round(ratio, 2)


        while True:
            self.screen.blit(self.background, (0, 0))
            title_surface = title_font.render("QUIZ", True, (30,30,30))
            self.screen.blit(title_surface, (width//2-title_surface.get_width()//2, 45))
            mx, my = pygame.mouse.get_pos()
            event_list = pygame.event.get()
            mouse_clicked = False
            for event in event_list:
                if event.type == pygame.QUIT:
                    pygame.quit(); exit()
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    if slider_rect.collidepoint(event.pos):
                        dragging_slider = True
                    mouse_clicked = True
                if event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                    dragging_slider = False
                if event.type == pygame.MOUSEMOTION and dragging_slider:
                    mx, _ = event.pos
                    self.volume = get_volume_from_mouse(mx)
                    pygame.mixer.music.set_volume(self.volume)
            for btn in buttons:
                is_hover, btn_rect = btn.draw(self.screen, (mx,my))
                if btn.is_clicked((mx,my), mouse_clicked):
                    if btn.text == "Graj":
                        return "play"
                    elif btn.text == "Wyniki":
                        return "scores"
                    elif btn.text == "Wyjdź":
                        self.stop_music(); pygame.quit(); exit()
            self.screen.blit(slider_label, (slider_label_x, slider_label_y))
            pygame.draw.rect(self.screen, (200,200,200), slider_rect, border_radius=6)
            fill_rect = pygame.Rect(slider_x, slider_y, int(slider_width*self.volume), slider_height)
            pygame.draw.rect(self.screen, (90,120,220), fill_rect, border_radius=6)
            knob_x = int(slider_x + slider_width * self.volume)
            pygame.draw.circle(self.screen, (50,90,220), (knob_x, slider_y+slider_height//2), knob_radius)
            pygame.draw.circle(self.screen, (255,255,255), (knob_x, slider_y+slider_height//2), knob_radius-4)
            slider_val_surface = slider_label_font.render(f"{int(self.volume*100)}%", True, (50,90,220))
            percent_x = slider_x + slider_width + 16
            percent_y = slider_y + slider_height//2 - slider_val_surface.get_height()//2
            self.screen.blit(slider_val_surface, (percent_x, percent_y))
            pygame.display.flip()

    def run(self):      #Główna pętla aplikacji. Obsługuje przełączanie się pomiędzy menu, quizem i wynikami.
        self.play_music(LOBBY_MUSIC, volume=self.volume)
        while True:
            action = self.main_menu()
            if action == "play":
                self.play_music(QUIZ_MUSIC, volume=self.volume)  # Switch to quiz music
                self.quiz_manager.run_quiz()
                self.play_music(LOBBY_MUSIC, volume=self.volume)  # Switch back after quiz
            elif action == "scores":
                self.score_table.run()  # Do NOT change music here!
            elif action == "quit":
                self.stop_music()
                pygame.quit()
                exit()

if __name__ == "__main__":
    app = QuizApp()
    app.run()