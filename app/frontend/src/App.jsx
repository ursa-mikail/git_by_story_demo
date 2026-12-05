import { useEffect, useState } from "react";
import Banner from "./Banner.jsx";
import { getTasks, addTask, toggleTask, deleteTask } from "./api.js";

export default function App() {
  const [tasks, setTasks] = useState([]);
  const [title, setTitle] = useState("");

  const refresh = () => getTasks().then(setTasks);
  useEffect(() => {
    refresh();
  }, []);

  const submit = async (e) => {
    e.preventDefault();
    await addTask(title);
    setTitle("");
    refresh();
  };

  return (
    <main>
      <Banner />
      <h1>Tasks</h1>
      <form onSubmit={submit}>
        <input value={title} onChange={(e) => setTitle(e.target.value)} placeholder="What needs doing?" />
        <button>Add</button>
      </form>
      <ul>
        {tasks.map((t) => (
          <li key={t.id} className={t.done ? "done" : ""}>
            <label>
              <input type="checkbox" checked={t.done} onChange={() => toggleTask(t.id).then(refresh)} />
              {t.title}
            </label>
            <button className="x" onClick={() => deleteTask(t.id).then(refresh)}>delete</button>
          </li>
        ))}
      </ul>
    </main>
  );
}
