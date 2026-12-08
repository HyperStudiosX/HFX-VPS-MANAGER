const changePasswordForm = document.getElementById("change-password-form");
const settingsMessage = document.getElementById("settings-message");

changePasswordForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    settingsMessage.textContent = "Updating password...";

    const formData = new FormData(changePasswordForm);

    const payload = {
        current_password: formData.get("current_password"),
        new_password: formData.get("new_password"),
    };

    try {
        const response = await fetch("/auth/change-password", {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
            },
            credentials: "same-origin",
            body: JSON.stringify(payload),
        });

        const result = await response.json();

        if (!response.ok) {
            settingsMessage.textContent =
                result.detail || "Could not update password.";
            return;
        }

        settingsMessage.textContent = "Password updated successfully.";
        changePasswordForm.reset();
    } catch {
        settingsMessage.textContent =
            "Could not connect to the dashboard. Please try again.";
    }
});
