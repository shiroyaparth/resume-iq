
document.addEventListener("DOMContentLoaded", () => {
  const searchInput = document.getElementById("history-search");
  const statusFilter = document.getElementById("status-filter");
  const historyList = document.getElementById("history-list");
  const emptyState = document.getElementById("empty-state");
  const visibleCount = document.getElementById("visible-count");
  const totalCount = document.getElementById("total-count");
  const completedCount = document.getElementById("completed-count");

  if (!searchInput || !statusFilter || !historyList) return;

  const rows = Array.from(historyList.querySelectorAll("tr"));

  totalCount.textContent = rows.length;
  completedCount.textContent = rows.filter(
    (row) => row.dataset.status === "completed"
  ).length;

  function filterHistory() {
    const searchTerm = searchInput.value.trim().toLowerCase();
    const selectedStatus = statusFilter.value;

    let visibleRows = 0;

    rows.forEach((row) => {
      const resumeName = row.dataset.name || "";
      const status = row.dataset.status || "";

      const matchesSearch = resumeName.includes(searchTerm);
      const matchesStatus =
        selectedStatus === "all" || status === selectedStatus;

      const shouldShow = matchesSearch && matchesStatus;

      row.hidden = !shouldShow;

      if (shouldShow) visibleRows++;
    });

    visibleCount.textContent = visibleRows;
    emptyState.classList.toggle("hidden", visibleRows !== 0);
  }

  searchInput.addEventListener("input", filterHistory);
  statusFilter.addEventListener("change", filterHistory);

  filterHistory();
});
