
const loginForm = document.getElementById("loginForm");

loginForm.addEventListener("submit", async function(event) {

    event.preventDefault();

    const email = document.getElementById("email").value;
    const password = document.getElementById("password").value;
    const message = document.getElementById("message");

    try {

        const response = await fetch(
            `http://127.0.0.1:8000/login?email=${encodeURIComponent(email)}&password=${encodeURIComponent(password)}`,
            {
                method: "POST"
            }
        );

        const data = await response.json();

        if (response.ok) {

            localStorage.setItem("access_token", data.access_token);

            message.textContent = "Login successful!";
            message.style.color = "green";

            window.location.href = "dashboard.html";

        } else {

            message.textContent = data.detail || "Login failed!";
            message.style.color = "red";

        }

    } catch (error) {

        message.textContent = "Unable to connect to server!";
        message.style.color = "red";

    }

});
