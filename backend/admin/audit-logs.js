const API_BASE_URL = "http://127.0.0.1:8000";

document.addEventListener("DOMContentLoaded", loadAuditLogs);

async function loadAuditLogs() {
    try {
        const response = await fetch(`${API_BASE_URL}/admin/audit-logs`);
        if (!response.ok) throw new Error("Audit logs request failed");

        const logs = await response.json();
        const tbody = document.getElementById("auditLogsBody");

        if (!logs.length) {
            tbody.innerHTML = `<tr><td colspan="5" class="empty-state">No audit logs available.</td></tr>`;
            return;
        }

        tbody.innerHTML = logs.map(log => `
            <tr>
                <td>${log.activity}</td>
                <td>${log.admin_name}</td>
                <td>${log.description ?? "-"}</td>
                <td>${log.created_at ? new Date(log.created_at).toLocaleString() : "-"}</td>
                <td>${log.ip_address ?? "-"}</td>
            </tr>
        `).join("");

    } catch (error) {
        console.error("Audit logs load failed:", error);
    }
}