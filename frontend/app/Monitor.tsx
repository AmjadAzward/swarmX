import Comparison from "./Comparison";
import { useEffect, useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { Pause, Play, Square, Download, Check, X, History } from "lucide-react";
import { Row, Data, api, notify, request, save, stamp, watch } from "./client";
import { Launch } from "./Operations";
import Network from "./Network";
import Markdown from "react-markdown";
export function Approval({
  item,
  refresh,
}: {
  item: Row;
  refresh: () => void;
}) {
  const [busy, set] = useState(false);
  async function decide(action: string) {
    set(true);
    try {
      await api("approvals/" + item.id + "/" + action, "POST");
      refresh();
    } catch (e) {
      notify(e);
    } finally {
      set(false);
    }
  }
  return (
    <div className="panel warning stack">
      <strong>
        Approval required · {item.action} {item.task}
      </strong>
      <small>
        Expires {stamp(item.expires)} · Cost limit {item.cost_limit ?? "unset"}
      </small>
      <pre>{JSON.stringify(item.params, null, 2)}</pre>
      <div className="row">
        <button disabled={busy} onClick={() => decide("reject")}>
          <X /> Reject
        </button>
        <button
          className="primary"
          disabled={busy}
          onClick={() => decide("approve")}
        >
          <Check /> Approve
        </button>
      </div>
    </div>
  );
}
export function DownloadButton({ item }: { item: Row }) {
  return (
    <button
      onClick={() =>
        request("artifacts/" + item.id + "/download")
          .then((r) => r.blob())
          .then((blob) => save(item.name, blob))
          .catch(notify)
      }
    >
      <Download /> Download
    </button>
  );
}
export default function Monitor({
  id,
  refresh,
  open,
  edit,
}: {
  id: string;
  open: (row: Row) => void;
  edit: (d: Data) => void;
  refresh: () => void;
}) {
  const [target, rerun] = useState<Row | null>(null);
  const [events, set] = useState<Row[]>([]),
    [cursor, seek] = useState<number | null>(null),
    [filter, search] = useState("");
  const query = useQuery({
    queryKey: ["run", id],
    queryFn: () => api("executions/" + id),
    refetchInterval: (q) =>
      ["running", "waiting", "paused"].includes(q.state.data?.status)
        ? 2000
        : false,
  });
  const r = query.data;
  const approvals = useQuery({
    queryKey: ["pending", id],
    queryFn: async () =>
      (await api("approvals")).filter(
        (a: Row) => a.execution_id === id && a.status === "pending",
      ),
    enabled: r?.status === "waiting",
    refetchInterval: r?.status === "waiting" ? 2500 : false,
  });
  const outputs = useQuery({
    queryKey: ["outputs", id],
    queryFn: () => api("executions/" + id + "/artifacts"),
    enabled: r?.status === "completed",
  });
  useEffect(() => {
    const c = new AbortController();
    watch(id, c.signal, (item) => {
      if (c.signal.aborted) return;
      set((old) => [...old, item]);
      if (
        item.type.startsWith("execution.") ||
        item.type === "checkpoint.saved" ||
        item.type === "approval.requested"
      )
        query.refetch();
    });
    return () => c.abort();
  }, [id]);
  if (!r) return <p>{query.error?.message || "Opening execution…"}</p>;
  const kind = r.request.team_id
    ? "teams"
    : r.request.workflow_id
      ? "workflows"
      : "agents";
  if (target)
    return (
      <div className="stack">
        <button onClick={() => rerun(null)}>Back to execution</button>
        <Launch
          kind={kind}
          item={target}
          open={open}
          edit={edit}
          previous={r}
        />
      </div>
    );
  function reload() {
    query.refetch();
    approvals.refetch();
    refresh();
  }
  function action(name: string) {
    if (name === "cancel" && !confirm("Cancel this execution?")) return;
    api("executions/" + id + "/" + name, "POST")
      .then(reload)
      .catch(notify);
  }
  const shown = events.slice(0, cursor ?? events.length);
  const states: Data = {};
  for (const e of shown) {
    if (e.states)
      for (const [k, status] of Object.entries(e.states))
        states[k] = { ...states[k], status };
    if (e.task && e.type === "agent.started")
      states[e.task] = { status: "running" };
    if (e.type === "task.completed")
      states[e.task] = { status: "completed", output: e.record.content };
  }
  return (
    <div className="stack">
      <div className="heading">
        <div>
          <span className="overline">
            {(r.runtime || "langgraph").toUpperCase()} / V{r.source_version}
          </span>
          <h2>
            {r.plan.name} <b className={"pill " + r.status}>{r.status}</b>
          </h2>
        </div>
        <div className="row wrap">
          {r.finished && (
            <button
              onClick={() =>
                api(kind + "/" + r.request[kind.slice(0, -1) + "_id"])
                  .then((row) => {
                    if (row.archived)
                      return notify(
                        "Restore the archived target before rerunning.",
                      );
                    rerun(row);
                  })
                  .catch(notify)
              }
            >
              <Play /> Edit and rerun
            </button>
          )}
          {r.rerun_of && (
            <button onClick={() => open({ id: r.rerun_of } as Row)}>
              Original run
            </button>
          )}
          {r.status === "running" && (
            <button onClick={() => action("pause")}>
              <Pause /> Pause
            </button>
          )}
          {r.status === "paused" && (
            <button onClick={() => action("resume")}>
              <Play /> Resume
            </button>
          )}
          {["running", "paused", "waiting"].includes(r.status) && (
            <button onClick={() => action("cancel")}>
              <Square /> Cancel
            </button>
          )}
          {r.finished && (
            <button
              title="Contains inputs, configuration, events and artifacts"
              onClick={() =>
                request("executions/" + id + "/bundle")
                  .then((res) => res.blob())
                  .then((blob) => save("swarmx-" + id + ".zip", blob))
                  .catch(notify)
              }
            >
              <Download /> Download ZIP
            </button>
          )}
          <button onClick={() => save(id + ".json", { run: r, events })}>
            <Download /> Export
          </button>
        </div>
      </div>
      <div className="row wrap">
        <span>{r.objective.slice(0, 180)}</span>
        <small>
          {r.calls} model calls · {r.tool_calls} tool calls · {r.tokens} /{" "}
          {r.plan.max_tokens} budget tokens ·{" "}
          {r.cost
            ? "$" + r.cost.toFixed(5) + " estimated / reserved"
            : "Cost unavailable"}
        </small>
      </div>
      {r.error && <div role="alert">{r.error}</div>}
      {r.finished && cursor === null && <Comparison run={r} />}
      <Network
        tasks={r.plan.tasks}
        agents={Object.values(r.agents)}
        states={cursor === null ? r.states : states}
      />
      {r.status === "waiting" &&
        approvals.data?.map((a: Row) => (
          <Approval item={a} key={a.id} refresh={reload} />
        ))}
      {r.result && cursor === null && (
        <article className="panel stack">
          <div className="heading">
            <h3>Deliverable</h3>
            {outputs.data?.map((a: Row) => (
              <DownloadButton key={a.id} item={a} />
            ))}
          </div>
          <Markdown skipHtml components={{ img: () => null }}>
            {r.result}
          </Markdown>
        </article>
      )}
      <section className="panel stack">
        <div className="heading">
          <h3>Event timeline · {shown.length}</h3>
          <button onClick={() => seek(cursor === null ? 0 : null)}>
            <History />
            {cursor === null ? "Replay" : "Exit replay"}
          </button>
        </div>
        {cursor !== null && (
          <input
            aria-label="Replay position"
            type="range"
            min={0}
            max={events.length}
            value={cursor}
            onChange={(e) => seek(Number(e.target.value))}
          />
        )}
        <input
          placeholder="Filter events"
          value={filter}
          onChange={(e) => search(e.target.value)}
        />
        {shown
          .filter((e) =>
            JSON.stringify(e).toLowerCase().includes(filter.toLowerCase()),
          )
          .reverse()
          .map((e) => (
            <details key={e.id}>
              <summary>
                <span className="mono">
                  {new Date(e.created * 1000).toLocaleTimeString()}
                </span>
                　{e.type}　{e.task}
              </summary>
              <pre>{JSON.stringify(e, null, 2)}</pre>
            </details>
          ))}
      </section>
    </div>
  );
}
