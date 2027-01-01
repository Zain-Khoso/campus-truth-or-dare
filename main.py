# Imports
from pathlib import Path

from game import Game

SETTINGS = {
    "title": "🎓 CAMPUS TRUTH OR DARE 🎓",
    "cards_file": Path(__file__).with_name("truths-and-dares.json"),
    "levels": {"🙂 Chill": "chill", "🌶  Spicy": "spicy", "🔥 Savage": "savage"},
    "points": {"truth": 1, "dare": 2},
    "penalty": 1,
    "min_players": 2,
}

if __name__ == "__main__":
    Game(SETTINGS).run()