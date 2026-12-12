// Draws the "Numbers" card in the profile README: a contribution heatmap for the last
// 12 months, streaks, totals and top languages, in the colours of Jae's portfolio site.
// Writes assets/stats-light.svg and assets/stats-dark.svg. Needs GITHUB_TOKEN.
// Run: GITHUB_TOKEN=... node .github/scripts/stats.mjs

import { writeFileSync, mkdirSync } from "node:fs";

const USER = process.env.STATS_USER || "bachjae";
const TOKEN = process.env.GITHUB_TOKEN;
if (!TOKEN) throw new Error("GITHUB_TOKEN is not set");

const THEMES = {
  light: {
    bg: "#EAF2EC", ink: "#14231C", muted: "#4C5E54", rule: "#C5D4CA",
    cells: ["#D3E2D8", "#A9CBB5", "#5E9E7C", "#2F7D5B", "#14231C"],
    langs: ["#14231C", "#2F7D5B", "#C8322B", "#E3A82B", "#8FA79A"],
    accent: "#C8322B",
  },
  dark: {
    bg: "#14231C", ink: "#EAF2EC", muted: "#9AAEA3", rule: "#2F4A3D",
    cells: ["#1F3329", "#2D5A44", "#3F8A65", "#7FC39C", "#E3A82B"],
    langs: ["#EAF2EC", "#3F8A65", "#C8322B", "#E3A82B", "#6F8579"],
    accent: "#E3A82B",
  },
};

async function gql(query, variables = {}) {
  const res = await fetch("https://api.github.com/graphql", {
    method: "POST",
    headers: { Authorization: `bearer ${TOKEN}`, "Content-Type": "application/json", "User-Agent": "profile-stats" },
    body: JSON.stringify({ query, variables }),
  });
  const json = await res.json();
  if (!res.ok || json.errors) throw new Error(JSON.stringify(json.errors ?? json));
  return json.data;
}

const DAYS = `contributionCalendar { totalContributions weeks { contributionDays { date contributionCount contributionLevel } } }`;

async function load() {
  const { user } = await gql(
    `query($login: String!) {
      user(login: $login) {
        createdAt
        contributionsCollection { ${DAYS} }
        repositories(ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC, first: 100) {
          totalCount
          nodes { languages(first: 10, orderBy: { field: SIZE, direction: DESC }) { edges { size node { name } } } }
        }
      }
    }`,
    { login: USER },
  );

  // Every day since the account was made, one year per query (the API's limit).
  const all = new Map();
  const now = new Date();
  for (let from = new Date(user.createdAt); from < now; ) {
    const to = new Date(Math.min(now.getTime(), from.getTime() + 365 * 864e5));
    const { user: u } = await gql(
      `query($login: String!, $from: DateTime!, $to: DateTime!) {
        user(login: $login) { contributionsCollection(from: $from, to: $to) { ${DAYS} } }
      }`,
      { login: USER, from: from.toISOString(), to: to.toISOString() },
    );
    for (const w of u.contributionsCollection.contributionCalendar.weeks)
      for (const d of w.contributionDays) all.set(d.date, d.contributionCount);
    from = to;
  }

  const langs = new Map();
  for (const repo of user.repositories.nodes)
    for (const e of repo.languages.edges) langs.set(e.node.name, (langs.get(e.node.name) ?? 0) + e.size);

  return {
    weeks: user.contributionsCollection.contributionCalendar.weeks,
    yearTotal: user.contributionsCollection.contributionCalendar.totalContributions,
    days: [...all.entries()].sort(([a], [b]) => a.localeCompare(b)),
    repos: user.repositories.totalCount,
    since: new Date(user.createdAt),
    langs: [...langs.entries()].sort((a, b) => b[1] - a[1]),
  };
}

function streaks(days) {
  let longest = 0, run = 0;
  for (const [, n] of days) { run = n > 0 ? run + 1 : 0; longest = Math.max(longest, run); }
  // Today with no contributions yet does not break the current streak.
  let i = days.length - 1;
  if (i >= 0 && days[i][1] === 0) i--;
  let current = 0;
  while (i >= 0 && days[i][1] > 0) { current++; i--; }
  return { current, longest };
}

const esc = (s) => String(s).replace(/[&<>"']/g, (c) => `&#${c.charCodeAt(0)};`);
const fmt = (n) => n.toLocaleString("en-US");
const SANS = `-apple-system, 'Segoe UI', Ubuntu, Helvetica, Arial, sans-serif`;
const SERIF = `Georgia, 'Times New Roman', serif`;
const LEVEL = { NONE: 0, FIRST_QUARTILE: 1, SECOND_QUARTILE: 2, THIRD_QUARTILE: 3, FOURTH_QUARTILE: 4 };
const MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];

function render(data, t) {
  const W = 840, P = 32, CELL = 11, GAP = 3, STEP = CELL + GAP;
  const { current, longest } = streaks(data.days);
  const total = data.days.reduce((s, [, n]) => s + n, 0);
  const sinceLabel = `${MONTHS[data.since.getUTCMonth()]} ${data.since.getUTCFullYear()}`;
  const out = [];

  // Header
  out.push(`<text x="${P}" y="${P + 14}" font-family="${SANS}" font-size="15" font-weight="700" fill="${t.ink}">The last 12 months</text>`);
  out.push(`<text x="${W - P}" y="${P + 14}" text-anchor="end" font-family="${SERIF}" font-style="italic" font-size="14" fill="${t.muted}">${fmt(data.yearTotal)} contributions</text>`);

  // Heatmap, centred
  const gridW = data.weeks.length * STEP - GAP;
  const gx = Math.round((W - gridW) / 2), gy = P + 48;
  let lastMonth = -1;
  data.weeks.forEach((w, x) => {
    const first = w.contributionDays[0];
    const m = Number(first.date.slice(5, 7)) - 1;
    if (m !== lastMonth && x < data.weeks.length - 2) {
      if (lastMonth !== -1 || Number(first.date.slice(8, 10)) <= 7)
        out.push(`<text x="${gx + x * STEP}" y="${gy - 8}" font-family="${SANS}" font-size="10" fill="${t.muted}">${MONTHS[m]}</text>`);
      lastMonth = m;
    }
    for (const d of w.contributionDays) {
      const y = new Date(d.date + "T00:00:00Z").getUTCDay();
      const fill = t.cells[LEVEL[d.contributionLevel] ?? 0];
      out.push(`<rect x="${gx + x * STEP}" y="${gy + y * STEP}" width="${CELL}" height="${CELL}" rx="2.5" fill="${fill}"><title>${d.date}: ${d.contributionCount}</title></rect>`);
    }
  });

  // Numbers
  const ny = gy + 7 * STEP + 30;
  out.push(`<line x1="${P}" y1="${ny - 8}" x2="${W - P}" y2="${ny - 8}" stroke="${t.rule}" />`);
  const stats = [
    [fmt(total), `contributions since ${sinceLabel}`],
    [`${current}`, "day current streak"],
    [`${longest}`, "day longest streak"],
    [`${data.repos}`, "public repos"],
  ];
  const colW = (W - 2 * P) / stats.length;
  stats.forEach(([n, label], i) => {
    const x = P + i * colW;
    const color = i === 1 && current > 0 ? t.accent : t.ink;
    out.push(`<text x="${x}" y="${ny + 34}" font-family="${SANS}" font-size="32" font-weight="800" letter-spacing="-1" fill="${color}">${esc(n)}</text>`);
    out.push(`<text x="${x}" y="${ny + 56}" font-family="${SERIF}" font-style="italic" font-size="13" fill="${t.muted}">${esc(label)}</text>`);
  });

  // Languages
  const ly = ny + 88;
  const top = data.langs.slice(0, 5);
  const sum = top.reduce((s, [, n]) => s + n, 0) || 1;
  out.push(`<clipPath id="bar"><rect x="${P}" y="${ly}" width="${W - 2 * P}" height="8" rx="4" /></clipPath>`);
  out.push(`<g clip-path="url(#bar)">`);
  let bx = P;
  top.forEach(([, n], i) => {
    const w = ((W - 2 * P) * n) / sum;
    out.push(`<rect x="${bx.toFixed(1)}" y="${ly}" width="${(w + 0.5).toFixed(1)}" height="8" fill="${t.langs[i]}" />`);
    bx += w;
  });
  out.push(`</g>`);
  let lx = P;
  top.forEach(([name, n], i) => {
    const pct = `${Math.round((n / sum) * 100)}%`;
    out.push(`<circle cx="${lx + 4}" cy="${ly + 27}" r="4" fill="${t.langs[i]}" />`);
    out.push(`<text x="${lx + 13}" y="${ly + 31}" font-family="${SANS}" font-size="12" fill="${t.ink}"><tspan font-weight="700">${esc(name)}</tspan> <tspan fill="${t.muted}">${pct}</tspan></text>`);
    lx += 13 + (name.length + pct.length + 1) * 7.2 + 22;
  });

  const H = ly + 31 + P - 4;
  return `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}" role="img" aria-label="${esc(`${fmt(total)} contributions, ${current}-day current streak, ${longest}-day longest streak`)}">
<rect width="${W}" height="${H}" rx="16" fill="${t.bg}" />
${out.join("\n")}
</svg>
`;
}

const data = await load();
mkdirSync("assets", { recursive: true });
for (const [name, theme] of Object.entries(THEMES)) writeFileSync(`assets/stats-${name}.svg`, render(data, theme));
console.log(`Wrote assets/stats-light.svg and assets/stats-dark.svg (${data.days.length} days, ${data.langs.length} languages)`);
