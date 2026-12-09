import pygame


# ==========================================
# 1. APPLICATION CONFIGURATION
# ==========================================

WIDTH = 1280
HEIGHT = 720
FPS = 60

WHITE = (255, 255, 255)
DARK_BLUE = (23, 52, 83)
LIGHT_GREY = (241, 245, 249)
BORDER_GREY = (203, 213, 225)

BLUE = (59, 130, 246)
ORANGE = (245, 158, 11)

GREEN = (22, 163, 74)
RED = (220, 38, 38)


# ==========================================
# 2. REUSABLE TEXT FUNCTION
# ==========================================

def draw_text(screen, text, font, color, x, y):

    text_surface = font.render(text, True, color)

    text_rect = text_surface.get_rect(
        center=(x, y)
    )

    screen.blit(text_surface, text_rect)


# ==========================================
# 3. MAIN LESSON FUNCTION
# ==========================================

def run():

    pygame.init()

    screen = pygame.display.set_mode((WIDTH, HEIGHT))

    pygame.display.set_caption(
        "Interactive Mathematics - Addition"
    )

    clock = pygame.time.Clock()

    # Fonts
    title_font = pygame.font.SysFont(
        "Arial", 42, bold=True
    )

    question_font = pygame.font.SysFont(
        "Arial", 100, bold=True
    )

    answer_font = pygame.font.SysFont(
        "Arial", 64, bold=True
    )

    instruction_font = pygame.font.SysFont(
        "Arial", 30
    )

    # Mathematical question
    first_number = 3
    second_number = 2

    correct_answer = first_number + second_number

    answers = [4, 5, 6]

    selected_answer = None
    feedback = ""
    feedback_color = DARK_BLUE

    # Button configuration
    buttons = []

    button_width = 280
    button_height = 140
    button_gap = 40

    total_width = (
        len(answers) * button_width
        + (len(answers) - 1) * button_gap
    )

    start_x = (WIDTH - total_width) // 2

    # Generate buttons
    for index, answer in enumerate(answers):

        x = start_x + index * (
            button_width + button_gap
        )

        rect = pygame.Rect(
            x, 460, button_width, button_height
        )

        buttons.append({
            "value": answer,
            "rect": rect
        })

    running = True

    # ======================================
    # 4. MAIN APPLICATION LOOP
    # ======================================

    while running:

        # Process events
        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                running = False

            if event.type == pygame.KEYDOWN:

                if event.key == pygame.K_ESCAPE:
                    running = False

                # Reset the current question
                if event.key == pygame.K_r:
                    selected_answer = None
                    feedback = ""

            if event.type == pygame.MOUSEBUTTONDOWN:

                if event.button == 1:

                    for button in buttons:

                        if button["rect"].collidepoint(
                            event.pos
                        ):

                            selected_answer = button["value"]

                            if selected_answer == correct_answer:

                                feedback = "Correct! Well done!"
                                feedback_color = GREEN

                            else:

                                feedback = "Incorrect. Try again!"
                                feedback_color = RED

        # ==================================
        # 5. RENDER THE INTERFACE
        # ==================================

        screen.fill(WHITE)

        # Header
        pygame.draw.rect(
            screen,
            DARK_BLUE,
            (0, 0, WIDTH, 90)
        )

        draw_text(
            screen,
            "INTERACTIVE MATHEMATICS - ADDITION",
            title_font,
            WHITE,
            WIDTH // 2,
            45
        )

        # Instructions
        draw_text(
            screen,
            "Select the correct answer",
            instruction_font,
            DARK_BLUE,
            WIDTH // 2,
            150
        )

        # First group of objects
        for i in range(first_number):

            pygame.draw.circle(
                screen,
                BLUE,
                (430 + i * 65, 240),
                25
            )

        # Plus sign
        draw_text(
            screen, "+", answer_font,
            DARK_BLUE, 640, 240
        )

        # Second group of objects
        for i in range(second_number):

            pygame.draw.circle(
                screen,
                ORANGE,
                (720 + i * 65, 240),
                25
            )

        # Mathematical question
        question = f"{first_number} + {second_number} = ?"

        draw_text(
            screen,
            question,
            question_font,
            DARK_BLUE,
            WIDTH // 2,
            365
        )

        # Answer buttons
        for button in buttons:

            rect = button["rect"]
            value = button["value"]

            button_color = LIGHT_GREY

            if selected_answer == value:

                if value == correct_answer:
                    button_color = GREEN

                else:
                    button_color = RED

            pygame.draw.rect(
                screen,
                button_color,
                rect,
                border_radius=18
            )

            pygame.draw.rect(
                screen,
                BORDER_GREY,
                rect,
                width=2,
                border_radius=18
            )

            text_color = DARK_BLUE

            if selected_answer == value:
                text_color = WHITE

            draw_text(
                screen,
                str(value),
                answer_font,
                text_color,
                rect.centerx,
                rect.centery
            )

        # Feedback
        draw_text(
            screen,
            feedback,
            instruction_font,
            feedback_color,
            WIDTH // 2,
            660
        )

        pygame.display.flip()

        clock.tick(FPS)

    pygame.quit()


# ==========================================
# 6. ENTRY POINT
# ==========================================

if __name__ == "__main__":
    run()
