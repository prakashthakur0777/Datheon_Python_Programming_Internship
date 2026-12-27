from __future__ import annotations

import random
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

MAX_MISTAKES = 6
MIN_WORD_LEN = 3
MAX_WORD_LEN = 14

WORD_FILES = (
    "google-10000-english-no-swears (1).txt",
    "google-10000-english-no-swears.txt",
)

FALLBACK_WORDS = (
    "PYTHON",
    "TERMINAL",
    "COMPILER",
    "ALGORITHM",
    "VARIABLE",
    "FUNCTION",
    "KEYBOARD",
    "NETWORK",
)

STAGES = (
    """
      +----+
      |    |
           |
           |
           |
           |
    ==================
    """,
    """
      +----+
      |    |
      O    |
           |
           |
           |
    ==================
    """,
    """
      +----+
      |    |
      O    |
      |    |
           |
           |
    ==================
    """,
    """
      +----+
      |    |
      O    |
     /|    |
           |
           |
    ==================
    """,
    """
      +----+
      |    |
      O    |
     /|\\   |
           |
           |
    ==================
    """,
    """
      +----+
      |    |
      O    |
     /|\\   |
     /     |
           |
    ==================
    """,
    """
      +----+
      |    |
      O    |
     /|\\   |
     / \\   |
           |
    ==================
    """,
)

NON_ALPHA_RE = re.compile(r"[^A-Za-z]")


@dataclass
class RoundState:
    secret: str
    guessed: set[str] = field(default_factory=set)
    mistakes: int = 0
    note: str = ""

    @property
    def lives_left(self) -> int:
        return MAX_MISTAKES - self.mistakes

    @property
    def is_won(self) -> bool:
        return all(ch in self.guessed for ch in self.secret)

    @property
    def is_lost(self) -> bool:
        return self.mistakes >= MAX_MISTAKES

    def slots(self) -> list[str]:
        return [ch if ch in self.guessed else "_" for ch in self.secret]

    def apply_guess(self, raw: str) -> None:
        letter = raw.strip().upper()
        if len(letter) != 1 or not letter.isalpha():
            self.note = "Enter a single letter (A-Z)."
            return

        if letter in self.guessed:
            self.note = f"'{letter}' already used (no penalty)."
            return

        self.guessed.add(letter)
        if letter in self.secret:
            self.note = f"Good guess: '{letter}'."
        else:
            self.mistakes += 1
            self.note = f"Wrong guess: '{letter}'."


def resolve_word_file(custom_path: str | None) -> Path | None:
    candidates: list[Path] = []
    if custom_path:
        candidates.append(Path(custom_path))

    here = Path(__file__).resolve().parent
    for name in WORD_FILES:
        candidates.append(here / name)

    for path in candidates:
        if path.is_file():
            return path
    return None


def load_words(custom_path: str | None = None) -> tuple[list[str], str]:
    target = resolve_word_file(custom_path)
    if target is None:
        return list(FALLBACK_WORDS), "fallback word list"

    words: list[str] = []
    seen: set[str] = set()

    with target.open("r", encoding="utf-8", errors="ignore") as fh:
        for line in fh:
            word = NON_ALPHA_RE.sub("", line).upper()
            if MIN_WORD_LEN <= len(word) <= MAX_WORD_LEN and word not in seen:
                seen.add(word)
                words.append(word)

    if not words:
        return list(FALLBACK_WORDS), f"fallback word list ({target.name} empty)"

    return words, f"{len(words)} words from {target.name}"


def render_board(state: RoundState) -> None:
    used = ", ".join(sorted(state.guessed)) if state.guessed else "-"
    print(STAGES[state.mistakes].rstrip())
    print(f"Used letters: {used}")
    print(f"Lifes: {state.lives_left} ♥")
    print()
    print(state.slots())
    print()
    print(f"The word has {len(state.secret)} letters.")
    if state.note:
        print(state.note)


def play_round(words: list[str]) -> bool:
    state = RoundState(secret=random.choice(words))

    while not state.is_won and not state.is_lost:
        print()
        render_board(state)
        try:
            raw = input("Choose a letter: ")
        except (EOFError, KeyboardInterrupt):
            print("\nGame exited.")
            raise SystemExit(0)
        state.apply_guess(raw)

    print()
    render_board(state)
    print("=" * 34)
    if state.is_won:
        print(f"YOU WIN! Word: {state.secret}")
        print("=" * 34)
        return True

    print(f"GAME OVER! Word was: {state.secret}")
    print("=" * 34)
    return False


def main(argv: list[str]) -> int:
    custom_path = argv[1] if len(argv) > 1 else None
    words, source = load_words(custom_path)
    print(f"Hangman CLI ({source})")

    wins = 0
    rounds = 0

    while True:
        rounds += 1
        if play_round(words):
            wins += 1
        try:
            again = input("Play again? (y/n): ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if again not in ("y", "yes"):
            break

    print(f"\nSession summary: {wins}/{rounds} won.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))