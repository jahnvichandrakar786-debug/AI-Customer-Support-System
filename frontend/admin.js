
const token = localStorage.getItem("access_token");

if (!token) {
    window.location.href = "index.html";
}

const loadAdminTickets = document.getElementById("loadAdminTickets");
const adminTicketsList = document.getElementById("adminTicketsList");

loadAdminTickets.addEventListener("click", async function() {

    adminTicketsList.textContent = "Loading tickets...";

    try {
        const response = await fetch(
            "http://127.0.0.1:8000/admin/tickets",
            {
                headers: {
                    "Authorization": `Bearer ${token}`
                }
            }
        );

        const data = await response.json();

        if (!response.ok) {
            adminTicketsList.textContent =
                data.detail || "Unable to load tickets.";
            return;
        }

        adminTicketsList.innerHTML = "";

        data.forEach(ticket => {

            const card = document.createElement("div");
            card.className = "ticket-card";

            const title = document.createElement("h3");
            title.textContent = ticket.title;

            const details = document.createElement("p");
            details.textContent =
                `Ticket ID: ${ticket.id} | Customer ID: ${ticket.user_id}`;

            const description = document.createElement("p");
            description.textContent = ticket.description;

            const status = document.createElement("p");
            status.textContent = `Status: ${ticket.status}`;

            const updateButton = document.createElement("button");
            updateButton.textContent = "Close Ticket";

            updateButton.addEventListener("click", async function() {

                const updateResponse = await fetch(
                    `http://127.0.0.1:8000/admin/tickets/${ticket.id}?status=closed`,
                    {
                        method: "PATCH",
                        headers: {
                            "Authorization": `Bearer ${token}`
                        }
                    }
                );

                const result = await updateResponse.json();

                if (updateResponse.ok) {
                    alert("Ticket closed successfully!");
                    loadAdminTickets.click();
                } else {
                    alert(result.detail || "Unable to update ticket.");
                }

            });

            card.append(title, details, description, status, updateButton);
            adminTicketsList.appendChild(card);

        });

    } catch (error) {
        adminTicketsList.textContent = "Unable to connect to server.";
    }

});

document.getElementById("adminLogoutBtn").addEventListener("click", function() {
    localStorage.removeItem("access_token");
    window.location.href = "index.html";
});
