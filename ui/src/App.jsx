import { useState } from "react";

export default function App() {
  const [fileName, setFileName] = useState("");
  const [lines, setLines] = useState([]);

  async function handleFile(event) {
    const file = event.target.files[0];
    if (!file) return;

    const text = await file.text();
    setFileName(file.name);
    setLines(text.split("\n").filter((line) => line.trim() !== ""));
  }

  return (
    <main style={{ padding: "2rem", fontFamily: "system-ui" }}>
      <h1>Python Profiler</h1>

      <label>
        Load a collapsed stack file:{" "}
        <input type="file" accept=".collapsed,.txt" onChange={handleFile} />
      </label>

      <section id="flamegraph">
        {lines.length === 0 ? (
          <p>No profile loaded yet.</p>
        ) : (
          <p>
            Loaded {lines.length} stacks from {fileName}.
          </p>
        )}
      </section>
    </main>
  );
}
