# Imports
import json
import random


# Deals question cards without repeats for as long as the script is running.
class Deck:
    def __init__(self, cards_file):
        self._cards = json.loads(cards_file.read_text(encoding="utf-8"))
        self._piles = {}

    def draw(self, level, kind):
        key = (level, kind)
        pile = self._piles.get(key)
        reshuffled = pile is not None and not pile

        if not pile:
            pile = self._cards[level][kind].copy()
            random.shuffle(pile)
            self._piles[key] = pile
        
        return pile.pop(), reshuffled