import { useQuery } from "@tanstack/react-query";
import { useState } from "react";
import {
  Row,
  Data,
  api,
  notify,
  clean,
  stamp,
  base,
  activeWorkspace,
} from "./client";
import { Play, Workflow, Upload } from "lucide-react";
import Network from "./Network";
import {
  BarChart,
  Bar,
  ResponsiveContainer,
  XAxis,
  YAxis,
  Tooltip,
} from "recharts";
export function Launch({
  kind,
  item,
  open,
  edit,
  previous,
}: {
  kind: string;
  item: Row;
  previous?: Row;
  open: (r: Row) => void;
  edit: (d: Data) => void;
}) {
  const [text, set] = useState<string>(previous?.objective ?? ""),
    [preview, show] = useState<Data>(),
    [busy, lock] = useState(false);
  async function submit(run: boolean) {
    lock(true);
    try {
      const body = { [kind.slice(0, -1) + "_id"]: item.id, objective: text };
      const params = new URLSearchParams();
      if (previous) params.set("rerun_of", previous.id);
      if (preview) params.set("revision", preview.revision);
      const data = await api(
        run ? "executions" + (params.size ? "?" + params : "") : "plans",
        "POST",
        body,
      );
      if (run) open(data);
      else show(data);
    } catch (e) {
      notify(e);
    } finally {
      lock(false);
    }
  }
  return (
    <div className="stack">
      <div className="heading">
        <h2>{item.name}</h2>
        <span className="pill">v{item.version}</span>
      </div>
      {previous && (
        <div className="panel warning">
          New run based on {previous.id.slice(0, 8)} · original v
          {previous.source_version}. Preview the current settings before
          starting. Actions may repeat and incur charges. Previous approvals do
          not carry over.
        </div>
      )}
      <div className="panel stack">
        <label>
          Objective or input text
          <textarea
            maxLength={16000}
            placeholder="What should this run accomplish?"
            value={text}
            onChange={(e) => {
              set(e.target.value);
              show(undefined);
            }}
          />
        </label>
        <div className="heading">
          <label className="button">
            <Upload /> Load text file
            <input
              hidden
              type="file"
              accept=".txt,.md,.csv,.json,.jsonl,.log"
              onChange={async (e) => {
                const file = e.currentTarget.files?.[0];
                e.currentTarget.value = "";
                if (!file) return;
                if (file.size > 64000)
                  return notify(
                    "File too large. Choose up to 16,000 characters.",
                  );
                try {
                  const input = new TextDecoder("utf-8", {
                    fatal: true,
                  }).decode(await file.arrayBuffer());
                  if (input.includes("\0")) throw Error();
                  if (!input.trim() || input.length > 16000)
                    return notify(
                      "Choose a nonempty file with up to 16,000 characters.",
                    );
                  if (
                    text &&
                    !confirm("Replace the current input with this file?")
                  )
                    return;
                  set(input);
                  show(undefined);
                } catch {
                  notify("Choose a UTF-8 text file.");
                }
              }}
            />
          </label>
          <small>{text.length.toLocaleString()} / 16,000 characters</small>
        </div>
        <p>
          Local operations process input directly. Configured AI providers may
          receive your data and charge for usage.
        </p>
        <div className="row">
          <button disabled={!text.trim() || busy} onClick={() => submit(false)}>
            <Workflow /> Preview plan
          </button>
          <button
            disabled={!text.trim() || busy || (!!previous && !preview)}
            className="primary"
            onClick={() => submit(true)}
          >
            <Play /> Start execution
          </button>
        </div>
      </div>
      {preview && (
        <>
          <details>
            <summary>Review current agents, budgets and permissions</summary>
            <pre>
              {JSON.stringify(
                { agents: preview.agents, plan: preview.plan },
                null,
                2,
              )}
            </pre>
          </details>
          <Network
            tasks={preview.plan.tasks}
            agents={Object.values(preview.agents)}
          />
          <button
            onClick={() =>
              edit({ ...clean(preview.plan), name: item.name + " · plan" })
            }
          >
            Edit as new workflow
          </button>
        </>
      )}
    </div>
  );
}
export function Lab({
  kind,
  runs,
  refresh,
}: {
  kind: string;
  runs: Row[];
  refresh: () => void;
}) {
  const [ids, set] = useState<string[]>([]),
    [ref, write] = useState(""),
    [exact, toggle] = useState(false);
  return (
    <div className="panel stack">
      <h3>Compare recorded outputs</h3>
      {runs
        .filter((r) => r.finished)
        .map((r) => (
          <label key={r.id}>
            <input
              type="checkbox"
              checked={ids.includes(r.id)}
              onChange={(e) =>
                set(
                  e.target.checked
                    ? [...ids, r.id]
                    : ids.filter((i) => i !== r.id),
                )
              }
            />
            {r.plan.name} · {r.objective.slice(0, 50)} · {stamp(r.created)}
          </label>
        ))}
      <input
        value={ref}
        onChange={(e) => write(e.target.value)}
        placeholder="Reference answer"
      />
      <label>
        <input
          type="checkbox"
          checked={exact}
          onChange={(e) => toggle(e.target.checked)}
        />{" "}
        Require exact match
      </label>
      <button
        disabled={!ref || !ids.length}
        onClick={() =>
          api(kind, "POST", { executions: ids, reference: ref, exact })
            .then(refresh)
            .catch(notify)
        }
      >
        Score selected runs
      </button>
    </div>
  );
}
export function Usage({ rows }: { rows: Row[] }) {
  return (
    <div className="panel">
      <h3>Provider-reported tokens</h3>
      <ResponsiveContainer width="100%" height={220}>
        <BarChart data={rows.slice(0, 30).reverse()}>
          <XAxis dataKey="model" />
          <YAxis />
          <Tooltip />
          <Bar dataKey="input" fill="#9678ff" />
          <Bar dataKey="output" fill="#41d6da" />
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}
export function Settings() {
  const [busy, setBusy] = useState(false);
  const [feedback, setFeedback] = useState("");
  const [error, setError] = useState("");
  const [workspace, setWorkspace] = useState(activeWorkspace);
  const [key, setKey] = useState(sessionStorage.getItem("key") || "");
  function reset() {
    setFeedback("");
    setError("");
  }
  async function check(save: boolean) {
    reset();
    if (!/^[a-zA-Z0-9_-]{1,48}$/.test(workspace)) {
      setError(
        "Use 1–48 letters, digits, underscores or hyphens for the workspace.",
      );
      return;
    }
    setBusy(true);
    try {
      const response = await fetch(base + "health", {
        headers: {
          "X-Workspace": workspace,
          ...(key ? { Authorization: "Bearer " + key } : {}),
        },
        redirect: "error",
        cache: "no-store",
        signal: AbortSignal.timeout(8000),
      });
      if (!response.ok)
        throw Error(
          response.status === 401
            ? "API key rejected or required. Check the server configuration."
            : response.status === 403
              ? "This origin or role is blocked. Check SWARM_ORIGINS and your role."
              : "Health check failed (HTTP " + response.status + ").",
        );
      const data = await response.json();
      if (data.status !== "online" || !data.workspace || !data.role)
        throw Error("Unexpected API response.");
      if (key && !data.authenticated)
        throw Error("This server uses local mode. Clear the key to continue.");
      if (save) {
        localStorage.setItem("workspace", workspace);
        if (key) sessionStorage.setItem("key", key);
        else sessionStorage.removeItem("key");
        location.assign("/dashboard");
      } else
        setFeedback(
          "Connected to " +
            data.workspace +
            " · " +
            data.role +
            " · " +
            (data.authenticated ? "API key" : "local mode"),
        );
    } catch (e) {
      setError(
        e instanceof TypeError
          ? "Cannot reach the API. Check the backend address and allowed origins."
          : e instanceof Error
            ? e.message
            : "Connection failed.",
      );
    } finally {
      setBusy(false);
    }
  }
  return (
    <form
      className="panel stack"
      onSubmit={(e) => {
        e.preventDefault();
        check(true);
      }}
    >
      <h2>Connect to SwarmX</h2>
      <p>{base}</p>
      <label>
        Local workspace
        <input
          name="workspace"
          disabled={busy}
          value={workspace}
          onChange={(e) => {
            reset();
            setWorkspace(e.target.value);
          }}
          required
          maxLength={48}
        />
      </label>
      <label>
        Hosted API key · session only
        <input
          type="password"
          autoComplete="off"
          disabled={busy}
          value={key}
          onChange={(e) => {
            reset();
            setKey(e.target.value);
          }}
        />
      </label>
      <p>
        Hosted keys select your workspace and role. Local workspace names
        separate projects on this device.
      </p>
      {feedback && <div role="status">{feedback}</div>}
      {error && <div role="alert">{error}</div>}
      <div className="row wrap">
        <button type="button" disabled={busy} onClick={() => check(false)}>
          Test connection
        </button>
        <button className="primary" disabled={busy}>
          {busy ? "Checking…" : "Connect"}
        </button>
        {sessionStorage.getItem("key") && (
          <button
            type="button"
            disabled={busy}
            onClick={() => {
              sessionStorage.removeItem("key");
              location.reload();
            }}
          >
            Forget key
          </button>
        )}
      </div>
    </form>
  );
}
export function Diagnostics() {
  const { data, isFetching, error, refetch } = useQuery({
    queryKey: ["system"],
    queryFn: () => api("system"),
    enabled: false,
    retry: false,
  });
  return (
    <section className="panel stack">
      <div className="heading">
        <h3>System diagnostics</h3>
        <button disabled={isFetching} onClick={() => refetch()}>
          {isFetching
            ? "Checking…"
            : data
              ? "Refresh diagnostics"
              : "Check system"}
        </button>
      </div>
      <p>
        Check the connected API host and list models from its Ollama endpoint.
        No inference request is sent.
      </p>
      {error && <p role="alert">{error.message}</p>}
      {data && (
        <>
          <div className="cols">
            {Object.entries({
              Host: data.os + " · " + data.architecture,
              "Available memory":
                (data.available_ram / 1073741824).toFixed(1) + " GiB",
              Python: data.python,
              "Node.js on API host": data.node || "Not detected",
              Database: data.database,
              "Concurrent runs": data.concurrency,
              CrewAI: data.crewai ? "Installed" : "Not installed",
              "Redis broker": data.broker_configured
                ? "Configured"
                : "Local execution",
              Sandbox: data.sandbox_configured ? "Configured" : "Disabled",
              Ollama:
                data.ollama === null
                  ? "Unreachable"
                  : data.ollama.length + " models",
            }).map(([k, v]) => (
              <div key={k}>
                <small>{k}</small>
                <div>{String(v)}</div>
              </div>
            ))}
          </div>
          {!!data.ollama?.length && (
            <details>
              <summary>Ollama models</summary>
              <pre>{data.ollama.join("\n")}</pre>
            </details>
          )}
          <small>
            Configuration checks do not establish worker or sandbox health.
          </small>
        </>
      )}
    </section>
  );
}
export function Playground() {
  const [path, set] = useState("health"),
    [method, verb] = useState("GET"),
    [body, write] = useState("{}"),
    [out, show] = useState("");
  return (
    <div className="panel stack">
      <div className="row">
        <select value={method} onChange={(e) => verb(e.target.value)}>
          {["GET", "POST", "PATCH", "DELETE"].map((m) => (
            <option key={m}>{m}</option>
          ))}
        </select>
        <input value={path} onChange={(e) => set(e.target.value)} />
      </div>
      {method !== "GET" && (
        <textarea value={body} onChange={(e) => write(e.target.value)} />
      )}
      <code>
        {method} {base}
        {path}
      </code>
      <button
        onClick={async () => {
          if (
            method !== "GET" &&
            !confirm("Submit this change to your workspace?")
          )
            return;
          const start = performance.now();
          try {
            show(
              JSON.stringify(
                await api(path, method, JSON.parse(body)),
                null,
                2,
              ) +
                "\n" +
                Math.round(performance.now() - start) +
                " ms",
            );
          } catch (e) {
            notify(e);
          }
        }}
      >
        Send request
      </button>
      <pre>{out}</pre>
    </div>
  );
}
