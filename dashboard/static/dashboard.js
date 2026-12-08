const accountStatus = document.getElementById("account-status");
const vpsList = document.getElementById("vps-list");
const dashboardMessage = document.getElementById("dashboard-message");
const logoutButton = document.getElementById("logout-button");

async function loadDashboard() {
    try {
        const response = await fetch("/auth/me", {
            credentials: "same-origin",
        });

        if (response.status === 401) {
            window.location.href = "/login";
            return;
        }

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.detail || "Could not load account.");
        }

        accountStatus.textContent =
            `Account ID: ${result.account_id} | Role: ${result.role}`;

        vpsList.textContent =
            "VPS information will appear here once the VPS API is connected.";
    } catch (error) {
        dashboardMessage.textContent =
            error.message || "Could not connect to the dashboard.";
    }
}

logoutButton.addEventListener("click", async () => {
    dashboardMessage.textContent = "Logging out...";

    try {
        const response = await fetch("/auth/logout", {
            method: "POST",
            credentials: "same-origin",
        });

        if (!response.ok) {
            dashboardMessage.textContent = "Logout failed. Please try again.";
            return;
        }

        window.location.href = "/login";
    } catch (error) {
        dashboardMessage.textContent =
            "Could not connect to the dashboard.";
    }
});

loadDashboard();
