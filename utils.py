def wrap_text(text, font, max_width):
    words = text.split(' ')
    lines, current_line = [], ''
    for word in words:
        test_line = current_line + word + ' '
        if font.size(test_line)[0] <= max_width:
            current_line = test_line
        else:
            if current_line == "":
                lines.append(word)
                current_line = ""
            else:
                lines.append(current_line)
                current_line = word + ' '
    if current_line:
        lines.append(current_line)
    return [line.strip() for line in lines]

def fit_text_to_rect(text, font_name, font_size, font_bold, max_width, max_height):
    import pygame
    current_font_size = font_size
    while current_font_size >= 10:
        font = pygame.font.SysFont(font_name, current_font_size, bold=font_bold)
        lines = wrap_text(text, font, max_width)
        total_height = sum(font.get_height() for _ in lines)
        if total_height <= max_height and all(font.size(line)[0] <= max_width for line in lines):
            return font, lines
        current_font_size -= 1
    font = pygame.font.SysFont(font_name, 10, bold=font_bold)
    return font, wrap_text(text, font, max_width)