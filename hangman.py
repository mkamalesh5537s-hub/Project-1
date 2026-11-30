import random

# Hangman Game - Datheon Python Programming Internship

WORDS = ["python", "computer", "hospital", "biomedical", "programming"]

HANGMAN_ART = [
    """
     +---+
         |
         |
         |
        ===
    """,
    """
     +---+
     O   |
         |
         |
        ===
    """,
    """
     +---+
     O   |
     |   |
         |
        ===
    """,
    """
     +---+
     O   |
    /|   |
         |
        ===
    """,
    """
     +---+
     O   |
    /|\\  |
         |
        ===
    """,
    """
     +---+
     O   |
    /|\\  |
    /    |
        ===
    """,
    """
     +---+
     O   |
    /|\\  |
    / \\  |
        ===
    """
]


def play_hangman():
    secret_word = random.choice(WORDS)
    guessed_letters = set()
    wrong_guesses = 0
    max_attempts = 6

    print("=" * 32)
    print("           HANGMAN GAME")
    print("=" * 32)
    print("Guess the hidden word. You have 6 attempts!")

    while wrong_guesses < max_attempts:
        print(HANGMAN_ART[wrong_guesses])

        display_word = " ".join(
            letter if letter in guessed_letters else "_"
            for letter in secret_word
        )
        print("Word:", display_word)
        print("Guessed letters:", ", ".join(sorted(guessed_letters)) or "None")
        print("Attempts left:", max_attempts - wrong_guesses)

        if all(letter in guessed_letters for letter in secret_word):
            print("\nCongratulations! You won!")
            print("The word was:", secret_word)
            return

        guess = input("\nEnter one letter: ").lower().strip()

        if len(guess) != 1 or not guess.isalpha():
            print("Please enter exactly one alphabet letter.")
            continue

        if guess in guessed_letters:
            print("You already guessed that letter. Try another.")
            continue

        guessed_letters.add(guess)

        if guess in secret_word:
            print("Correct guess!")
        else:
            wrong_guesses += 1
            print("Wrong guess!")

    print(HANGMAN_ART[wrong_guesses])
    print("\nGame over! You lost.")
    print("The correct word was:", secret_word)


if __name__ == "__main__":
    play_hangman()
