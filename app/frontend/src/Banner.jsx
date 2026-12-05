import { useEffect, useState } from "react";
import { API } from "./api.js";

export default function Banner() {
  const [ok, setOk] = useState(null);
  useEffect(() => {
    fetch(`${API}/health`).then((r) => setOk(r.ok)).catch(() => setOk(false));
  }, []);
  return (
    <header className="top">
      <a className="logo" href="/" target="_top"><i>git</i>-<b>story</b></a>
      <span className="tag">demo app</span>
      <span className={"status " + (ok ? "ok" : ok === false ? "bad" : "")}>
        {ok === null ? "checking backend…" : ok ? "backend connected ✔" : "backend NOT reachable ✘ (run ./up)"}
      </span>
      <p className="intro">
        This small task list is the app <b className="ada">Ada</b> (screen) and <b className="lin">Linus</b> (server) build in the
        tutorial. <a href="/" target="_top">← Back to the tutorial</a> · <a href="http://localhost:8081" target="_blank" rel="noreferrer">look inside the database</a>
      </p>
    </header>
  );
}
