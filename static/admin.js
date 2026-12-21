
async function api(url, method = "GET", body = null) {

    const response = await fetch(url, {
        method: method,
        credentials: "same-origin",
        headers: {
            "Content-Type": "application/json"
        },
        body: body ? JSON.stringify(body) : undefined
    });

    const data = await response.json();

    if (!response.ok) {
        throw new Error(data.error || "Something went wrong.");
    }

    return data;
}

const loginPanel = document.querySelector("#loginPanel");
const dashboard = document.querySelector("#dashboard");
const loginStatus = document.querySelector("#loginStatus");

async function startDashboard() {

    try {
        const user = await api("/admin/api/me");

        if (user.logged_in) {
            loginPanel.hidden = true;
            dashboard.hidden = false;

            loadCustomers();
        }

    } catch (error) {
        loginStatus.textContent = error.message;
    }
}

async function loadCustomers() {

    const container = document.querySelector("#customers");

    try {
        const customers = await api("/admin/api/customers");

        container.innerHTML = "";

        if (customers.length === 0) {
            container.textContent = "No customers yet.";
            return;
        }

        customers.forEach(customer => {

            const row = document.createElement("div");
            row.className = "customer";

            const details = document.createElement("span");

            details.textContent =
                customer.name +
                " | " +
                customer.email +
                " | " +
                (customer.monthly_price || "Price not set") +
                " | " +
                (customer.active ? "ACTIVE" : "PAUSED") +
                " | Key " +
                customer.key_prefix + "...";

            const button = document.createElement("button");

            button.className = "primary";

            button.textContent = customer.active
                ? "Pause access"
                : "Reactivate";

            button.onclick = async function() {

                try {
                    await api(
                        "/admin/api/customers/" + customer.id,
                        "PATCH",
                        {
                            active: !customer.active
                        }
                    );

                    loadCustomers();

                } catch (error) {
                    alert(error.message);
                }
            };

            row.appendChild(details);
            row.appendChild(button);

            container.appendChild(row);
        });

    } catch (error) {
        container.textContent = error.message;
    }
}

document.querySelector("#add").onclick = async function() {

    const result = document.querySelector("#keyResult");

    try {

        const customer = await api(
            "/admin/api/customers",
            "POST",
            {
                name: document.querySelector("#name").value,
                email: document.querySelector("#email").value,
                monthly_price: document.querySelector("#price").value
            }
        );

        result.hidden = false;

        result.textContent =
            "COPY THIS API KEY NOW. It is shown only once: " +
            customer.api_key;

        loadCustomers();

    } catch (error) {

        result.hidden = false;
        result.textContent = error.message;
    }
};

document.querySelector("#logout").onclick = async function() {

    await api("/auth/logout", "POST", {});

    location.reload();
};

startDashboard();
