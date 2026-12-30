import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { GitCompareArrows } from "lucide-react";
import { api, Row, stamp } from "./client";

function duration(r: Row) {
  return (r.finished - r.created).toFixed(2) + " s";
}
function charge(r: Row) {
  return r.cost ? "$" + r.cost.toFixed(6) : "Unavailable";
}
function Output({ run, other }: { run: Row; other: Row }) {
  const known = new Set<string>((other.result || "").split("\n"));
  const output: string = run.result || "";
  return (
    <div className="stack">
      <strong>
        {run.plan.name} · v{run.source_version}
      </strong>
      <small>
        {stamp(run.created)} · {run.status}
      </small>
      <details>
        <summary>Input</summary>
        <pre>{run.objective}</pre>
      </details>
      {output ? (
        <pre>
          {output.split("\n").map((line, i) => (
            <span
              key={i}
              className={line && !known.has(line) ? "distinct" : ""}
            >
              {line}
              {"\n"}
            </span>
          ))}
        </pre>
      ) : (
        <p>{run.error || "No deliverable"}</p>
      )}
    </div>
  );
}
export default function Comparison({ run }: { run: Row }) {
  const [show, toggle] = useState(false),
    [id, choose] = useState<string>(run.rerun_of || "");
  const list = useQuery<Row[]>({
    queryKey: ["comparisons", run.id],
    queryFn: () => api("executions"),
    enabled: show,
  });
  const previous = useQuery<Row>({
    queryKey: ["comparison", id],
    queryFn: () => api("executions/" + id),
    enabled: show && !!id,
  });
  const a = previous.data;
  const options = (list.data || []).filter(
    (r) => r.finished && r.id !== run.id,
  );
  return (
    <section className="stack">
      <button aria-expanded={show} onClick={() => toggle(!show)}>
        <GitCompareArrows />
        {show ? "Close comparison" : "Compare runs"}
      </button>
      {show && (
        <div className="panel stack">
          <label>
            Compare this execution with
            <select value={id} onChange={(e) => choose(e.target.value)}>
              <option value="">Select a finished execution…</option>
              {id && !options.some((r) => r.id === id) && (
                <option value={id}>{id.slice(0, 8)}</option>
              )}
              {options.map((r) => (
                <option key={r.id} value={r.id}>
                  {r.plan.name} · {stamp(r.created)} · {r.id.slice(0, 8)}
                </option>
              ))}
            </select>
          </label>
          {!list.isPending && !options.length && !id && (
            <p>Complete another execution to compare results.</p>
          )}
          {(list.error || previous.error) && (
            <p role="alert">{list.error?.message || previous.error?.message}</p>
          )}
          {a && (
            <>
              <div className="comparison">
                <div>
                  <b>Metric</b>
                  <b>Selected</b>
                  <b>Current</b>
                </div>
                {[
                  ["Elapsed", duration(a), duration(run)],
                  ["Model calls", a.calls, run.calls],
                  ["Tool calls", a.tool_calls, run.tool_calls],
                  ["Budget tokens", a.tokens, run.tokens],
                  ["Estimated / reserved", charge(a), charge(run)],
                ].map(([label, left, right]) => (
                  <div key={label}>
                    <span>{label}</span>
                    <span>{left}</span>
                    <span>{right}</span>
                  </div>
                ))}
              </div>
              <p>
                {a.objective === run.objective
                  ? "Same input."
                  : "Inputs differ."}{" "}
                {a.result && a.result === run.result
                  ? "Identical deliverables."
                  : "Highlighted lines appear in only one output."}
              </p>
              <div className="cols">
                <Output run={a} other={run} />
                <Output run={run} other={a} />
              </div>
            </>
          )}
        </div>
      )}
    </section>
  );
}
