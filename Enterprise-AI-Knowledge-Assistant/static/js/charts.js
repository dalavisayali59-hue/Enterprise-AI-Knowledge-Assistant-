// Chart.js Visualizations Script
document.addEventListener("DOMContentLoaded", function () {
    fetch("/api/analytics-data")
        .then(res => res.json())
        .then(resData => {
            if (!resData.success) return;
            const data = resData.data;

            // 1. Upload Breakdown Chart (Doughnut)
            const uploadCtx = document.getElementById("uploadBreakdownChart");
            if (uploadCtx) {
                const breakdown = data.upload_breakdown || { "pdf": 3, "docx": 1, "txt": 1 };
                new Chart(uploadCtx, {
                    type: "doughnut",
                    data: {
                        labels: Object.keys(breakdown).map(k => k.toUpperCase()),
                        datasets: [{
                            data: Object.values(breakdown),
                            backgroundColor: ["#ef4444", "#3b82f6", "#10b981", "#f59e0b"]
                        }]
                    },
                    options: {
                        responsive: true,
                        maintainAspectRatio: false,
                        plugins: { legend: { position: "bottom" } }
                    }
                });
            }

            // 2. Model Comparison Bar Chart
            const modelCtx = document.getElementById("modelComparisonChart");
            if (modelCtx) {
                const metrics = data.ml_metrics || {};
                const labels = Object.keys(metrics);
                const accuracies = labels.map(l => (metrics[l].accuracy * 100).toFixed(1));
                const f1Scores = labels.map(l => (metrics[l].f1 * 100).toFixed(1));

                new Chart(modelCtx, {
                    type: "bar",
                    data: {
                        labels: labels,
                        datasets: [
                            { label: "Accuracy (%)", data: accuracies, backgroundColor: "#4f46e5" },
                            { label: "F1 Score (%)", data: f1Scores, backgroundColor: "#10b981" }
                        ]
                    },
                    options: {
                        responsive: true,
                        maintainAspectRatio: false,
                        scales: { y: { beginAtZero: true, max: 100 } },
                        plugins: { legend: { position: "bottom" } }
                    }
                });
            }

            // 3. Customer Churn Risk Breakdown (Doughnut)
            const churnCtx = document.getElementById("churnDoughnutChart");
            if (churnCtx) {
                const summary = data.churn_summary || { retained: 75, churn_risk: 25 };
                new Chart(churnCtx, {
                    type: "pie",
                    data: {
                        labels: ["Customer Retained", "Churn Risk Identified"],
                        datasets: [{
                            data: [summary.retained, summary.churn_risk],
                            backgroundColor: ["#10b981", "#ef4444"]
                        }]
                    },
                    options: {
                        responsive: true,
                        maintainAspectRatio: false,
                        plugins: { legend: { position: "bottom" } }
                    }
                });
            }

            // 4. ANN Fraud Detection Chart (Pie)
            const fraudCtx = document.getElementById("fraudPieChart");
            if (fraudCtx) {
                const summary = data.fraud_summary || { legitimate: 88, fraud: 12 };
                new Chart(fraudCtx, {
                    type: "doughnut",
                    data: {
                        labels: ["Legitimate Transactions", "Fraud Alerts"],
                        datasets: [{
                            data: [summary.legitimate, summary.fraud],
                            backgroundColor: ["#3b82f6", "#dc2626"]
                        }]
                    },
                    options: {
                        responsive: true,
                        maintainAspectRatio: false,
                        plugins: { legend: { position: "bottom" } }
                    }
                });
            }
        })
        .catch(err => console.error("Error loading analytics data:", err));
});
