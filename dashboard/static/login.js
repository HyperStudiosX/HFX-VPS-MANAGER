const loginForm = document.getElementById("login-form");
const loginMessage = document.getElementById("login-message");

loginForm.addEventListener("submit", async (event) => {
    event.preventDefault();

    loginMessage.textContent = "Logging in...";

    const formData = new FormData(loginForm);
    const payload = {
        email: formData.get("email"),
        password: formData.get("password"),
    };

    try {
        const response = await fetch("/auth/login", {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
            },
            credentials: "same-origin",
            body: JSON.stringify(payload),
        });

        const result = await response.json();

        if (!response.ok) {
            loginMessage.textContent =
                result.detail || "Login failed. Check your credentials.";
            return;
        }

        loginMessage.textContent = "Login successful. Opening dashboard...";
        window.location.href = "/";
    } catch (error) {
        loginMessage.textContent =
            "Could not connect to the dashboard. Please try again.";
    }
});
