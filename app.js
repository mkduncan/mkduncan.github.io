document.getElementById("year").textContent = new Date().getFullYear();

function el(tag, attrs, text) {
  const node = document.createElement(tag);
  Object.assign(node, attrs || {});
  if (text) node.textContent = text;
  return node;
}

function renderProject(p) {
  const card = el("article", { className: "card" });

  if (p.image) card.append(el("img", { src: p.image, alt: "", loading: "lazy" }));

  const body = el("div", { className: "card-body" });
  body.append(el("h3", null, p.name));
  if (p.description) body.append(el("p", null, p.description));

  if (p.tags && p.tags.length) {
    const tags = el("ul", { className: "tags" });
    p.tags.forEach((t) => tags.append(el("li", null, t)));
    body.append(tags);
  }

  const links = el("div", { className: "links" });
  if (p.repo) links.append(el("a", { href: p.repo }, "Source"));
  if (p.demo) links.append(el("a", { href: p.demo }, "Live demo"));
  body.append(links);

  card.append(body);
  return card;
}

fetch("projects.json", { cache: "no-cache" })
  .then((r) => r.json())
  .then((projects) => {
    const grid = document.getElementById("projects");
    projects.forEach((p) => grid.append(renderProject(p)));
    document.getElementById("empty").hidden = projects.length > 0;
  })
  .catch(() => {
    document.getElementById("empty").hidden = false;
  });
