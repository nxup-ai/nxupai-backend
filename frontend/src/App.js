import React, { useState } from "react";
import "./App.css";

function App() {
  const [file, setFile] = useState(null);
  const [result, setResult] = useState(null);

  const submit = async () => {
    if (!file) return alert("Choose a file");
    const fd = new FormData();
    fd.append("file", file);
    const res = await fetch("http://127.0.0.1:8000/upload", {
      method: "POST",
      body: fd,
    });
    const json = await res.json();
    setResult(json);
  };

  return (
    <div style={{ padding: 20 }}>
      <h2>Upload a file</h2>
      <input type="file" onChange={(e) => setFile(e.target.files[0])} />
      <button onClick={submit} style={{ marginLeft: 10 }}>
        Upload
      </button>
      {result && (
        <pre style={{ marginTop: 20 }}>{JSON.stringify(result, null, 2)}</pre>
      )}
    </div>
  );
}

export default App;
