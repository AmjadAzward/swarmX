import { useState } from "react";
import { Check, Upload, Save } from "lucide-react";
import { Row, Data, api, clean, notify, executable, stamp } from "./client";
import Network from "./Network";
export default function Editor({
  kind,
  initial,
  lists,
  done,
  cancel,
}: {
  kind: string;
  initial: Data;
  lists: Record<string, Row[]>;
  done: (row: Row) => void;
  cancel: () => void;
}) {
  const agent = kind === "agents",
    team = kind === "teams",
    flow = kind === "workflows",
    schedule = kind === "schedules";
  const [d, set] = useState<Data>({
    ...(agent
      ? { provider: "local", tools: ["text.metrics"], model: "text.metrics" }
      : {}),
    ...(flow ? { tasks: [] } : {}),
    ...(schedule
      ? {
          next_run: Math.ceil(Date.now() / 1000) + 600,
          interval: 0,
          enabled: true,
        }
      : {}),
    ...clean(initial),
  });
  const [busy, lock] = useState(false),
    [schema, write] = useState(
      initial.output_schema
        ? JSON.stringify(initial.output_schema, null, 2)
        : "",
    ),
    [versions, history] = useState<Row[]>([]),
    [models, options] = useState<string[]>([]);
  const put = (key: string, v: unknown) =>
    set((prev) => ({ ...prev, [key]: v }));
  const field = (
    key: string,
    label: string,
    mode = "text",
    fallback: any = "",
  ) => (
    <label key={key}>
      {mode === "check" ? (
        <>
          <input
            type="checkbox"
            checked={!!d[key]}
            onChange={(e) => put(key, e.target.checked)}
          />{" "}
          {label}
        </>
      ) : (
        <>
          {label}
          {mode === "textarea" ? (
            <textarea
              value={d[key] ?? fallback}
              onChange={(e) => put(key, e.target.value)}
            />
          ) : (
            <input
              type={mode}
              step={mode === "number" ? "any" : undefined}
              value={d[key] ?? fallback}
              onChange={(e) =>
                put(
                  key,
                  mode === "number"
                    ? e.target.value === ""
                      ? undefined
                      : Number(e.target.value)
                    : e.target.value,
                )
              }
            />
          )}
        </>
      )}
    </label>
  );
  const select = (
    key: string,
    label: string,
    items: string[],
    fallback = "",
  ) => (
    <label>
      {label}
      <select
        value={d[key] ?? fallback}
        onChange={(e) => put(key, e.target.value || null)}
      >
        {!fallback && <option value="">None</option>}
        {items.map((i) => (
          <option key={i}>{i}</option>
        ))}
      </select>
    </label>
  );
  const pick = (key: string, label: string, items: Row[]) => (
    <label>
      {label}
      <select
        value={d[key] ?? ""}
        onChange={(e) => {
          put(key, e.target.value || null);
          if (schedule)
            put(
              "workflow_version",
              items.find((i) => i.id === e.target.value)?.version,
            );
        }}
      >
        <option value="">Select…</option>
        {items.map((i) => (
          <option key={i.id} value={i.id}>
            {i.name}
          </option>
        ))}
      </select>
    </label>
  );
  const multi = (key: string, label: string, items: Row[]) => (
    <fieldset>
      <legend>{label}</legend>
      {items.map((i) => {
        const id = i.id || i.name,
          values: string[] = d[key] || [],
          index = values.indexOf(id);
        return (
          <label key={id}>
            <input
              type="checkbox"
              checked={index >= 0}
              onChange={() =>
                put(
                  key,
                  index >= 0 ? values.filter((k) => k !== id) : [...values, id],
                )
              }
            />
            {i.name}{" "}
            {index >= 0 && team && key === "agent_ids"
              ? "· " + (index + 1)
              : ""}
          </label>
        );
      })}
    </fieldset>
  );
  async function submit() {
    lock(true);
    try {
      const body = {
        ...d,
        ...(initial.id ? { version: initial.version } : {}),
        ...(agent ? { output_schema: schema ? JSON.parse(schema) : null } : {}),
      };
      done(
        await api(
          kind + (initial.id ? "/" + initial.id : ""),
          initial.id ? "PATCH" : "POST",
          body,
        ),
      );
    } catch (e) {
      notify(e);
    } finally {
      lock(false);
    }
  }
  return (
    <form
      onSubmit={(e) => {
        e.preventDefault();
        submit();
      }}
    >
      <div className="heading">
        <h2>
          {initial.id ? "Edit" : "New"}{" "}
          {["knowledge", "memory"].includes(kind) ? kind : kind.slice(0, -1)}
        </h2>
        <div className="row">
          <button type="button" onClick={cancel}>
            Cancel
          </button>
          <button className="primary" disabled={busy}>
            <Save /> Save
          </button>
        </div>
      </div>
      <div className="panel stack">
        <div className="cols">
          {field("name", "Name")}
          {field("description", "Description")}
        </div>
        {executable.includes(kind) && field("objective", "Objective")}
        {agent && (
          <>
            <div className="cols">
              {field("role", "Role")}
              {pick("prompt_id", "Versioned prompt", lists.prompts)}
            </div>
            {field("instructions", "System instructions", "textarea")}
            <div className="cols">
              <label>
                Provider
                <select
                  value={d.provider}
                  onChange={(e) => {
                    const provider = e.target.value;
                    options([]);
                    set({
                      ...d,
                      provider,
                      model: provider === "local" ? "text.metrics" : "",
                      tools: provider === "local" ? ["text.metrics"] : [],
                    });
                  }}
                >
                  {["local", ...lists.providers.map((p) => p.name)].map((p) => (
                    <option key={p} value={p}>
                      {p === "local" ? "Local tool · no AI" : p}
                    </option>
                  ))}
                </select>
              </label>
              {d.provider === "local" ? (
                <label>
                  Operation
                  <select
                    value={d.model}
                    onChange={(e) =>
                      set({
                        ...d,
                        model: e.target.value,
                        tools: [e.target.value],
                      })
                    }
                  >
                    {lists.tools
                      .filter(
                        (t) =>
                          !t.name.startsWith("mcp.") &&
                          !t.name.startsWith("connector."),
                      )
                      .map((t) => (
                        <option key={t.name}>{t.name}</option>
                      ))}
                  </select>
                </label>
              ) : (
                <label>
                  Model
                  <div className="row">
                    <input
                      list="discovered"
                      value={d.model}
                      onChange={(e) => put("model", e.target.value)}
                    />
                    <button
                      type="button"
                      onClick={() =>
                        api("providers/" + d.provider + "/models")
                          .then(options)
                          .catch(notify)
                      }
                    >
                      Discover
                    </button>
                  </div>
                  <datalist id="discovered">
                    {models.map((m) => (
                      <option key={m}>{m}</option>
                    ))}
                  </datalist>
                </label>
              )}
            </div>
            {d.provider !== "local" && (
              <>
                <div className="cols">
                  {field("temperature", "Temperature (optional)", "number")}
                  {field("context", "Context limit", "number", 8192)}
                  {field("max_tokens", "Output limit", "number", 512)}
                  {field("iterations", "Iterations", "number", 3)}
                  {field("retries", "Retries", "number", 0)}
                  {field("timeout", "Timeout (s)", "number", 60)}
                </div>
                <label>
                  Output JSON schema
                  <textarea
                    value={schema}
                    onChange={(e) => write(e.target.value)}
                  />
                </label>
                {field(
                  "memory",
                  "Share assigned memory and documents with this provider",
                  "check",
                )}
              </>
            )}
            {field("delegate", "Allow supervisor delegation", "check")}
          </>
        )}
        {team && (
          <>
            {multi(
              "agent_ids",
              "Members · select in execution order",
              lists.agents,
            )}
            <div className="cols">
              {select(
                "runtime",
                "Runtime · CrewAI requires the crew extra and sequential strategy",
                ["langgraph", "crewai"],
                "langgraph",
              )}
              {select(
                "strategy",
                "Strategy",
                [
                  "sequential",
                  "parallel",
                  "hierarchical",
                  "consensus",
                  "debate",
                  "dynamic",
                ],
                "sequential",
              )}
              {pick(
                "leader",
                "Leader",
                lists.agents.filter((a) => d.agent_ids?.includes(a.id)),
              )}
            </div>
          </>
        )}
        {flow && (
          <>
            <p>
              Drag between ports to connect. Double-click an edge to disconnect.
              Select a node to configure it.
            </p>
            <Network
              tasks={d.tasks}
              agents={lists.agents}
              change={(tasks) => put("tasks", tasks)}
            />
          </>
        )}
        {(team || flow) && (
          <details>
            <summary>Budgets & limits</summary>
            <div className="cols">
              {Object.entries({
                max_tasks: 20,
                max_tools: 25,
                max_calls: 25,
                max_tokens: 50000,
                timeout: 600,
                concurrency: 3,
                max_cost: "",
              }).map(([k, v]) => field(k, k.replace("_", " "), "number", v))}
            </div>
          </details>
        )}
        {executable.includes(kind) && (
          <>
            {(!agent || d.provider !== "local") &&
              multi(
                "tools",
                "Allowed tools · required for local operations too",
                lists.tools,
              )}
            {field(
              "approval",
              agent ? "Approve each task" : "Approve plan",
              "check",
            )}
            {!agent &&
              field("final_approval", "Approve final deliverable", "check")}
          </>
        )}
        {schedule && (
          <>
            {pick("workflow_id", "Workflow", lists.workflows)}
            {field("objective", "Input", "textarea")}
            <label>
              Next run · local time
              <input
                type="datetime-local"
                value={new Date(
                  (d.next_run - new Date().getTimezoneOffset() * 60) * 1000,
                )
                  .toISOString()
                  .slice(0, 16)}
                onChange={(e) => {
                  if (e.target.value)
                    put("next_run", Date.parse(e.target.value) / 1000);
                }}
              />
            </label>
            {field(
              "interval",
              "Repeat every (seconds, 0 for once or cron)",
              "number",
            )}
            {field("cron", "After first run, repeat on cron (optional)")}
            {field("timezone", "Cron time zone", "text", "UTC")}
            {field("enabled", "Enabled", "check")}
          </>
        )}
        {["knowledge", "memory", "prompts"].includes(kind) && (
          <>
            {kind === "knowledge" && (
              <label>
                <Upload size={14} /> Import text, CSV, JSON or Markdown
                <input
                  type="file"
                  accept=".txt,.csv,.json,.md"
                  onChange={async (e) => {
                    const file = e.target.files?.[0];
                    if (file && file.size <= 100000)
                      set({
                        ...d,
                        name: file.name,
                        content: await file.text(),
                      });
                    else notify("File must be under 100 KB");
                  }}
                />
              </label>
            )}
            {field("content", "Content", "textarea")}
            {kind !== "prompts" && (
              <>
                {multi(
                  "agent_ids",
                  "Allow retrieval by these agents",
                  lists.agents,
                )}
                {field("expires", "Expiry (optional Unix seconds)", "number")}
              </>
            )}
          </>
        )}
        {field("archived", "Archived", "check")}
        {initial.id && (
          <>
            <button
              type="button"
              onClick={() =>
                api(kind + "/" + initial.id + "/versions")
                  .then(history)
                  .catch(notify)
              }
            >
              Show versions
            </button>
            {versions.map((v) => (
              <details key={v.id}>
                <summary>
                  v{v.version} · {stamp(v.created)}
                </summary>
                <pre>{JSON.stringify(clean(v), null, 2)}</pre>
                <button
                  type="button"
                  onClick={() => {
                    set(clean(v));
                    write(
                      v.output_schema ? JSON.stringify(v.output_schema) : "",
                    );
                  }}
                >
                  <Check /> Restore to editor
                </button>
              </details>
            ))}
          </>
        )}
      </div>
    </form>
  );
}
