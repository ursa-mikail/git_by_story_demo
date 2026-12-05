export const API = "http://localhost:8080";

export const getTasks = () => fetch(`${API}/tasks`).then((r) => r.json());
export const addTask = (title) =>
  fetch(`${API}/tasks`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ title }),
  });
export const toggleTask = (id) => fetch(`${API}/tasks/${id}`, { method: "PATCH" });
export const deleteTask = (id) => fetch(`${API}/tasks/${id}`, { method: "DELETE" });
