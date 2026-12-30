import {
  ReactFlow,
  Background,
  Controls,
  MiniMap,
  Handle,
  Position,
  NodeProps,
  Node,
  applyNodeChanges,
  NodeChange,
  MarkerType,
} from "@xyflow/react";
import { useEffect, useState } from "react";
import {
  Bot,
  ChartNoAxesCombined,
  FileText,
  ShieldCheck,
  Maximize2,
  Workflow,
  Plus,
  Trash2,
} from "lucide-react";
import { Task, Data, notify } from "./client";

function Card({ data, selected }: NodeProps) {
  const { label, sub, status, gate, index } = data as Data;
  const Icon = [ChartNoAxesCombined, Bot, FileText][index % 3];
  return (
    <div className={"node " + status + (selected ? " focus" : "")}>
      <Handle type="target" position={Position.Left} />
      <div className="row">
        <span className={"glyph g" + (index % 3)}>
          <Icon size={17} />
        </span>
        <strong>{label}</strong>
        {gate && <ShieldCheck size={14} />}
      </div>
      <div className="row meta">
        <span>{sub}</span>
        <b className={"pill " + status}>{status}</b>
      </div>
      <Handle type="source" position={Position.Right} />
    </div>
  );
}
const nodeTypes = { agent: Card };
function layout(tasks: Task[]) {
  const levels: Record<string, number> = {};
  for (let i = 0; i < tasks.length; i++)
    for (const t of tasks)
      levels[t.key] = Math.max(
        0,
        ...t.dependencies.map((k) => (levels[k] || 0) + 1),
      );
  const count: Record<number, number> = {};
  return tasks.map((t) => {
    const level = levels[t.key];
    const n = count[level] || 0;
    count[level] = n + 1;
    return {
      x: level * 340,
      y:
        (n - (tasks.filter((k) => levels[k.key] === level).length - 1) / 2) *
        160,
    };
  });
}
export default function Network({
  tasks,
  agents,
  states = {},
  change,
}: {
  tasks: Task[];
  agents: (Data & { id: string; name: string })[];
  states?: Data;
  change?: (t: Task[]) => void;
}) {
  const [active, pick] = useState(""),
    [full, expand] = useState(false),
    [nodes, set] = useState<Node[]>([]),
    [newAgent, choose] = useState(""),
    [revision, refresh] = useState(0);
  const selected = tasks.find((t) => t.key === active);
  function update(patch: Partial<Task>) {
    change?.(tasks.map((t) => (t.key === active ? { ...t, ...patch } : t)));
  }
  function remove(key: string) {
    change?.(
      tasks
        .filter((t) => t.key !== key)
        .map((t) => ({
          ...t,
          dependencies: t.dependencies.filter((k) => k !== key),
        })),
    );
    pick("");
  }
  function add() {
    const a = agents.find((a) => a.id === newAgent) || agents[0];
    if (!a) return notify("Create an agent first");
    const key = crypto.randomUUID().slice(0, 8);
    change?.([
      ...tasks,
      {
        key,
        agent_id: a.id,
        instruction: a.objective || a.role,
        dependencies: selected ? [selected.key] : [],
      },
    ]);
    pick(key);
    refresh((n) => n + 1);
  }
  const signature = JSON.stringify([
    tasks,
    agents.map((a) => [a.name, a.id]),
    states,
    active,
  ]);
  useEffect(() => {
    const positions = layout(tasks);
    set(
      tasks.map((t, index) => {
        const a = agents.find((a) => a.id === t.agent_id);
        return {
          id: t.key,
          type: "agent",
          selected: active === t.key,
          position:
            t.x != null && t.y != null ? { x: t.x, y: t.y } : positions[index],
          data: {
            label: a?.name || "Missing agent",
            sub: a?.model || t.key,
            status: states[t.key]?.status || "ready",
            gate: t.approval || a?.approval,
            index,
          },
        };
      }),
    );
  }, [signature]);
  const edges = tasks.flatMap((t) =>
    t.dependencies.map((source) => ({
      id: source + "→" + t.key,
      source,
      target: t.key,
      animated: states[t.key]?.status === "running",
      markerEnd: { type: MarkerType.ArrowClosed },
      style: {
        stroke: states[source]?.status === "completed" ? "#2dd4bf" : "#9277ed",
        strokeWidth: 1.7,
      },
    })),
  );
  return (
    <div className={full ? "canvas full" : "canvas"}>
      <div className="toolbar row">
        {change && (
          <>
            <select
              aria-label="Choose agent"
              value={newAgent}
              onChange={(e) => choose(e.target.value)}
            >
              {agents.map((a) => (
                <option key={a.id} value={a.id}>
                  {a.name}
                </option>
              ))}
            </select>
            <button type="button" onClick={add}>
              <Plus /> Add node
            </button>
            <button
              type="button"
              title="Auto layout"
              onClick={() => {
                change(
                  tasks.map((t) => ({ ...t, x: undefined, y: undefined })),
                );
                refresh((n) => n + 1);
              }}
            >
              <Workflow />
            </button>
          </>
        )}
        <button
          type="button"
          title="Toggle fullscreen"
          onClick={() => {
            expand(!full);
            refresh((n) => n + 1);
          }}
        >
          <Maximize2 />
        </button>
      </div>
      <ReactFlow
        key={revision}
        nodes={nodes}
        edges={edges}
        nodeTypes={nodeTypes}
        fitView
        fitViewOptions={{ padding: 0.24, maxZoom: 1.2 }}
        minZoom={0.15}
        colorMode="dark"
        nodesDraggable={!!change}
        nodesConnectable={!!change}
        deleteKeyCode={null}
        onNodesChange={(changes: NodeChange[]) =>
          set((ns) => applyNodeChanges(changes, ns))
        }
        onNodeClick={(_, n) => pick(n.id)}
        onPaneClick={() => pick("")}
        onNodeDragStop={(_, n) =>
          change?.(
            tasks.map((t) => (t.key === n.id ? { ...t, ...n.position } : t)),
          )
        }
        onConnect={({ source, target }) => {
          const depends = (key: string, seen = new Set<string>()): boolean => {
            if (key === target) return true;
            if (seen.has(key)) return false;
            seen.add(key);
            return !!tasks
              .find((t) => t.key === key)
              ?.dependencies.some((d) => depends(d, seen));
          };
          if (depends(source)) return notify("Connection would create a cycle");
          change?.(
            tasks.map((t) =>
              t.key !== target
                ? t
                : {
                    ...t,
                    dependencies: Array.from(
                      new Set([...t.dependencies, source]),
                    ),
                  },
            ),
          );
        }}
        onEdgeDoubleClick={(_, edge) =>
          change?.(
            tasks.map((t) =>
              t.key !== edge.target
                ? t
                : {
                    ...t,
                    dependencies: t.dependencies.filter(
                      (i) => i !== edge.source,
                    ),
                  },
            ),
          )
        }
      >
        <Background color="#354055" gap={21} size={1.4} />
        <Controls showInteractive={false} />
        {tasks.length > 4 && <MiniMap pannable zoomable />}
      </ReactFlow>
      {selected && (
        <aside className="inspector">
          <div className="row">
            <strong>Task · {active}</strong>
            <button type="button" onClick={() => pick("")}>
              Close
            </button>
          </div>
          {change ? (
            <>
              <label>
                Assignment
                <textarea
                  value={selected.instruction}
                  onChange={(e) => update({ instruction: e.target.value })}
                />
              </label>
              <label>
                Run if input contains
                <input
                  value={selected.contains || ""}
                  onChange={(e) => update({ contains: e.target.value })}
                />
              </label>
              <label>
                <input
                  type="checkbox"
                  checked={!!selected.approval}
                  onChange={(e) => update({ approval: e.target.checked })}
                />{" "}
                Require approval
              </label>
              <button type="button" onClick={() => remove(active)}>
                <Trash2 /> Remove
              </button>
            </>
          ) : (
            <>
              <p>{selected.instruction}</p>
              <pre>{JSON.stringify(states[active] || {}, null, 2)}</pre>
            </>
          )}
        </aside>
      )}
    </div>
  );
}
