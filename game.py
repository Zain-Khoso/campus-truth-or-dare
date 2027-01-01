# Imports
import random
import time
import winsound

import questionary
from rich.align import Align
from rich.console import Console
from rich.live import Live
from rich.markup import escape
from rich.panel import Panel
from rich.table import Table

from deck import Deck


class Game:
    # Setup
    def __init__(self, settings):
        self.settings = settings
        self.console = Console()
        self.deck = Deck(settings["cards_file"])
        self.level = None
        self.players = []
        self.scores = {}
        self.bag = []
        self.last_player = None


    # Show the main menu until the user exits.
    def run(self):
        try:
            while True:
                self._header()
            
                if self._select("Main menu:", ["New game", "Exit"]) == "Exit":
                    break
            
                self._play()
        except KeyboardInterrupt:
            pass
        
        self.console.print("[magenta]Bye! See you on campus. 👋[/]")

    def _play(self):
        self._setup()

        try:
            while True:
                self._header()
                player = self._next_player()
                self._spin(player)
                self._play_turn(player)

                if not self._continue_playing():
                    break

        except KeyboardInterrupt:
            pass

        self._finale()

    # Collect players and spice level, and reset the last game's state.
    def _setup(self):
        self._header()
        self.players = self._ask_players()
        levels = self.settings["levels"]
        self.level = levels[self._select("Spice level:", list(levels))]
        self.scores = {p: {"points": 0, "truth": 0, "dare": 0, "chicken": 0}
                       for p in self.players}
        self.bag = []
        self.last_player = None

    def _ask_players(self):
        minimum = self.settings["min_players"]
        self.console.print("Enter names one at a time. Leave blank when done.\n")
        players = []
       
        while True:
            name = questionary.text(f"Player {len(players) + 1}:").unsafe_ask().strip()
            if not name:
                if len(players) >= minimum:
                    return players
                self.console.print(f"[red]You need at least {minimum} players.[/]")
            elif name.lower() in (p.lower() for p in players):
                self.console.print("[red]That name is taken.[/]")
            else:
                players.append(name)

    # Everyone gets one turn per cycle, and nobody goes twice in a row.
    def _next_player(self):
        if not self.bag:
            self.bag = random.sample(self.players, len(self.players))
        
            if self.bag[-1] == self.last_player:
                self.bag.reverse()
        
        self.last_player = self.bag.pop()
        return self.last_player

    def _spin(self, chosen):
        count = len(self.players)
        steps = 18 + random.randrange(count)
        target = self.players.index(chosen)

        with Live(console=self.console, refresh_per_second=30) as live:
            for i in range(steps):
                name = self.players[(target - (steps - 1 - i)) % count]
                live.update(Panel(Align.center(f"[bold cyan]{escape(name)}[/]"),
                                  title="Spinning...", border_style="cyan"))
                winsound.Beep(700, 30)
                time.sleep(0.03 + 0.25 * (i / steps) ** 3)
            live.update(Panel(Align.center(f"[bold green]👉 {escape(chosen)} 👈[/]"),
                              title="It's your turn!", border_style="green"))

        winsound.Beep(1200, 250)

    def _play_turn(self, player):
        choice = self._select(f"{player}, pick one:", ["Truth", "Dare"])
        kind = choice.lower()
        card, reshuffled = self.deck.draw(self.level, kind)
        
        if reshuffled:
            self.console.print("[yellow]All those cards are used up. Reshuffling![/]")
        
        self.console.print(Panel(Align.center(f"[bold]{escape(card)}[/]"), title=choice.upper(),
                                 border_style="blue" if kind == "truth" else "red",
                                 padding=(1, 4)))

        done, chicken = "✅ Did it", "🐔 Chickened out"
        completed = self._select("Group verdict:", [done, chicken]) == done
        self._record(player, kind, completed)

    def _record(self, player, kind, completed):
        stats = self.scores[player]
        
        if completed:
            points = self.settings["points"][kind]
            stats[kind] += 1
            stats["points"] += points
            self.console.print(f"[green]+{points} point(s)![/]")
        
        else:
            penalty = self.settings["penalty"]
            stats["chicken"] += 1
            stats["points"] -= penalty
            self.console.print(f"[red]Bawk bawk! -{penalty} point(s)[/]")
            winsound.Beep(220, 500)

    def _continue_playing(self):
        while True:
            action = self._select("What next?", ["Next spin", "Scoreboard", "End game"])
            
            if action != "Scoreboard":
                return action == "Next spin"
            
            self._show_scores("Scoreboard")

    def _select(self, message, choices):
        return questionary.select(message, choices=choices).unsafe_ask()

    def _header(self):
        self.console.clear()
        self.console.print(Panel(Align.center(f"[bold magenta]{self.settings['title']}[/]"),
                                 border_style="magenta"))

    def _show_scores(self, title):
        table = Table(title=title, header_style="bold magenta")
        
        for column in ("Player", "Points", "Truths", "Dares", "Chickened"):
            table.add_column(column, justify="left" if column == "Player" else "right")
        
        ranked = sorted(self.scores.items(), key=lambda item: item[1]["points"], reverse=True)
        
        for name, s in ranked:
            table.add_row(escape(name), str(s["points"]), str(s["truth"]),
                          str(s["dare"]), str(s["chicken"]))
        
        self.console.print(table)

    def _finale(self):
        self._header()
        self._show_scores("🏆 Final Leaderboard 🏆")
        awards = [("🦁 Most Fearless", "dare"), ("🗣  Open Book", "truth"),
                  ("🐔 Certified Chicken", "chicken")]
        
        for title, key in awards:
            best = max(s[key] for s in self.scores.values())
        
            if best:
                winners = ", ".join(n for n, s in self.scores.items() if s[key] == best)
                self.console.print(f"{title}: [bold]{escape(winners)}[/]")
        
        questionary.press_any_key_to_continue("\nPress any key for the main menu...").unsafe_ask()