// Render only reviewed Markdown from an explicit edition. No remote inputs.
import { cp, mkdir, readFile, writeFile } from "node:fs/promises";
import { join } from "node:path";
import { createHash } from "node:crypto";

const [edition, destination, mode = "draft"] = process.argv.slice(2);
if (!edition || !destination) throw Error("Supply an edition directory and a fresh site path");
const catalogue = await readFile(join(edition, "catalogue.json"));
const { rules, principles, version, source } = JSON.parse(catalogue);
if (!/^\d+\.\d+\.\d+$/.test(version)) throw Error("Invalid edition");
const published = mode === "published";
const label = published ? "Edition" : mode === "simulation" ? "Rehearsal" : "Draft";
const release = "https://github.com/viewyonder/MeatClutch/releases/download/v" + version;
const links = ["playbook", "skill", "manager", "mcp", "installer"].map(kind => {
  const file = "meatclutch-" + kind + "-v" + version + (kind === "installer" ? ".tgz" : ".zip");
  const name = {playbook: "Playbook", skill: "Codex skill", manager: "Local manager", mcp: "MCP server", installer: "npm installer"}[kind];
  return published ? `<a class="text-link" href="${release}/${file}">${name}</a>` : name;
});
const downloads = `<h3>Get MeatClutch v${version}</h3>
  <p>${published ? "Choose what you need. The standalone playbook works offline." : "Local rehearsal only. Downloads are unavailable."}</p>
  <p>${links.join(" · ")}</p>
  <p><a class="text-link" href="install.html">Installation and verification</a> · <a class="text-link" href="history.html">Edition history</a></p>`;
const repository = "https://github.com/viewyonder/MeatClutch";
const sourceUrl = published ? repository + "/tree/" + source : repository;
const notices = `<p><a class="text-link" href="license.html">MeatClutch Source Available Licence 1.1</a> · <a class="text-link" href="${sourceUrl}">Project source</a></p>`;
const api = "api/v1/" + version;
const escape = value => Bun.escapeHTML(value);
await mkdir(destination);
await cp(new URL("assets/", import.meta.url), destination, { recursive: true });
await mkdir(join(destination, api, "rules"), { recursive: true });
await writeFile(join(destination, api, "catalogue.json"), catalogue);
await cp(join(edition, "LICENSES"), join(destination, "LICENSES"), { recursive: true });
await cp(join(edition, "LICENSES"), join(destination, api, "LICENSES"), { recursive: true });
const overview = await readFile(join(edition, "PRINCIPLES.md"), "utf8");
const overviewHtml = Bun.markdown.html(overview)
  .replace(/href="rules\/([A-Z]+-\d{2})\.md"/g, (_, id) => `href="${id.toLowerCase()}.html"`)
  .replaceAll('href="README.md"', 'href="index.html#about"')
  .replaceAll('href="LICENSE.md"', 'href="license.html"');
const licence = await readFile(join(edition, "LICENSE.md"), "utf8");
for (const [name, title, content] of [
  ["principles", "Nine principles", overviewHtml],
  ["license", "Licences", Bun.markdown.html(licence)]
]) {
  await writeFile(join(destination, name + ".html"), `<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>${title} · MeatClutch</title><link rel="stylesheet" href="style.css"></head>
<body><main class="wrap block rule"><a href="index.html#about">All questions</a>${content}${notices}</main></body></html>`);
}
const questions = new Map();
for (const rule of rules) {
  const { id, path, question, title, sha256 } = rule;
  if (!/^[A-Z]+-[0-9]{2}$/.test(id) || path !== "rules/" + id + ".md" ||
      !rule.principles.every(p => /^P\d\d$/.test(p))) throw Error("Invalid rule record");
  const bytes = await readFile(join(edition, path));
  if (createHash("sha256").update(bytes).digest("hex") !== sha256) throw Error("Changed " + id);
  await writeFile(join(destination, api, path), bytes);
  const article = Bun.markdown.html(bytes.toString(), { headings: { ids: true } })
    .replace(/href="([A-Z]+-\d{2})\.md"/g, (_, id) => `href="${id.toLowerCase()}.html"`)
    .replaceAll('href="../README.md"', 'href="index.html#about"')
    .replaceAll('href="../LICENSES/', 'href="LICENSES/')
    .replace('href="https://github.com/viewyonder/MeatClutch"', 'href="index.html"');
  const file = id.toLowerCase() + ".html";
  questions.set(id, `<a href="${file}" data-principles="${rule.principles.join(" ")}" data-title="${escape(title)}"><b>${id}</b> ${escape(question)}</a>`);
  await writeFile(join(destination, file), `<!doctype html>
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>${id} · ${escape(question)} — MeatClutch</title>
<link rel="icon" href="favicon.ico"><link rel="stylesheet" href="style.css">
</head><body>
<header><div class="wrap">
<a class="logo" href="index.html"><img src="favicon-64x64.png" alt="">MEATCLUTCH</a>
<a href="index.html#about">All questions</a></div></header>
<main class="wrap block rule">
<a class="download" href="${api}/${path}" download>Download ${id} Markdown · ${label} ${version}</a>
${mode === "draft" ? "" : `<p><a href="history.html#${id}">History for ${id}</a></p>`}
${article}
${notices}
</main></body></html>\n`);
}
const paths = [
  {
    id: "new", title: "Build something new", hint: "Make decisions you can explain.",
    prompt: "You need to import one file format. Would you add a library? What if a second format arrives next month?",
    ids: ["SIMP-02", "IO-01", "DOC-01"]
  },
  {
    id: "existing", title: "Work on existing software", hint: "Understand and challenge changes.",
    prompt: "Your AI assistant says a change is ready. What did it test, and which promises to users could still be broken?",
    ids: ["REVIEW-01", "TEST-01", "TEST-03"]
  },
  {
    id: "explore", title: "Explore unfamiliar code", hint: "Discover how it works and why.",
    prompt: "You’re reading a fork. Trace a promise in the README to the code, then look for evidence of why it works that way. You can explore without changing a file.",
    ids: ["DOC-03", "ARCH-02", "DOC-01"]
  }
];
const starts = paths.map(({id, title, hint}) =>
  `<a class="start" href="#${id}"><b aria-hidden="true"></b><span>${title}<small>${hint}</small></span></a>`);
const sections = paths.map(({id, title, prompt, ids}) => {
  const links = ids.map(rule => {
    if (!questions.has(rule)) throw Error("Missing starting question " + rule);
    return questions.get(rule);
  });
  return `<section id="${id}" class="wrap block path" tabindex="-1">
    <a class="text-link" href="#top">← Change starting point</a>
    <h2>${title}</h2><p>${prompt}</p>
    <div class="depths">${links.join("\n")}</div>
    <a class="text-link" href="#about">Explore all 26 questions ↓</a>
  </section>`;
});
const options = Object.entries(principles).map(([id, name]) =>
  `<option value="${escape(id)}">${escape(name)}</option>`);
let template = await readFile(new URL("index.html", import.meta.url), "utf8");
template = template.replace("<!--EDITION-->", label + " " + version);
if (mode !== "draft") {
  if (!/^[a-f0-9]{40}$/.test(source)) throw Error("Missing release commit");
  template = template.replace(/<!--DOWNLOADS-->[\s\S]*?<!--END-DOWNLOADS-->/, () => downloads);
  const install = await readFile(new URL("../INSTALL.md", import.meta.url), "utf8");
  await writeFile(join(destination, "install.html"), `<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Install and verify · MeatClutch</title><link rel="stylesheet" href="style.css"></head>
<body><main class="wrap block rule"><a href="index.html">Home</a><p>${label} ${version} · ${source}</p>
${Bun.markdown.html(install)}${notices}</main></body></html>`);
}
await writeFile(join(destination, "index.html"), template
  .replace("<!--NOTICES-->", () => notices)
  .replace("<!--STARTS-->", () => starts.join("\n"))
  .replace("<!--PATHS-->", () => sections.join("\n"))
  .replace("<!--OPTIONS-->", () => options.join("\n"))
  .replace("<!--QUESTIONS-->", () => [...questions.values()].join("\n")));
