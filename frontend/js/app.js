
(() => {
  "use strict";

  const fileInput = document.getElementById("resume-input");
  const dropzone = document.getElementById("dropzone");
  const uploadedCard = document.getElementById("uploaded-file-card");
  const fileName = document.getElementById("file-name");
  const fileSize = document.getElementById("file-size");
  const removeFileButton = document.getElementById("remove-file-btn");

  const jdTextarea = document.getElementById("jd-textarea");
  const jdCounter = document.getElementById("jd-counter");
  const sampleJdButton = document.getElementById("sample-jd-btn");
  const clearJdButton = document.getElementById("clear-jd-btn");

  const analyzeButton = document.getElementById("analyze-btn");
  const analyzeIcon = document.getElementById("analyze-icon");
  const analyzeSpinner = document.getElementById("analyze-spinner");
  const analyzeLabel = document.getElementById("analyze-label");

  const statusArea = document.getElementById("status-area");
  const statusIcon = document.getElementById("status-icon");
  const statusText = document.getElementById("status-text");
  const dismissStatusButton = document.getElementById("dismiss-status-btn");

  const themeToggle = document.getElementById("theme-toggle");
  const themeIcon = document.getElementById("theme-icon");

  const MAX_FILE_SIZE = 5 * 1024 * 1024;
  const API_URL = "http://127.0.0.1:8000/analyze";

  let isUploading = false;

  function showStatus(type, message) {
    statusArea.hidden = false;
    statusArea.className =
      "flex items-center justify-between gap-gutter-md rounded-md px-gutter-md py-gutter-sm";

    const styles = {
      error: [
        "bg-light-error-container",
        "dark:bg-dark-error-container",
        "text-light-on-error-container",
        "dark:text-dark-on-error-container"
      ],
      success: [
        "bg-light-success-container",
        "dark:bg-dark-success-container",
        "text-light-on-success-container",
        "dark:text-dark-on-success-container"
      ],
      info: [
        "bg-light-surface-container-low",
        "dark:bg-dark-surface-container-high",
        "text-light-on-surface",
        "dark:text-dark-on-surface"
      ]
    };

    statusArea.classList.add(...styles[type]);
    statusIcon.textContent =
      type === "error" ? "error" :
      type === "success" ? "check_circle" : "info";

    statusText.textContent = message;
  }

  function formatFileSize(bytes) {
    return `${(bytes / (1024 * 1024)).toFixed(2)} MB · PDF Document`;
  }

  function showSelectedFile(file) {
    if (!file) return false;

    if (!file.name.toLowerCase().endsWith(".pdf")) {
      fileInput.value = "";
      showStatus("error", "Only PDF files are allowed.");
      return false;
    }

    if (file.size > MAX_FILE_SIZE) {
      fileInput.value = "";
      showStatus("error", "File exceeds the 5MB limit.");
      return false;
    }

    fileName.textContent = file.name;
    fileSize.textContent = formatFileSize(file.size);

    dropzone.hidden = true;
    uploadedCard.hidden = false;

    showStatus("success", "Resume selected successfully.");
    return true;
  }

  fileInput.addEventListener("change", () => {
    showSelectedFile(fileInput.files[0]);
  });

  ["dragenter", "dragover"].forEach((eventName) => {
    dropzone.addEventListener(eventName, (event) => {
      event.preventDefault();
      dropzone.classList.add("border-royal-blue");
    });
  });

  ["dragleave", "drop"].forEach((eventName) => {
    dropzone.addEventListener(eventName, (event) => {
      event.preventDefault();
      dropzone.classList.remove("border-royal-blue");
    });
  });

  dropzone.addEventListener("drop", (event) => {
    const file = event.dataTransfer.files[0];
    if (!file) return;

    const transfer = new DataTransfer();
    transfer.items.add(file);
    fileInput.files = transfer.files;

    showSelectedFile(file);
  });

  removeFileButton.addEventListener("click", () => {
    if (isUploading) return;

    fileInput.value = "";
    uploadedCard.hidden = true;
    dropzone.hidden = false;
    statusArea.hidden = true;
  });

  function updateJobDescriptionCounter() {
    const value = jdTextarea.value.trim();
    const wordCount = value ? value.split(/\s+/).length : 0;

    jdCounter.textContent =
      `${wordCount} words · ${jdTextarea.value.length} chars`;
  }

  jdTextarea.addEventListener("input", updateJobDescriptionCounter);

  clearJdButton.addEventListener("click", () => {
    if (isUploading) return;

    jdTextarea.value = "";
    updateJobDescriptionCounter();
    jdTextarea.focus();
  });

  sampleJdButton.addEventListener("click", () => {
    if (isUploading) return;

    jdTextarea.value =
      "Senior Python Developer. We are looking for a developer with experience in Python, FastAPI, REST APIs, SQL, PostgreSQL, Git, Docker, problem-solving, and software development.";

    updateJobDescriptionCounter();
    jdTextarea.focus();
  });

  dismissStatusButton.addEventListener("click", () => {
    statusArea.hidden = true;
  });

  themeToggle.addEventListener("click", () => {
    const isDark = document.documentElement.classList.toggle("dark");

    themeIcon.textContent = isDark ? "light_mode" : "dark_mode";

    themeToggle.setAttribute(
      "aria-label",
      isDark ? "Switch to light mode" : "Switch to dark mode"
    );
  });

  function setLoading(isLoading) {
    isUploading = isLoading;
    analyzeButton.disabled = isLoading;
    analyzeIcon.hidden = isLoading;
    analyzeSpinner.hidden = !isLoading;

    analyzeLabel.textContent = isLoading
      ? "Uploading resume..."
      : "Analyze Resume";

    analyzeButton.setAttribute("aria-busy", String(isLoading));
  }

  async function uploadResume(file) {
    const formData = new FormData();
    formData.append("resume",file)
    formData.append("job_description", jdTextarea.value);

    const controller = new AbortController();
    const timeoutId = setTimeout(() => controller.abort(), 30000);

    try {
      const response = await fetch(API_URL, {
        method: "POST",
        body: formData,
        signal: controller.signal
      });

      const data = await response.json().catch(() => ({}));

      if (!response.ok) {
        throw new Error(
          data.detail || `Upload failed (HTTP ${response.status}).`
        );
      }

      if (!data.message) {
        throw new Error("The server returned an unexpected response.");
      }

      return data;
    } finally {
      clearTimeout(timeoutId);
    }
  }

  analyzeButton.addEventListener("click", async () => {
    if (isUploading) return;

    const file = fileInput.files[0];

    if (!file) {
      showStatus("error", "Please select your resume PDF first.");
      return;
    }

    if (!jdTextarea.value.trim()) {
      showStatus("error", "Please paste a job description before continuing.");
      return;
    }

    setLoading(true);
    showStatus("info", "Uploading your resume. Please wait...");

    try {
      const data = await uploadResume(file);

      sessionStorage.setItem("analysisResult", JSON.stringify(data));
      window.location.href = "results.html";
    } catch (error) {
      let message;

      if (error.name === "AbortError") {
        message = "Upload timed out. Please try again.";
      } else if (error instanceof TypeError) {
        message = "Could not connect to the server. Make sure the backend is running.";
      } else {
        message = error.message || "Something went wrong. Please try again.";
      }

      showStatus("error", message);
    } finally {
      setLoading(false);
    }
  });

  updateJobDescriptionCounter();
})();
