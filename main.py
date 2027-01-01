"""Campus Truth or Dare, a party game for the Windows terminal."""
import json
import random
import time
import winsound
from pathlib import Path

import questionary
from rich.align import Align
from rich.console import Console
from rich.live import Live
from rich.markup import escape
from rich.panel import Panel
from rich.table import Table

console = Console()
CARDS_FILE = Path(__file__).with_name("truth-and-dares.json")
LEVELS = {"🙂 Chill": "chill", "🌶  Spicy": "spicy", "🔥 Savage": "savage"}
POINTS = {"truth": 1, "dare": 2}
PENALTY = 1


class Deck:
    """Deals cards without repeats for as long as the script is running."""

    def __init__(self, cards):
        self.cards = cards
        self.piles = {}

    def draw(self, level, kind):
        pile = self.piles.get((level, kind))
        if not pile:
            if pile is not None:
                console.print("[yellow]All those cards are used up. Reshuffling![/]")
            pile = self.cards[level][kind].copy()
            random.shuffle(pile)
            self.piles[(level, kind)] = pile
        return pile.pop()


def select(message, choices):
    return questionary.select(message, choices=choices).unsafe_ask()


def header():
    console.clear()
    console.print(Panel(Align.center("[bold magenta]🎓 CAMPUS TRUTH OR DARE 🎓[/]"),
                        border_style="magenta"))


def get_players():
    console.print("Enter names one at a time. Leave blank when done.\n")
    players = []
    while True:
        name = questionary.text(f"Player {len(players) + 1}:").unsafe_ask().strip()
        if not name:
            if len(players) >= 2:
                return players
            console.print("[red]You need at least 2 players.[/]")
        elif name.lower() in (p.lower() for p in players):
            console.print("[red]That name is taken.[/]")
        else:
            players.append(name)


def next_player(bag, players, last):
    """Everyone gets one turn per cycle, and nobody goes twice in a row."""
    if not bag:
        bag.extend(random.sample(players, len(players)))
        if bag[-1] == last:
            bag.reverse()
    return bag.pop()


def spin(players, chosen):
    steps = 18 + random.randrange(len(players))
    target = players.index(chosen)
    with Live(console=console, refresh_per_second=30) as live:
        for i in range(steps):
            name = players[(target - (steps - 1 - i)) % len(players)]
            live.update(Panel(Align.center(f"[bold cyan]{escape(name)}[/]"),
                              title="Spinning...", border_style="cyan"))
            winsound.Beep(700, 30)
            time.sleep(0.03 + 0.25 * (i / steps) ** 3)
        live.update(Panel(Align.center(f"[bold green]👉 {escape(chosen)} 👈[/]"),
                          title="It's your turn!", border_style="green"))
    winsound.Beep(1200, 250)


def show_scores(scores, title):
    table = Table(title=title, header_style="bold magenta")
    for column in ("Player", "Points", "Truths", "Dares", "Chickened"):
        table.add_column(column, justify="left" if column == "Player" else "right")
    ranked = sorted(scores.items(), key=lambda item: item[1]["points"], reverse=True)
    for name, s in ranked:
        table.add_row(escape(name), str(s["points"]), str(s["truth"]),
                      str(s["dare"]), str(s["chicken"]))
    console.print(table)


def finale(scores):
    header()
    show_scores(scores, "🏆 Final Leaderboard 🏆")
    awards = [("🦁 Most Fearless", "dare"), ("🗣  Open Book", "truth"),
              ("🐔 Certified Chicken", "chicken")]
    for title, key in awards:
        best = max(s[key] for s in scores.values())
        if best:
            winners = ", ".join(n for n, s in scores.items() if s[key] == best)
            console.print(f"{title}: [bold]{escape(winners)}[/]")
    questionary.press_any_key_to_continue("\nPress any key for the main menu...").unsafe_ask()


def play_turn(deck, level, player, stats):
    choice = select(f"{player}, pick one:", ["Truth", "Dare"])
    kind = choice.lower()
    color = "blue" if kind == "truth" else "red"
    console.print(Panel(Align.center(f"[bold]{escape(deck.draw(level, kind))}[/]"),
                        title=choice.upper(), border_style=color, padding=(1, 4)))

    done, chicken = "✅ Did it", "🐔 Chickened out"
    if select("Group verdict:", [done, chicken]) == done:
        stats[kind] += 1
        stats["points"] += POINTS[kind]
        console.print(f"[green]+{POINTS[kind]} point(s)![/]")
    else:
        stats["chicken"] += 1
        stats["points"] -= PENALTY
        console.print(f"[red]Bawk bawk! -{PENALTY} point[/]")
        winsound.Beep(220, 500)


def play_game(deck):
    header()
    players = get_players()
    level = LEVELS[select("Spice level:", list(LEVELS))]
    scores = {p: {"points": 0, "truth": 0, "dare": 0, "chicken": 0} for p in players}
    bag, last = [], None

    try:
        while True:
            header()
            last = next_player(bag, players, last)
            spin(players, last)
            play_turn(deck, level, last, scores[last])

            while True:
                action = select("What next?", ["Next spin", "Scoreboard", "End game"])
                if action != "Scoreboard":
                    break
                show_scores(scores, "Scoreboard")
            if action == "End game":
                break
    except KeyboardInterrupt:
        pass  # Ctrl+C during a turn also ends the game
    finale(scores)


def main():
    deck = Deck(json.loads(CARDS_FILE.read_text(encoding="utf-8")))
    try:
        while True:
            header()
            if select("Main menu:", ["New game", "Exit"]) == "Exit":
                break
            play_game(deck)
    except KeyboardInterrupt:
        pass
    console.print("[magenta]Bye! See you on campus. 👋[/]")


if __name__ == "__main__":
    main()