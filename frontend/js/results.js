
document.addEventListener("DOMContentLoaded", () => {
  // Results dashboard currently displays static demo data.
  // No real resume analysis is performed by this page.

  const scoreRing = document.querySelector(".score-ring");
  const scoreValue = document.querySelector(".score-inner span");

  if (scoreRing && scoreValue) {
    const score = Number(scoreValue.textContent);

    if (Number.isFinite(score) && score >= 0 && score <= 100) {
      scoreRing.style.background = `conic-gradient(
        #2563eb 0deg ${score * 3.6}deg,
        #e2e8f0 ${score * 3.6}deg 360deg
      )`;
    }
  }

  // Keep the dashboard navigation working without changing
  // the existing analyzer or backend upload flow.
  document.querySelectorAll('a[href="index.html"]').forEach((link) => {
    link.setAttribute("aria-label", "Return to ResumeIQ analyzer");
  });
});
