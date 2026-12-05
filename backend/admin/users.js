const API_BASE_URL = "http://127.0.0.1:8000";

document.addEventListener("DOMContentLoaded", loadUsers);

async function loadUsers() {
    try {
        const response = await fetch(`${API_BASE_URL}/admin/users`);
        if (!response.ok) throw new Error("Users request failed");

        const users = await response.json();
        const tbody = document.getElementById("usersTableBody");

        if (!users.length) {
            tbody.innerHTML = `<tr><td colspan="7" class="empty-row">No user data available.</td></tr>`;
            return;
        }

        tbody.innerHTML = users.map((u, index) => `
            <tr>
                <td>${index + 1}</td>
                <td>${u.name}</td>
                <td>${u.email}</td>
                <td>${u.role}</td>
                <td>${u.status}</td>
                <td>${u.created_at ? new Date(u.created_at).toLocaleDateString() : "-"}</td>
                <td>-</td>
            </tr>
        `).join("");

    } catch (error) {
        console.error("Users load failed:", error);
    }
}