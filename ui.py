import pygame

class UIElement:        #Bazowa klasa dla elementów interfejsu użytkownika.
    def __init__(self, rect):
        self.rect = pygame.Rect(rect)

    def draw(self, screen):
        pass

class Button(UIElement):        #Przycisk interfejsu użytkownika.
    def __init__(self, rect, text, font, color, hover_color=None, text_color=(255,255,255)):
        super().__init__(rect)
        self.text = text
        self.font = font
        self.color = color
        self.hover_color = hover_color or color
        self.text_color = text_color

    def draw(self, screen, mouse_pos):
        is_hover = self.rect.collidepoint(mouse_pos)
        color = self.hover_color if is_hover else self.color
        pygame.draw.rect(screen, color, self.rect, border_radius=12)
        text_surf = self.font.render(self.text, True, self.text_color)
        screen.blit(
            text_surf,
            (
                self.rect.centerx - text_surf.get_width() // 2,
                self.rect.centery - text_surf.get_height() // 2,
            ),
        )
        return is_hover, self.rect

    def is_clicked(self, mouse_pos, mouse_up_event):
        return self.rect.collidepoint(mouse_pos) and mouse_up_event

class ScrollBar(UIElement):     #Pasek przewijania tabeli wyników.
    def __init__(self, x, y, width, height, visible_rows, total_rows):
        super().__init__((x, y, width, height))
        self.visible_rows = visible_rows
        self.total_rows = total_rows
        self.dragging = False

    def update(self, visible_rows, total_rows):
        self.visible_rows = visible_rows
        self.total_rows = total_rows

    def get_knob(self, scroll_offset):
        if self.total_rows <= self.visible_rows:
            knob_height = self.rect.height
        else:
            knob_height = max(
                int(self.rect.height * self.visible_rows / self.total_rows), 30
            )
        if self.total_rows == self.visible_rows:
            knob_y = self.rect.y
        else:
            max_offset = self.total_rows - self.visible_rows
            knob_y = self.rect.y + int(
                (self.rect.height - knob_height) * (scroll_offset / max(1, max_offset))
            )
        return pygame.Rect(self.rect.x, knob_y, self.rect.width, knob_height)

    def draw(self, screen, scroll_offset):
        pygame.draw.rect(screen, (200, 200, 200), self.rect, border_radius=6)
        knob_rect = self.get_knob(scroll_offset)
        pygame.draw.rect(screen, (100, 150, 255), knob_rect, border_radius=6)

    def handle_event(self, event, scroll_offset):
        knob_rect = self.get_knob(scroll_offset)
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if knob_rect.collidepoint(event.pos):
                self.dragging = True
                self.drag_offset = event.pos[1] - knob_rect.y
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            self.dragging = False
        elif event.type == pygame.MOUSEMOTION and self.dragging:
            rel_y = event.pos[1] - self.drag_offset - self.rect.y
            max_offset = self.total_rows - self.visible_rows
            if max_offset > 0:
                scroll_offset = int(
                    rel_y / (self.rect.height - knob_rect.height) * max_offset
                )
                scroll_offset = max(0, min(scroll_offset, max_offset))
        elif event.type == pygame.MOUSEWHEEL:
            scroll_offset = max(
                0, min(scroll_offset - event.y, self.total_rows - self.visible_rows)
            )
        return scroll_offset