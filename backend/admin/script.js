const API_BASE_URL = "http://127.0.0.1:8000";

const loginForm = document.getElementById("loginForm");
const message = document.getElementById("message");

loginForm.addEventListener("submit", async function (event) {

    event.preventDefault();

    const email = document.getElementById("email").value.trim();
    const password = document.getElementById("password").value.trim();

    if (email === "" || password === "") {
        message.textContent = "Please enter your email and password.";
        return;
    }

    message.textContent = "Checking...";

    try {
        const response = await fetch(`${API_BASE_URL}/auth/login`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ email, password })
        });

        const data = await response.json();

        if (!response.ok) {
            // Backend ne 401/403 bheja hai, matlab galat email/password ya inactive account
            message.textContent = data.detail || "Login failed.";
            return;
        }

        // Admin panel sirf admin role ke liye hai
        if (data.user.role !== "admin") {
            message.textContent = "This panel is for admins only.";
            return;
        }

        // Login successful - user info save kar lo taake baaki pages (jaise profile.html) use kar sakein
        localStorage.setItem("deepguard_admin", JSON.stringify(data.user));

        window.location.href = "dashboard.html";

    } catch (error) {
        console.error("Login request failed:", error);
        message.textContent = "Could not reach the server. Is the backend running?";
    }
});