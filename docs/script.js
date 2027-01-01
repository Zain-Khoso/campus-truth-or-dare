// Constants
const GITHUB_USER = "zain-khoso";
const REPO = "campus-truth-or-dare";
const LINKEDIN = "https://www.linkedin.com/in/zain-khoso";
const github = `https://github.com/${GITHUB_USER}`;
const links = {
  github,
  linkedin: LINKEDIN,
  repo: `${github}/${REPO}`,
  download: `${github}/${REPO}/releases/latest/download/CampusTruthOrDare.exe`,
};
const players = ["Haiqa", "Zain", "Hassan", "Assawara"];
const turns = [
  {
    player: 1,
    type: "Dare",
    card: "Explain Ohm's law as if you are confessing your love to it.",
    points: 2,
  },
  {
    player: 3,
    type: "Truth",
    card: "Have you ever given a proxy attendance or asked for one?",
    points: 1,
  },
  {
    player: 2,
    type: "Dare",
    card: "Give a farewell speech to your sleep schedule.",
    points: 2,
  },
];
const screen = document.getElementById("screen");

document
  .querySelectorAll("[data-link]")
  .forEach((a) => (a.href = links[a.dataset.link]));

const wait = (ms) => new Promise((done) => setTimeout(done, ms));

const add = (text, className) => {
  const el = document.createElement("div");
  el.className = className;
  el.textContent = text;
  screen.append(el);
  return el;
};

const showCard = (turn) => {
  const el = add(`${turn.type.toUpperCase()}: ${turn.card}`, "box card");
  el.style.setProperty(
    "--c",
    turn.type === "Truth" ? "var(--cool)" : "var(--hot)",
  );
};

async function play() {
  for (let t = 0; ; t = (t + 1) % turns.length) {
    const turn = turns[t];
    screen.replaceChildren();
    const spinner = add("", "box spin");
    const steps = 12 + turn.player;
    for (let i = 0; i <= steps; i++) {
      spinner.textContent = players[i % players.length];
      await wait(60 + 280 * (i / steps) ** 3);
    }
    spinner.textContent = `👉 ${players[turn.player]} 👈`;
    await wait(700);
    add(`> ${turn.type}`, "pick");
    await wait(600);
    showCard(turn);
    await wait(2600);
    add(`✅ Did it! +${turn.points}`, "pick");
    await wait(1800);
  }
}

if (matchMedia("(prefers-reduced-motion: reduce)").matches) {
  add("👉 Sara 👈", "box spin");
  showCard(turns[0]);
} else {
  play();
}
