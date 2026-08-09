// Global Dashboard & UI Handler
document.addEventListener("DOMContentLoaded", function () {
    // 1. Sidebar Toggler
    const sidebarToggle = document.getElementById("sidebarToggle");
    const wrapper = document.getElementById("wrapper");
    if (sidebarToggle && wrapper) {
        sidebarToggle.addEventListener("click", function (e) {
            e.preventDefault();
            wrapper.classList.toggle("toggled");
        });
    }

    // 2. Dark/Light Theme Toggle
    const themeToggleBtn = document.getElementById("themeToggle");
    const themeIcon = document.getElementById("themeIcon");
    const htmlElement = document.documentElement;

    const savedTheme = localStorage.getItem("theme") || "dark";
    htmlElement.setAttribute("data-bs-theme", savedTheme);
    updateThemeIcon(savedTheme);

    if (themeToggleBtn) {
        themeToggleBtn.addEventListener("click", function () {
            const currentTheme = htmlElement.getAttribute("data-bs-theme");
            const newTheme = currentTheme === "dark" ? "light" : "dark";
            htmlElement.setAttribute("data-bs-theme", newTheme);
            localStorage.setItem("theme", newTheme);
            updateThemeIcon(newTheme);
        });
    }

    function updateThemeIcon(theme) {
        if (themeIcon) {
            if (theme === "dark") {
                themeIcon.className = "fa-solid fa-moon text-warning";
            } else {
                themeIcon.className = "fa-solid fa-sun text-warning";
            }
        }
    }

    // 3. Document Upload Input Handler
    const fileInput = document.getElementById("fileInput");
    const selectedFileName = document.getElementById("selectedFileName");
    const submitUploadBtn = document.getElementById("submitUploadBtn");

    if (fileInput) {
        fileInput.addEventListener("change", function () {
            if (fileInput.files.length > 0) {
                const file = fileInput.files[0];
                selectedFileName.innerHTML = `<i class="fa-solid fa-file me-1"></i> Selected: ${file.name} (${(file.size / 1024).toFixed(1)} KB)`;
                if (submitUploadBtn) submitUploadBtn.classList.remove("d-none");
            }
        });
    }

    const uploadForm = document.getElementById("uploadForm");
    const uploadProgressContainer = document.getElementById("uploadProgressContainer");
    if (uploadForm) {
        uploadForm.addEventListener("submit", function () {
            if (uploadProgressContainer) uploadProgressContainer.classList.remove("d-none");
        });
    }

    // 4. ML Customer Churn Prediction Form AJAX
    const churnForm = document.getElementById("churnForm");
    if (churnForm) {
        churnForm.addEventListener("submit", function (e) {
            e.preventDefault();
            const formData = new FormData(churnForm);
            const dataObj = {};
            formData.forEach((value, key) => dataObj[key] = value);

            const submitBtn = document.getElementById("churnSubmitBtn");
            submitBtn.disabled = true;
            submitBtn.innerHTML = `<i class="fa-solid fa-spinner fa-spin me-2"></i> Evaluating Model...`;

            fetch("/predict-churn", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(dataObj)
            })
            .then(res => res.json())
            .then(data => {
                submitBtn.disabled = false;
                submitBtn.innerHTML = `<i class="fa-solid fa-chart-line me-2"></i> Predict Churn Probability`;

                if (data.success) {
                    const resData = data.data;
                    document.getElementById("churnPlaceholder").classList.add("d-none");
                    document.getElementById("churnOutputContainer").classList.remove("d-none");

                    document.getElementById("churnProbText").innerText = resData.percentage + "%";
                    document.getElementById("churnStatusText").innerText = resData.status;

                    const badge = document.getElementById("churnRiskBadge");
                    badge.innerText = resData.risk_level + " CHURN RISK";
                    if (resData.prediction === 1) {
                        badge.className = "badge bg-danger text-uppercase px-3 py-2";
                    } else {
                        badge.className = "badge bg-success text-uppercase px-3 py-2";
                    }

                    const bar = document.getElementById("churnProgressBar");
                    bar.style.width = resData.percentage + "%";
                    bar.className = resData.prediction === 1 ? "progress-bar bg-danger" : "progress-bar bg-success";
                } else {
                    alert("Churn Prediction Error: " + data.message);
                }
            })
            .catch(err => {
                submitBtn.disabled = false;
                submitBtn.innerHTML = `<i class="fa-solid fa-chart-line me-2"></i> Predict Churn Probability`;
                console.error(err);
            });
        });
    }

    // 5. ANN Fraud Detection Form AJAX
    const fraudForm = document.getElementById("fraudForm");
    if (fraudForm) {
        fraudForm.addEventListener("submit", function (e) {
            e.preventDefault();
            const formData = new FormData(fraudForm);
            const dataObj = {};
            formData.forEach((value, key) => dataObj[key] = value);

            const submitBtn = document.getElementById("fraudSubmitBtn");
            submitBtn.disabled = true;
            submitBtn.innerHTML = `<i class="fa-solid fa-spinner fa-spin me-2"></i> Running ANN Network...`;

            fetch("/predict-fraud", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(dataObj)
            })
            .then(res => res.json())
            .then(data => {
                submitBtn.disabled = false;
                submitBtn.innerHTML = `<i class="fa-solid fa-shield-halved me-2"></i> Run ANN Fraud Evaluation`;

                if (data.success) {
                    const resData = data.data;
                    document.getElementById("fraudPlaceholder").classList.add("d-none");
                    document.getElementById("fraudOutputContainer").classList.remove("d-none");

                    document.getElementById("fraudProbText").innerText = resData.percentage + "%";
                    document.getElementById("fraudStatusText").innerText = resData.status;

                    const badge = document.getElementById("fraudRiskBadge");
                    badge.innerText = resData.risk_level + " RISK";
                    if (resData.prediction === 1) {
                        badge.className = "badge bg-danger text-uppercase px-3 py-2";
                    } else {
                        badge.className = "badge bg-success text-uppercase px-3 py-2";
                    }

                    const bar = document.getElementById("fraudProgressBar");
                    bar.style.width = resData.percentage + "%";
                    bar.className = resData.prediction === 1 ? "progress-bar bg-danger" : "progress-bar bg-success";
                } else {
                    alert("ANN Fraud Error: " + data.message);
                }
            })
            .catch(err => {
                submitBtn.disabled = false;
                submitBtn.innerHTML = `<i class="fa-solid fa-shield-halved me-2"></i> Run ANN Fraud Evaluation`;
                console.error(err);
            });
        });
    }
});

// Document Deletion Helper
function deleteDocument(docId, filename) {
    if (!confirm(`Are you sure you want to delete '${filename}' from database and ChromaDB vector store?`)) return;

    fetch(`/upload/delete/${docId}`, { method: "DELETE" })
        .then(res => res.json())
        .then(data => {
            if (data.success) {
                const row = document.getElementById(`doc-row-${docId}`);
                if (row) row.remove();
                alert(data.message);
            } else {
                alert("Delete Error: " + data.message);
            }
        });
}
