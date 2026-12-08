const createAccountForm = document.getElementById("create-account-form");
const adminMessage = document.getElementById("admin-message");
const accountsList = document.getElementById("accounts-list");
const refreshAccountsButton = document.getElementById("refresh-accounts");
const logoutButton = document.getElementById("logout-button");

async function loadAccounts() {
    accountsList.replaceChildren();

    try {
        const response = await fetch("/admin/accounts", {
            credentials: "same-origin",
        });

        if (response.status === 401) {
            window.location.href = "/login";
            return;
        }

        if (response.status === 403) {
            adminMessage.textContent = "Admin access required.";
            return;
        }

        const accounts = await response.json();

        if (!response.ok) {
            throw new Error(accounts.detail || "Could not load accounts.");
        }

        if (accounts.length === 0) {
            const item = document.createElement("li");
            item.textContent = "No accounts found.";
            accountsList.appendChild(item);
            return;
        }

        for (const account of accounts) {
            const item = document.createElement("li");
            item.textContent =
                `${account.username} — ${account.email} (${account.role})`;
            accountsList.appendChild(item);
        }
    } catch (error) {
        adminMessage.textContent =
            error.message || "Could not connect to the dashboard.";
    }
}

createAccountForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    adminMessage.textContent = "Creating account...";

    const formData = new FormData(createAccountForm);
    const payload = {
        username: formData.get("username"),
        email: formData.get("email"),
        password: formData.get("password"),
    };

    try {
        const response = await fetch("/admin/accounts", {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
            },
            credentials: "same-origin",
            body: JSON.stringify(payload),
        });

        const result = await response.json();

        if (!response.ok) {
            adminMessage.textContent =
                result.detail || "Could not create account.";
            return;
        }

        adminMessage.textContent = "Account created successfully.";
        createAccountForm.reset();
        await loadAccounts();
    } catch (error) {
        adminMessage.textContent =
            "Could not connect to the dashboard. Please try again.";
    }
});

refreshAccountsButton.addEventListener("click", loadAccounts);

logoutButton.addEventListener("click", async () => {
    try {
        const response = await fetch("/auth/logout", {
            method: "POST",
            credentials: "same-origin",
        });

        if (response.ok) {
            window.location.href = "/login";
        } else {
            adminMessage.textContent = "Logout failed. Please try again.";
        }
    } catch (error) {
        adminMessage.textContent = "Could not connect to the dashboard.";
    }
});

loadAccounts();
