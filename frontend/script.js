async function register() {
    const username =
        document.getElementById("username").value;

    const password =
        document.getElementById("password").value;

    const response = await fetch(
        `http://127.0.0.1:8000/register?username=${username}&password=${password}`,
        {
            method: "POST"
        }
    );

    const data = await response.json();

    alert(data.message);

    if (data.message === "User registered successfully") {
        window.location.href = "login.html";
    }
}


async function login() {
    const username =
        document.getElementById("username").value;

    const password =
        document.getElementById("password").value;

    const response = await fetch(
        `http://127.0.0.1:8000/login?username=${username}&password=${password}`,
        {
            method: "POST"
        }
    );

    const data = await response.json();

    if (data.access_token) {
        localStorage.setItem(
            "token",
            data.access_token
        );

        alert("Login successful");

        window.location.href =
            "upload.html";
    }
    else {
        alert(data.message);
    }
}

async function uploadPDF() {
    const file =
        document.getElementById("pdfFile").files[0];

    if (!file) {
        alert("Please select a PDF.");
        return;
    }

    const formData = new FormData();
    formData.append("file", file);

    const response = await fetch(
        "http://127.0.0.1:8000/upload",
        {
            method: "POST",
            body: formData
        }
    );

    const data = await response.json();

    alert(data.message);

    window.location.href = "chat.html";
}

async function askQuestion() {

    const question =
        document.getElementById("question").value;

    const token =
        localStorage.getItem("token");

    const response = await fetch(
        `http://127.0.0.1:8000/ask?question=${question}`,
        {
            method: "POST",
            headers: {
                "token": token
            }
        }
    );

    const data = await response.json();

    document.getElementById("answer").innerHTML =
        `
        <h3>Answer</h3>
        <p>${data.answer}</p>

        <h4>Source</h4>
        <p>${data.source}</p>
        `;
}