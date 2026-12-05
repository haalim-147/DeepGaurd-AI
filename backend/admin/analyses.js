const API_BASE_URL = "http://127.0.0.1:8000";

document.addEventListener("DOMContentLoaded", loadAnalyses);

async function loadAnalyses() {
    try {
        const response = await fetch(`${API_BASE_URL}/admin/analyses`);
        if (!response.ok) throw new Error("Analyses request failed");

        const analyses = await response.json();
        const tbody = document.getElementById("analysesTableBody");

        if (!analyses.length) {
            tbody.innerHTML = `<tr><td colspan="7" class="empty-row">No analysis records available.</td></tr>`;
            return;
        }

        tbody.innerHTML = analyses.map(a => `
            <tr>
                <td>#${a.id}</td>
                <td>${a.user_name}</td>
                <td>${a.file_type ?? "-"}</td>
                <td>${a.result ?? "-"}</td>
                <td>${a.confidence != null ? (a.confidence * 100).toFixed(1) + "%" : "-"}</td>
                <td>${a.created_at ? new Date(a.created_at).toLocaleString() : "-"}</td>
                <td>-</td>
            </tr>
        `).join("");

    } catch (error) {
        console.error("Analyses load failed:", error);
    }
}