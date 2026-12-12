const resumeFile = document.getElementById("resumeFile");
const analyzeButton = document.getElementById("analyzeButton");
const uploadStatus = document.getElementById("uploadStatus");

analyzeButton.addEventListener("click", async () => {
    const file = resumeFile.files[0];

    if (!file) {
        uploadStatus.textContent = "Please select a resume PDF.";
        return;
    }

    if (!file.name.toLowerCase().endsWith(".pdf")) {
        uploadStatus.textContent = "Only PDF files are allowed.";
        return;
    }

    const formData = new FormData();
    formData.append("resume", file);

    analyzeButton.disabled = true;
    uploadStatus.textContent = "Uploading resume...";

    try {
        const response = await fetch(
            "http://127.0.0.1:8000/upload-resume",
            {
                method: "POST",
                body: formData
            }
        );

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Resume upload failed.");
        }

        uploadStatus.textContent = data.message;
    } catch (error) {
        uploadStatus.textContent = error.message;
    } finally {
        analyzeButton.disabled = false;
    }
});