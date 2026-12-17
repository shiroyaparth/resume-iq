document.addEventListener("DOMContentLoaded", () => {
  const raw = sessionStorage.getItem("analysisResult");
  if (!raw) {
    window.location.href = "index.html";
    return;
  }

  let data;
  try {
    data = JSON.parse(raw);
  } catch {
    window.location.href = "index.html";
    return;
  }

  const $ = (id) => document.getElementById(id);

  function fillChips(container, items, className) {
    container.innerHTML = "";
    items.forEach((text) => {
      const span = document.createElement("span");
      span.className = className;
      span.textContent = text;
      container.appendChild(span);
    });
  }

  function fillList(container, items, icon) {
    container.innerHTML = "";
    items.forEach((text) => {
      const li = document.createElement("li");
      const i = document.createElement("span");
      i.className = "material-symbols-outlined";
      i.textContent = icon;
      li.appendChild(i);
      li.appendChild(document.createTextNode(" " + text));
      container.appendChild(li);
    });
  }

  // Score ring and label
  const score = data.match_score;
  $("score-value").textContent = score;
  $("score-label").textContent = data.label;
  document.querySelector(".score-ring").style.background =
    `conic-gradient(#2563eb 0deg ${score * 3.6}deg, #e2e8f0 ${score * 3.6}deg 360deg)`;

  // Keyword card
  const k = data.keywords;
  const percent = k.total ? Math.round((k.matched_count / k.total) * 100) : 0;
  $("kw-matched-count").textContent = k.matched_count;
  $("kw-total").textContent = k.total;
  $("kw-progress").style.width = percent + "%";
  $("kw-percent").textContent = percent + "% match";

  // Skills card
  $("skills-count").textContent = data.skills.length;
  fillChips($("skills-tags"), data.skills.slice(0, 6), "mini-tag");

  // Keyword lists
  fillChips($("matched-list"), k.matched, "keyword matched");
  fillChips($("missing-list"), k.missing, "keyword missing");

  // Strengths and improvements
  fillList($("strengths-list"), data.strengths, "check_circle");
  fillList($("improvements-list"), data.improvements, "lightbulb");

  // Recommendations
  const rec = $("recommendation-list");
  rec.innerHTML = "";
  data.recommendations.forEach((r, index) => {
    const item = document.createElement("div");
    item.className = "recommendation-item";

    const num = document.createElement("span");
    num.className = "recommendation-number";
    num.textContent = String(index + 1).padStart(2, "0");

    const box = document.createElement("div");
    const h3 = document.createElement("h3");
    h3.textContent = r.title;
    const p = document.createElement("p");
    p.textContent = r.description;

    box.append(h3, p);
    item.append(num, box);
    rec.appendChild(item);
  });
  // ---- AI v2 sections (all optional; old History rows don't have them) ----
  const addText = (parent, tag, text, cls) => {
    const el = document.createElement(tag);
    if (cls) el.className = cls;
    el.textContent = text;
    parent.appendChild(el);
    return el;
  };

  const hasV2 = data.summary || data.category_scores || data.requirements;

  if (hasV2) {
    $("ai-extra").hidden = false;

    // Overall assessment
    if (data.summary) {
      $("summary-text").textContent = data.summary.assessment || "";
      $("summary-suitability").textContent = data.summary.suitability || "";
      fillChips($("summary-strong"), data.summary.strongest_areas || [], "keyword matched");
      fillChips($("summary-gaps"), data.summary.biggest_gaps || [], "keyword missing");
    } else {
      $("summary-card").hidden = true;
    }

    // Score breakdown (progress bars)
    const cats = data.category_scores || [];
    const catList = $("category-list");
    catList.innerHTML = "";
    cats.forEach((c) => {
      const row = document.createElement("div");
      const head = addText(row, "div", "", "flex justify-between text-sm font-semibold mb-1");
      addText(head, "span", c.label);
      addText(head, "span", c.score + "%");
      const track = addText(row, "div", "", "progress-track");
      const fill = addText(track, "div", "", "progress-fill");
      fill.style.width = c.score + "%";
      catList.appendChild(row);
    });
    $("category-card").hidden = cats.length === 0;

    // Requirement evidence
    const reqs = data.requirements || [];
    const reqList = $("requirements-list");
    reqList.innerHTML = "";
    reqs.forEach((r) => {
      const row = document.createElement("div");
      row.className = "recommendation-item";
      const box = document.createElement("div");
      addText(box, "h3", `${r.name} (${r.importance} · ${r.status})`);
      addText(box, "p", r.evidence ? `Evidence: ${r.evidence}` : "No evidence found in the resume.");
      row.appendChild(box);
      reqList.appendChild(row);
    });
    $("requirements-card").hidden = reqs.length === 0;

    // Project recommendations
    const projects = data.project_recommendations || [];
    const projectList = $("project-list");
    projectList.innerHTML = "";
    projects.forEach((p) => addText(projectList, "li", `${p.title}: ${p.description}`));
    $("project-card").hidden = projects.length === 0;

    // Resume writing improvements
    const writing = data.resume_writing_improvements || [];
    const writingList = $("writing-list");
    writingList.innerHTML = "";
    writing.forEach((w) => addText(writingList, "li", `${w.issue} → ${w.suggestion}`));
    $("writing-card").hidden = writing.length === 0;
  }
});