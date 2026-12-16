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
  const API_URL = "http://127.0.0.1:8000/upload-resume";

  function showStatus(type, message) {
    statusArea.hidden = false;
    statusArea.className =
      "flex items-center justify-between gap-gutter-md rounded-md px-gutter-md py-gutter-sm";

    if (type === "error") {
      statusArea.classList.add(
        "bg-light-error-container",
        "dark:bg-dark-error-container",
        "text-light-on-error-container",
        "dark:text-dark-on-error-container"
      );
      statusIcon.textContent = "error";
    } else if (type === "success") {
      statusArea.classList.add(
        "bg-light-success-container",
        "dark:bg-dark-success-container",
        "text-light-on-success-container",
        "dark:text-dark-on-success-container"
      );
      statusIcon.textContent = "check_circle";
    } else {
      statusArea.classList.add(
        "bg-light-surface-container-low",
        "dark:bg-dark-surface-container-high",
        "text-light-on-surface",
        "dark:text-dark-on-surface"
      );
      statusIcon.textContent = "info";
    }

    statusText.textContent = message;
  }

  function formatFileSize(bytes) {
    return `${(bytes / (1024 * 1024)).toFixed(2)} MB · PDF Document`;
  }

  function showSelectedFile(file) {
    if (!file) return false;

    const isPdf =
      file.type === "application/pdf" ||
      file.name.toLowerCase().endsWith(".pdf");

    if (!isPdf) {
      fileInput.value = "";
      showStatus("error", "Only PDF files are allowed. Please choose a PDF.");
      return false;
    }

    if (file.size > MAX_FILE_SIZE) {
      fileInput.value = "";
      showStatus(
        "error",
        "File exceeds the 5MB limit. Please choose a smaller PDF."
      );
      return false;
    }

    fileName.textContent = file.name;
    fileSize.textContent = formatFileSize(file.size);

    dropzone.hidden = true;
    uploadedCard.hidden = false;

    showStatus("success", "Resume selected successfully. Ready to upload.");

    return true;
  }

  // PDF selection
  fileInput.addEventListener("change", () => {
    showSelectedFile(fileInput.files[0]);
  });

  // Drag and drop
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

  // Remove selected file
  removeFileButton.addEventListener("click", () => {
    fileInput.value = "";
    uploadedCard.hidden = true;
    dropzone.hidden = false;
    statusArea.hidden = true;
  });

  // Job description word counter
  function updateJobDescriptionCounter() {
    const value = jdTextarea.value.trim();
    const wordCount = value ? value.split(/\s+/).length : 0;

    jdCounter.textContent =
      `${wordCount} words · ${jdTextarea.value.length} chars`;
  }

  jdTextarea.addEventListener("input", updateJobDescriptionCounter);

  // Clear job description
  clearJdButton.addEventListener("click", () => {
    jdTextarea.value = "";
    updateJobDescriptionCounter();
    jdTextarea.focus();
  });

  // Sample job description
  sampleJdButton.addEventListener("click", () => {
    jdTextarea.value =
      "Senior Python Developer. We are looking for a developer with experience in Python, FastAPI, REST APIs, SQL, PostgreSQL, Git, Docker, problem-solving, and software development.";

    updateJobDescriptionCounter();
    jdTextarea.focus();
  });

  // Dismiss status
  dismissStatusButton.addEventListener("click", () => {
    statusArea.hidden = true;
  });

  // Dark mode toggle
  themeToggle.addEventListener("click", () => {
    const isDark = document.documentElement.classList.toggle("dark");

    themeIcon.textContent = isDark ? "light_mode" : "dark_mode";

    themeToggle.setAttribute(
      "aria-label",
      isDark ? "Switch to light mode" : "Switch to dark mode"
    );
  });

  // Loading state
  function setLoading(isLoading) {
    analyzeButton.disabled = isLoading;
    analyzeIcon.hidden = isLoading;
    analyzeSpinner.hidden = !isLoading;

    analyzeLabel.textContent = isLoading
      ? "Uploading resume..."
      : "Analyze Resume";
  }

  // Analyze / upload resume
  analyzeButton.addEventListener("click", async () => {
    const file = fileInput.files[0];

    if (!file) {
      showStatus("error", "Please select your resume PDF first.");
      return;
    }

    if (!jdTextarea.value.trim()) {
      showStatus(
        "error",
        "Please paste a job description before continuing."
      );
      return;
    }

    const formData = new FormData();
    formData.append("resume", file);

    setLoading(true);
    showStatus("info", "Uploading your resume...");

    try {
      const response = await fetch(API_URL, {
        method: "POST",
        body: formData
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Resume upload failed.");
      }

      showStatus(
        "success",
        `${data.message} Job description is ready. Resume analysis will be connected in the next development step.`
      );

    } catch (error) {
      showStatus(
        "error",
        error instanceof TypeError
          ? "Could not connect to the ResumeIQ server. Make sure the backend is running."
          : error.message
      );

    } finally {
      setLoading(false);
    }
  });

  // Initialize counter
  updateJobDescriptionCounter();

})();