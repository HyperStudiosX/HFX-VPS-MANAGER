const vpsList = document.getElementById("vps-list");
const vpsMessage = document.getElementById("vps-message");

async function loadVps() {
    vpsList.replaceChildren();
    vpsMessage.textContent = "Loading VPS instances...";

    try {
        const response = await fetch("/vps/", {
            credentials: "same-origin",
        });

        if (response.status === 401) {
            window.location.href = "/login";
            return;
        }

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.detail || "Could not load VPS instances.");
        }

        if (!Array.isArray(result.vps) || result.vps.length === 0) {
            const item = document.createElement("li");
            item.textContent = "No VPS instances are assigned to this account yet.";
            vpsList.appendChild(item);
        } else {
            for (const vps of result.vps) {
                const item = document.createElement("li");
                item.textContent = `${vps.name || "VPS"} — ${vps.status || "Unknown"}`;
                vpsList.appendChild(item);
            }
        }

        vpsMessage.textContent = result.message || "";
    } catch (error) {
        vpsMessage.textContent =
            error.message || "Could not connect to the dashboard.";
    }
}

loadVps();
