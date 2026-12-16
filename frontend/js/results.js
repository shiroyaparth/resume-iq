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
});