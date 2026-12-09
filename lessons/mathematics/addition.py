import pygame

from .question_generator import generate_addition_question


# ==========================================
# 1. CONFIGURATION
# ==========================================

WIDTH = 1280
HEIGHT = 720
FPS = 60

TOTAL_QUESTIONS = 5

WHITE = (255, 255, 255)
DARK_BLUE = (23, 52, 83)
LIGHT_GREY = (241, 245, 249)
BORDER_GREY = (203, 213, 225)

BLUE = (59, 130, 246)
ORANGE = (245, 158, 11)
GREEN = (22, 163, 74)
RED = (220, 38, 38)


# ==========================================
# 2. TEXT RENDERING
# ==========================================

def draw_text(screen, text, font, color, x, y):

    surface = font.render(text, True, color)

    rect = surface.get_rect(center=(x, y))

    screen.blit(surface, rect)


# ==========================================
# 3. BUTTON CREATION
# ==========================================

def create_answer_buttons(answers):

    buttons = []

    button_width = 280
    button_height = 120
    button_gap = 40

    total_width = (
        len(answers) * button_width
        + (len(answers) - 1) * button_gap
    )

    start_x = (WIDTH - total_width) // 2

    for index, answer in enumerate(answers):

        x = start_x + index * (
            button_width + button_gap
        )

        rect = pygame.Rect(
            x, 440, button_width, button_height
        )

        buttons.append({
            "value": answer,
            "rect": rect
        })

    return buttons


# ==========================================
# 4. REUSABLE BUTTON RENDERING
# ==========================================

def draw_button(
    screen, rect, label, font,
    background, text_color
):

    pygame.draw.rect(
        screen,
        background,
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

    draw_text(
        screen,
        label,
        font,
        text_color,
        rect.centerx,
        rect.centery
    )


# ==========================================
# 5. VISUAL MATHEMATICAL OBJECTS
# ==========================================

def draw_number_group(
    screen, number, center_x, y, color
):

    spacing = 58
    radius = 22

    start_x = center_x - (
        (number - 1) * spacing
    ) // 2

    for i in range(number):

        pygame.draw.circle(
            screen,
            color,
            (start_x + i * spacing, y),
            radius
        )


# ==========================================
# 6. MAIN APPLICATION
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
        "Arial", 36, bold=True
    )

    question_font = pygame.font.SysFont(
        "Arial", 90, bold=True
    )

    answer_font = pygame.font.SysFont(
        "Arial", 60, bold=True
    )

    normal_font = pygame.font.SysFont(
        "Arial", 28
    )

    # Initial lesson state
    question_number = 1
    score = 0

    answered = False
    finished = False

    selected_answer = None
    feedback = ""

    feedback_color = DARK_BLUE

    # Generate the first question
    question = generate_addition_question()

    buttons = create_answer_buttons(
        question["answers"]
    )

    # Navigation buttons
    next_button = pygame.Rect(
        980, 625, 250, 65
    )

    restart_button = pygame.Rect(
        490, 530, 300, 80
    )

    running = True

    # ======================================
    # 7. APPLICATION LOOP
    # ======================================

    while running:

        # Process user input
        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                running = False

            if event.type == pygame.KEYDOWN:

                if event.key == pygame.K_ESCAPE:
                    running = False

            if event.type == pygame.MOUSEBUTTONDOWN:

                if event.button != 1:
                    continue

                # Restart a completed lesson
                if finished:

                    if restart_button.collidepoint(event.pos):

                        question_number = 1
                        score = 0

                        answered = False
                        finished = False

                        selected_answer = None
                        feedback = ""
                        feedback_color = DARK_BLUE

                        question = generate_addition_question()

                        buttons = create_answer_buttons(
                            question["answers"]
                        )

                # Move to the next question
                elif answered:

                    if next_button.collidepoint(event.pos):

                        if question_number == TOTAL_QUESTIONS:

                            finished = True

                        else:

                            question_number += 1

                            question = generate_addition_question()

                            buttons = create_answer_buttons(
                                question["answers"]
                            )

                            answered = False
                            selected_answer = None
                            feedback = ""
                            feedback_color = DARK_BLUE

                # Select an answer
                else:

                    for button in buttons:

                        if button["rect"].collidepoint(event.pos):

                            selected_answer = button["value"]

                            answered = True

                            if selected_answer == question["correct_answer"]:

                                score += 1

                                feedback = "Correct! Well done!"
                                feedback_color = GREEN

                            else:

                                feedback = (
                                    "Correct answer: "
                                    + str(question["correct_answer"])
                                )

                                feedback_color = RED

                            break

        # ==================================
        # 8. RENDER THE HEADER
        # ==================================

        screen.fill(WHITE)

        pygame.draw.rect(
            screen,
            DARK_BLUE,
            (0, 0, WIDTH, 90)
        )

        draw_text(
            screen,
            "INTERACTIVE MATHEMATICS",
            title_font,
            WHITE,
            360,
            45
        )

        draw_text(
            screen,
            f"Score: {score}/{TOTAL_QUESTIONS}",
            normal_font,
            WHITE,
            1110,
            45
        )

        # ==================================
        # 9. FINAL RESULTS SCREEN
        # ==================================

        if finished:

            percentage = (
                score / TOTAL_QUESTIONS
            ) * 100

            draw_text(
                screen,
                "Lesson Completed!",
                question_font,
                DARK_BLUE,
                WIDTH // 2,
                230
            )

            draw_text(
                screen,
                f"{score} / {TOTAL_QUESTIONS}",
                question_font,
                GREEN,
                WIDTH // 2,
                350
            )

            draw_text(
                screen,
                f"Accuracy: {percentage:.0f}%",
                title_font,
                DARK_BLUE,
                WIDTH // 2,
                450
            )

            draw_button(
                screen,
                restart_button,
                "Restart Lesson",
                normal_font,
                DARK_BLUE,
                WHITE
            )

        # ==================================
        # 10. QUESTION SCREEN
        # ==================================

        else:

            draw_text(
                screen,
                f"Question {question_number} of {TOTAL_QUESTIONS}",
                normal_font,
                DARK_BLUE,
                170,
                120
            )

            # Progress bar
            progress = (
                question_number - 1 + int(answered)
            ) / TOTAL_QUESTIONS

            pygame.draw.rect(
                screen,
                LIGHT_GREY,
                (50, 148, 1180, 12),
                border_radius=6
            )

            pygame.draw.rect(
                screen,
                BLUE,
                (50, 148, int(1180 * progress), 12),
                border_radius=6
            )

            draw_text(
                screen,
                "Select the correct answer",
                normal_font,
                DARK_BLUE,
                WIDTH // 2,
                190
            )

            # Visual number groups
            draw_number_group(
                screen,
                question["first_number"],
                350,
                260,
                BLUE
            )

            draw_text(
                screen,
                "+",
                answer_font,
                DARK_BLUE,
                640,
                260
            )

            draw_number_group(
                screen,
                question["second_number"],
                930,
                260,
                ORANGE
            )

            # Mathematical expression
            expression = (
                f"{question['first_number']} + "
                f"{question['second_number']} = ?"
            )

            draw_text(
                screen,
                expression,
                question_font,
                DARK_BLUE,
                WIDTH // 2,
                360
            )

            # Render answer buttons
            for button in buttons:

                value = button["value"]
                rect = button["rect"]

                background = LIGHT_GREY
                text_color = DARK_BLUE

                if answered:

                    if value == question["correct_answer"]:

                        background = GREEN
                        text_color = WHITE

                    elif value == selected_answer:

                        background = RED
                        text_color = WHITE

                draw_button(
                    screen,
                    rect,
                    str(value),
                    answer_font,
                    background,
                    text_color
                )

            # Feedback and navigation
            if answered:

                draw_text(
                    screen,
                    feedback,
                    normal_font,
                    feedback_color,
                    WIDTH // 2,
                    590
                )

                label = "Next Question"

                if question_number == TOTAL_QUESTIONS:
                    label = "Finish Lesson"

                draw_button(
                    screen,
                    next_button,
                    label,
                    normal_font,
                    DARK_BLUE,
                    WHITE
                )

        pygame.display.flip()

        clock.tick(FPS)

    pygame.quit()


# ==========================================
# 11. ENTRY POINT
# ==========================================

if __name__ == "__main__":
    run()
