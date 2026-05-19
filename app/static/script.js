const API_URL = "http://127.0.0.1:8000";

async function createTask() {

    const title = document.getElementById("taskInput").value;

    if (!title) {
        alert("Enter task");
        return;
    }

    await fetch(`${API_URL}/tasks`, {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({ title })
    });

    document.getElementById("taskInput").value = "";

    loadTasks();
}


async function loadTasks() {

    const response = await fetch(`${API_URL}/tasks`);

    const tasks = await response.json();

    const taskList = document.getElementById("taskList");

    taskList.innerHTML = "";

    tasks.forEach(task => {

        const div = document.createElement("div");

        div.className = "task";

        if (task.completed) {
            div.classList.add("completed");
        }

        div.innerHTML = `
            <span>${task.title}</span>

            <div class="actions">

                <button class="complete-btn"
                    onclick="completeTask(${task.id})">
                    ✔
                </button>

                <button class="delete-btn"
                    onclick="deleteTask(${task.id})">
                    🗑
                </button>

            </div>
        `;

        taskList.appendChild(div);
    });
}


async function completeTask(id) {

    await fetch(`${API_URL}/tasks/${id}`, {
        method: "PUT",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({
            completed: true
        })
    });

    confetti({
        particleCount: 100,
        spread: 70
    });

    loadTasks();
}


async function deleteTask(id) {

    await fetch(`${API_URL}/tasks/${id}`, {
        method: "DELETE"
    });

    loadTasks();
}


loadTasks();