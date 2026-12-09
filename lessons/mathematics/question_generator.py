import random


def generate_addition_question():

    # Generate two random numbers
    first_number = random.randint(1, 5)
    second_number = random.randint(1, 5)

    # Calculate the correct answer
    correct_answer = first_number + second_number

    # Create a set containing the correct answer
    answers = {correct_answer}

    # Generate two incorrect answers
    while len(answers) < 3:

        wrong_answer = correct_answer + random.choice(
            [-3, -2, -1, 1, 2, 3]
        )

        if wrong_answer >= 0:
            answers.add(wrong_answer)

    # Convert the set into a list
    answers = list(answers)

    # Randomize the answer positions
    random.shuffle(answers)

    # Return all question information
    return {
        "first_number": first_number,
        "second_number": second_number,
        "correct_answer": correct_answer,
        "answers": answers
    }


# Independent testing
if __name__ == "__main__":

    for i in range(5):
        print(generate_addition_question())
