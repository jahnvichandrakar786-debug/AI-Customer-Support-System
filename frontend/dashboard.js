const token = localStorage.getItem("access_token");

// Check login
if (!token) {
    window.location.href = "index.html";
}

// Logout functionality
const logoutBtn = document.getElementById("logoutBtn");

logoutBtn.addEventListener("click", function() {

    localStorage.removeItem("access_token");

    window.location.href = "index.html";

});

const ticketForm = document.getElementById("ticketForm");

ticketForm.addEventListener("submit", async function(event) {

    event.preventDefault();

    const title = document.getElementById("ticketTitle").value;
    const description = document.getElementById("ticketDescription").value;
    const ticketMessage = document.getElementById("ticketMessage");

    try {

        const response = await fetch(
            "http://127.0.0.1:8000/tickets",
            {
                method: "POST",

                headers: {
                    "Content-Type": "application/json",
                    "Authorization": `Bearer ${token}`
                },

                body: JSON.stringify({
                    title: title,
                    description: description
                })
            }
        );

        const data = await response.json();

        if (response.ok) {

            ticketMessage.textContent = "Ticket created successfully!";
            ticketMessage.style.color = "green";

            ticketForm.reset();

        } else {

            ticketMessage.textContent = data.detail || "Ticket creation failed!";
            ticketMessage.style.color = "red";

        }

    } catch (error) {

        ticketMessage.textContent = "Unable to connect to server!";
        ticketMessage.style.color = "red";

    }

});
const loadTicketsBtn = document.getElementById("loadTicketsBtn");

loadTicketsBtn.addEventListener("click", async function() {

    const ticketsList = document.getElementById("ticketsList");

    try {

        const response = await fetch(
            "http://127.0.0.1:8000/tickets",
            {
                method: "GET",
                headers: {
                    "Authorization": `Bearer ${token}`
                }
            }
        );

        const data = await response.json();

        if (response.ok) {

            ticketsList.innerHTML = "";

            if (data.length === 0) {
                ticketsList.textContent = "No tickets found.";
                return;
            }

            data.forEach(ticket => {

                const ticketCard = document.createElement("div");
                ticketCard.className = "ticket-card";

                ticketCard.innerHTML = `
                    <h3>${ticket.title}</h3>
                    <p><strong>Ticket ID:</strong> ${ticket.id}</p>
                    <p><strong>Description:</strong> ${ticket.description}</p>
                    <p><strong>Status:</strong> ${ticket.status}</p>
                `;

                ticketsList.appendChild(ticketCard);

            });

        } else {

            ticketsList.textContent = data.detail || "Unable to load tickets.";

        }

    } catch (error) {

        ticketsList.textContent = "Unable to connect to server.";

    }

});
const generateAIButton = document.getElementById("generateAIButton");

generateAIButton.addEventListener("click", async function() {

    const ticketId = document.getElementById("aiTicketId").value;
    const aiResponse = document.getElementById("aiResponse");

    if (!ticketId) {
        aiResponse.textContent = "Please enter a ticket ID.";
        return;
    }

    aiResponse.textContent = "Generating AI response...";

    try {
        const response = await fetch(
            `http://127.0.0.1:8000/tickets/${ticketId}/ai-response`,
            {
                method: "POST",
                headers: {
                    "Authorization": `Bearer ${token}`
                }
            }
        );

        const data = await response.json();

        if (response.ok) {
            aiResponse.textContent = data.ai_response;
        } else {
            aiResponse.textContent = data.detail || "Unable to generate AI response.";
        }

    } catch (error) {
        aiResponse.textContent = "Unable to connect. Check backend and Ollama.";
    }

});
const classifyTicketButton = document.getElementById("classifyTicketButton");

classifyTicketButton.addEventListener("click", async function() {

    const ticketId = document.getElementById("aiTicketId").value;
    const result = document.getElementById("classificationResult");

    if (!ticketId) {
        result.textContent = "Please enter a ticket ID.";
        return;
    }

    result.textContent = "Analyzing ticket...";

    try {
        const response = await fetch(
            `http://127.0.0.1:8000/tickets/${ticketId}/classify`,
            {
                method: "POST",
                headers: {
                    "Authorization": `Bearer ${token}`
                }
            }
        );

        const data = await response.json();

        if (response.ok) {
            result.textContent =
                `Category: ${data.category} | Priority: ${data.priority}`;
        } else {
            result.textContent = data.detail || "Classification failed.";
        }

    } catch (error) {
        result.textContent = "Unable to connect to server.";
    }

});