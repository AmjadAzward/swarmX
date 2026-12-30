"use client";
import { useEffect, useState } from "react";
import {
  QueryClient,
  QueryClientProvider,
  useQuery,
  useQueryClient,
} from "@tanstack/react-query";
import {
  Activity,
  Archive,
  ArrowUpRight,
  Bot,
  Boxes,
  BrainCircuit,
  CalendarClock,
  ChartColumn,
  CheckCheck,
  ChevronRight,
  CircleHelp,
  ClipboardCheck,
  Code2,
  Copy,
  Database,
  Download,
  Edit3,
  FileBox,
  FileText,
  FlaskConical,
  Gauge,
  LayoutDashboard,
  Library,
  Menu,
  MessagesSquare,
  Network as Net,
  PanelLeft,
  Play,
  Plug,
  Plus,
  Search,
  Settings2,
  Shield,
  SquareTerminal,
  Trash2,
  Upload,
  UsersRound,
  Workflow,
  Wrench,
  X,
  Zap,
} from "lucide-react";
import { motion } from "framer-motion";
import {
  api,
  Row,
  Data,
  notify,
  clean,
  sections,
  executable,
  save,
  stamp,
  title,
  useSession,
} from "./client";
import Network from "./Network";
import Editor from "./Editor";
import Inbox, { useInbox } from "./Inbox";
import Monitor, { Approval, DownloadButton } from "./Monitor";
import {
  Lab,
  Launch,
  Settings,
  Playground,
  Usage,
  Diagnostics,
} from "./Operations";

const links: Record<string, Record<string, typeof Bot>> = {
  Workspace: {
    dashboard: LayoutDashboard,
    "command-center": Activity,
    executions: SquareTerminal,
    approvals: Shield,
  },
  Build: {
    agents: Bot,
    teams: UsersRound,
    workflows: Workflow,
    templates: Boxes,
    prompts: FileText,
    schedules: CalendarClock,
  },
  Resources: {
    memory: BrainCircuit,
    knowledge: Library,
    tools: Wrench,
    mcp: Plug,
    providers: Database,
  },
  Observe: {
    tasks: ClipboardCheck,
    messages: MessagesSquare,
    blackboard: Archive,
    artifacts: FileBox,
    usage: ChartColumn,
    evaluations: CheckCheck,
    benchmarks: FlaskConical,
    "audit-logs": Shield,
  },
  Developer: { "api-playground": Code2, settings: Settings2, docs: CircleHelp },
};
const all = Object.keys(Object.assign({}, ...Object.values(links)));
const map: Record<string, string> = {
  "command-center": "executions",
  mcp: "mcp/servers",
};
const repo = "https://github.com/AmjadAzward/swarmX";
function Workspace() {
  const cache = useQueryClient(),
    [route, go] = useState(location.pathname.slice(1) || "home"),
    [compact, collapse] = useState(false),
    [mobile, openMenu] = useState(false),
    [filter, query] = useState(""),
    [status, setStatus] = useState(""),
    [runtime, setRuntime] = useState(""),
    [draft, edit] = useState<Data | null>(null),
    [target, launch] = useState<Row | null>(null),
    [palette, find] = useState(false),
    [search, setSearch] = useState("");
  const { notice } = useSession();
  const [name, id] = route.split("/"),
    kind = map[name] || name;
  const health = useQuery({
    queryKey: ["health"],
    queryFn: () => api("health"),
    retry: false,
  });
  const inbox = useInbox(!!health.data && name !== "home");
  const isList =
    all.includes(name) &&
    !["dashboard", "settings", "api-playground", "docs", "templates"].includes(
      name,
    );
  const except = ["settings", "docs", "home"].includes(name);
  const listing = useQuery<Row[]>({
    queryKey: ["list", kind],
    queryFn: () => api(kind),
    enabled: !!health.data && isList && !id,
    refetchInterval: ["executions", "approvals", "schedules"].includes(kind)
      ? 4000
      : false,
  });
  const config = useQuery<Record<string, Row[]>>({
    queryKey: ["config"],
    queryFn: async () =>
      Object.fromEntries(
        await Promise.all(
          [
            "agents",
            "workflows",
            "prompts",
            "tools",
            "providers",
            "executions",
            "teams",
          ].map(async (path) => [path, await api(path)]),
        ),
      ),
    enabled:
      !!health.data &&
      (!!draft ||
        [
          "evaluations",
          "benchmarks",
          "templates",
          "workflows",
          "teams",
        ].includes(name)),
  });
  const packs = useQuery<Record<string, string[]>>({
    queryKey: ["packs"],
    queryFn: () => api("templates"),
    enabled: !!health.data && name === "templates",
  });
  const [provider, choose] = useState("openai"),
    [model, type] = useState(""),
    [details, inspect] = useState<Data>({});
  function refresh() {
    cache.invalidateQueries();
  }
  function reset(path: string) {
    go(path);
    launch(null);
    edit(null);
    query("");
    setStatus("");
    setRuntime("");
    openMenu(false);
    find(false);
    inspect({});
    window.scrollTo(0, 0);
  }
  function nav(path: string) {
    history.pushState(null, "", "/" + path);
    reset(path || "home");
  }
  useEffect(() => {
    function pop() {
      reset(location.pathname.slice(1) || "home");
    }
    function command(e: KeyboardEvent) {
      if (e.key === "k" && (e.metaKey || e.ctrlKey)) {
        e.preventDefault();
        find(true);
      }
      if (e.key === "Escape") {
        find(false);
        openMenu(false);
      }
    }
    window.addEventListener("popstate", pop);
    window.addEventListener("keydown", command);
    return () => {
      window.removeEventListener("popstate", pop);
      window.removeEventListener("keydown", command);
    };
  }, []);
  useEffect(() => {
    if (notice) {
      const timer = setTimeout(() => notify(""), 6000);
      return () => clearTimeout(timer);
    }
  }, [notice]);
  function open(r: Row) {
    nav("executions/" + r.id);
    refresh();
  }
  async function seed() {
    try {
      const flow = await api("seed", "POST");
      refresh();
      nav("workflows");
      launch(flow);
    } catch (e) {
      notify(e);
    }
  }
  const rows = listing.data || [],
    lists = config.data;
  const preference = "swarmx.workflow." + health.data?.workspace;
  const [chosen, chooseWorkflow] = useState("");
  const preferred = chosen || localStorage.getItem(preference) || "";
  const summary = useQuery<{
    counts: Record<string, number>;
    workflows: Row[];
    current: Row | null;
    agents: Row[];
    recent: Row[];
  }>({
    queryKey: ["dashboard", health.data?.workspace, preferred],
    queryFn: () =>
      api(
        "dashboard" +
          (/^[a-f0-9]{32}$/.test(preferred) ? "?workflow_id=" + preferred : ""),
      ),
    enabled: !!health.data && name === "dashboard",
    refetchInterval: 8000,
    staleTime: 0,
  });
  const current = summary.data?.current;
  const visible = rows.filter((row) => {
    if (kind === "executions") {
      if (
        (status && status !== row.status) ||
        (runtime && runtime !== (row.runtime || "langgraph"))
      )
        return false;
      return [row.plan.name, row.objective, row.id, row.error, row.strategy]
        .join(" ")
        .toLowerCase()
        .includes(filter.toLowerCase());
    }
    return (
      !filter ||
      JSON.stringify(row).toLowerCase().includes(filter.toLowerCase())
    );
  });
  function dashboard() {
    const snapshot = summary.data;
    if (!snapshot)
      return summary.error ? (
        <div className="panel stack">
          <p role="alert">{summary.error.message}</p>
          <button onClick={() => summary.refetch()}>Retry</button>
        </div>
      ) : (
        <p>Loading dashboard…</p>
      );
    return (
      <div className="stack">
        <div className="heading">
          <div>
            <span className="overline">WORKSPACE OVERVIEW</span>
            <h2>Dashboard</h2>
          </div>
          <button
            className="primary"
            onClick={() => {
              nav("workflows");
              edit({});
            }}
          >
            <Plus /> New workflow
          </button>
        </div>
        <div className="stats">
          {[
            ["agents", Bot],
            ["teams", UsersRound],
            ["workflows", Workflow],
            ["executions", Zap],
          ].map(([key, Icon]: any) => (
            <button key={key} onClick={() => nav(key)}>
              <Icon />
              <span>{title(key)}</span>
              <strong>{snapshot.counts[key] ?? 0}</strong>
            </button>
          ))}
        </div>
        <Inbox navigate={nav} compact />
        {current ? (
          <>
            <div className="heading">
              <label>
                Workflow
                <select
                  value={current.id}
                  onChange={(e) => {
                    localStorage.setItem(preference, e.target.value);
                    chooseWorkflow(e.target.value);
                  }}
                >
                  {snapshot.workflows.map((w) => (
                    <option value={w.id} key={w.id}>
                      {w.name}
                    </option>
                  ))}
                </select>
              </label>
              <div className="row">
                <button
                  onClick={() => {
                    nav("workflows");
                    edit(current);
                  }}
                >
                  <Edit3 /> Edit workflow
                </button>
                <button
                  onClick={() => {
                    nav("workflows");
                    launch(current);
                  }}
                >
                  <Play /> Run workflow
                </button>
              </div>
            </div>
            <Network
              key={current.id}
              tasks={current.tasks}
              agents={snapshot.agents}
            />
          </>
        ) : (
          <div className="panel stack">
            <Net />
            <h3>Try a local document workflow</h3>
            <p>
              Inspect text statistics and frequent words in parallel, then
              approve the report. No model or API key required.
            </p>
            <button onClick={seed}>Install & open Document pulse</button>
          </div>
        )}
        <h3>Recent executions</h3>
        {snapshot.recent.map((r) => (
          <button className="entry" key={r.id} onClick={() => open(r)}>
            {r.name} · {stamp(r.created)}
            <b className={"pill " + r.status}>{r.status}</b>
          </button>
        ))}
        {!snapshot.recent.length && (
          <p>Run an agent, team or workflow to see its timeline here.</p>
        )}
      </div>
    );
  }
  function record(r: Row, index: number) {
    const editable = sections.includes(kind);
    const label =
      r.name ||
      r.plan?.name ||
      r.instruction ||
      r.action ||
      r.type ||
      r.operation ||
      r.model ||
      r.task ||
      r.criterion ||
      r.id;
    const key = r.id || r.name || index;
    return (
      <section className="panel stack" key={key}>
        <div className="heading">
          <div>
            <h3>
              {label} {r.archived && <b className="pill">Archived</b>}{" "}
              {r.status && <b className={"pill " + r.status}>{r.status}</b>}
            </h3>
            <p>
              {r.description ||
                r.role ||
                (kind !== "executions" && r.strategy) ||
                r.objective?.slice(0, 120) ||
                r.content?.slice(0, 150) ||
                r.effect ||
                r.payload?.slice(0, 120) ||
                (r.created ? stamp(r.created) : "")}
            </p>
            {kind === "executions" && (
              <small>
                {stamp(r.created)} · {r.runtime || "langgraph"} · {r.strategy} ·{" "}
                {r.finished
                  ? (r.finished - r.created).toFixed(1) + " s"
                  : "Active"}{" "}
                · {r.calls} model calls · {r.tool_calls} tool calls
              </small>
            )}
            {kind === "providers" && (
              <small>
                {r.configured ? "Endpoint configured" : "Credential missing"}
              </small>
            )}
            {editable && (
              <small>
                v{r.version}　{r.id.slice(0, 8)}
              </small>
            )}
          </div>
          <div className="row wrap">
            {executable.includes(kind) && !r.archived && (
              <button onClick={() => launch(r)}>
                <Play /> Run
              </button>
            )}
            {editable && (
              <>
                <button title="Edit" onClick={() => edit(r)}>
                  <Edit3 />
                </button>
                <button
                  title="Duplicate"
                  onClick={() => edit({ ...clean(r), name: r.name + " copy" })}
                >
                  <Copy />
                </button>
                <button
                  title="Export"
                  onClick={() => save(r.name + ".json", clean(r))}
                >
                  <Download />
                </button>
              </>
            )}
            {(editable || kind === "artifacts") && (
              <button
                title="Delete"
                onClick={async () => {
                  if (confirm("Delete " + r.name + "?"))
                    try {
                      await api(kind + "/" + r.id, "DELETE");
                      refresh();
                    } catch (e) {
                      notify(e);
                    }
                }}
              >
                <Trash2 />
              </button>
            )}
            {kind === "executions" && (
              <button onClick={() => open(r)}>
                Inspect <ArrowUpRight />
              </button>
            )}
            {r.execution_id && (
              <button onClick={() => nav("executions/" + r.execution_id)}>
                View run
              </button>
            )}
            {kind === "artifacts" && <DownloadButton item={r} />}
            {["providers", "mcp/servers"].includes(kind) && (
              <button
                onClick={() =>
                  api(
                    kind +
                      "/" +
                      r.name +
                      (kind === "providers" ? "/test" : "/connect"),
                    "POST",
                  )
                    .then((v) => inspect({ ...details, [r.name]: v }))
                    .catch(notify)
                }
              >
                Discover
              </button>
            )}
          </div>
        </div>
        {kind === "approvals" && r.status === "pending" && (
          <Approval item={r} refresh={refresh} />
        )}
        {details[r.name] && (
          <pre>{JSON.stringify(details[r.name], null, 2)}</pre>
        )}
        {kind === "workflows" && lists && index === 0 && (
          <Network tasks={r.tasks} agents={lists.agents} />
        )}
        {kind === "teams" && lists && (
          <div className="row wrap">
            {r.agent_ids.map((a: string) => (
              <span key={a} className="pill">
                {a === r.leader ? "Lead · " : ""}
                {lists.agents.find((i) => i.id === a)?.name || "Missing"}
              </span>
            ))}
          </div>
        )}
        <details>
          <summary>Inspect details</summary>
          <pre>{JSON.stringify(r, null, 2)}</pre>
        </details>
      </section>
    );
  }
  function content() {
    if (name === "settings")
      return (
        <div className="stack">
          <Settings />
          {health.data && <Diagnostics />}
        </div>
      );
    if (name === "docs")
      return (
        <div className="panel stack">
          <h2>Getting started</h2>
          <p>
            Install Document pulse from the dashboard. Open its workflow, enter
            your text, preview the plan and start execution. Inspect the inputs
            and approve the report step. Download the result or replay the
            timeline.
          </p>
          <p>
            For AI agents, configure a backend provider, discover models under
            Providers and create an agent with a matching model ID. Grant only
            required tools at both agent and team level.
          </p>
          <a href={repo}>Repository and setup guide ↗</a>
        </div>
      );
    if (!health.data)
      return (
        <div className="panel stack">
          <h2>{health.error?.message || "Connecting…"}</h2>
          <button onClick={() => nav("settings")}>Connection settings</button>
          <button onClick={() => health.refetch()}>Retry</button>
        </div>
      );
    if (name === "dashboard") return dashboard();
    if (id && kind === "executions")
      return (
        <Monitor
          open={open}
          edit={(d) => {
            nav("workflows");
            edit(d);
          }}
          id={id}
          key={id}
          refresh={refresh}
        />
      );
    if (draft)
      return lists ? (
        <Editor
          kind={kind}
          initial={draft}
          lists={lists}
          cancel={() => edit(null)}
          done={() => {
            edit(null);
            refresh();
            notify("Saved");
          }}
        />
      ) : (
        <p>{config.error?.message || "Loading editor…"}</p>
      );
    if (target)
      return (
        <Launch
          kind={kind}
          item={target}
          open={open}
          edit={(d) => {
            nav("workflows");
            edit(d);
          }}
        />
      );
    if (name === "command-center" && rows.length)
      return (
        <Monitor
          open={open}
          edit={(d) => {
            nav("workflows");
            edit(d);
          }}
          key={rows[0].id}
          id={rows[0].id}
          refresh={refresh}
        />
      );
    return (
      <div className="stack">
        <div className="heading">
          <h2>{name === "mcp" ? "MCP servers" : title(name)}</h2>
          <div className="row">
            {sections.includes(kind) && (
              <>
                <label className="button">
                  <Upload /> Import
                  <input
                    hidden
                    type="file"
                    accept=".json"
                    onChange={async (e) => {
                      try {
                        const f = e.target.files?.[0];
                        if (f && f.size < 512000)
                          edit(clean(JSON.parse(await f.text())));
                      } catch {
                        notify("Invalid JSON");
                      }
                    }}
                  />
                </label>
                <button className="primary" onClick={() => edit({})}>
                  <Plus /> Create
                </button>
              </>
            )}
            {kind === "executions" && (
              <button
                onClick={() => {
                  if (
                    confirm("Cancel all active executions in this workspace?")
                  )
                    api("emergency-stop", "POST").then(refresh).catch(notify);
                }}
              >
                Stop all
              </button>
            )}
          </div>
        </div>
        {name === "approvals" && (
          <>
            <Inbox navigate={nav} />
            <h3>Recent approval history</h3>
          </>
        )}
        {name === "api-playground" && <Playground />}
        {name === "templates" && (
          <>
            <p>
              Install a sequential team with plan approval. You can edit its
              roles before running.
            </p>
            <div className="row">
              <select onChange={(e) => choose(e.target.value)} value={provider}>
                {lists?.providers.map((p) => (
                  <option key={p.name}>{p.name}</option>
                ))}
              </select>
              <input
                placeholder="Model ID"
                onChange={(e) => type(e.target.value)}
              />
            </div>
            {Object.entries(packs.data || {}).map(([key, roles]) => (
              <section className="panel stack" key={key}>
                <h3>{key}</h3>
                <p>{roles.join(" → ")}</p>
                <button
                  disabled={!model}
                  onClick={() =>
                    api("templates", "POST", { name: key, provider, model })
                      .then(() => {
                        refresh();
                        nav("teams");
                      })
                      .catch(notify)
                  }
                >
                  Install team
                </button>
              </section>
            ))}
          </>
        )}
        {kind === "usage" && !!rows.length && <Usage rows={rows} />}
        {["evaluations", "benchmarks"].includes(kind) && lists && (
          <Lab kind={kind} runs={lists.executions} refresh={refresh} />
        )}
        {isList && (
          <>
            {kind === "executions" && (
              <div className="cols">
                <label>
                  Status
                  <select
                    value={status}
                    onChange={(e) => setStatus(e.target.value)}
                  >
                    <option value="">All statuses</option>
                    {[
                      "running",
                      "waiting",
                      "paused",
                      "completed",
                      "cancelled",
                      "failed",
                    ].map((v) => (
                      <option key={v} value={v}>
                        {title(v)}
                      </option>
                    ))}
                  </select>
                </label>
                <label>
                  Runtime
                  <select
                    value={runtime}
                    onChange={(e) => setRuntime(e.target.value)}
                  >
                    <option value="">All runtimes</option>
                    <option value="langgraph">LangGraph</option>
                    <option value="crewai">CrewAI</option>
                  </select>
                </label>
              </div>
            )}
            <input
              placeholder={
                kind === "executions"
                  ? "Search name, input, ID, strategy or error"
                  : "Search records"
              }
              value={filter}
              onChange={(e) => query(e.target.value)}
            />
            {!rows.length && (
              <section className="panel stack">
                <p>
                  {listing.error?.message ||
                    (listing.isLoading
                      ? "Loading…"
                      : name === "mcp"
                        ? "No MCP servers. Set SWARM_MCP in the backend environment."
                        : "No records yet.")}
                </p>
                {executable.includes(kind) && (
                  <button onClick={seed}>Install & open Document pulse</button>
                )}
              </section>
            )}
            {kind === "executions" && (
              <div className="heading">
                <small>
                  {visible.length} of {rows.length} recent executions
                </small>
                {(filter || status || runtime) && (
                  <button
                    onClick={() => {
                      query("");
                      setRuntime("");
                      setStatus("");
                    }}
                  >
                    Clear filters
                  </button>
                )}
              </div>
            )}
            {rows.length > 0 && !visible.length && <p>No matching records.</p>}
            {visible.map(record)}
          </>
        )}
      </div>
    );
  }
  const brand = (
    <button className="brand" onClick={() => nav("")}>
      <img src="/icon.svg" alt="" width={34} />
      SwarmX
    </button>
  );
  if (name === "home")
    return (
      <div className="landing">
        <header>
          {brand}
          <div className="row">
            <a href={repo}>GitHub ↗</a>
            <button onClick={() => nav("docs")}>Docs</button>
          </div>
        </header>
        <div className="hero">
          <motion.div
            initial={{ opacity: 0, y: 12 }}
            animate={{ opacity: 1, y: 0 }}
            className="stack"
          >
            <span className="overline">
              SWARMX　/　MULTI-AGENT ORCHESTRATION
            </span>
            <h1>
              Individual intelligence.
              <br />
              <em>Collective power.</em>
            </h1>
            <p>
              Build agent teams on a visual canvas. Control what they can do,
              review decisions and trace each result back to its source.
            </p>
            <div className="row">
              <button className="primary" onClick={() => nav("dashboard")}>
                Open workspace <ChevronRight />
              </button>
              <button onClick={() => nav("docs")}>Quickstart</button>
            </div>
          </motion.div>
          <div className="preview">
            <div className="heading">
              <strong>Document pulse</strong>
              <b className="pill">Workflow preview</b>
            </div>
            <Network
              tasks={[
                "Text analysis",
                "Keyword extraction",
                "Review and publish",
              ].map((instruction, i) => ({
                key: String(i),
                agent_id: String(i),
                instruction,
                dependencies: i === 2 ? ["0", "1"] : [],
                approval: i === 2,
              }))}
              agents={["Text analyst", "Keyword analyst", "Report builder"].map(
                (name, i) => ({
                  id: String(i),
                  name,
                  model: ["text.metrics", "text.keywords", "markdown.report"][
                    i
                  ],
                }),
              )}
            />
          </div>
        </div>
        <footer>
          LangGraph orchestration　 /　 MCP permissions　 /　 Human approvals　
          /　 Reference evaluations　 /　 MIT license
        </footer>
      </div>
    );
  return (
    <div
      className={
        "shell " + (compact ? "compact " : "") + (mobile ? "mobile" : "")
      }
    >
      <nav>
        {brand}
        <button className="space" onClick={() => nav("settings")}>
          <Net /> {health.data?.workspace || "Connect"} <ChevronRight />
        </button>
        {Object.entries(links).map(([group, items]) => (
          <div key={group}>
            <small>{group}</small>
            {Object.entries(items).map(([k, Icon]) => (
              <button
                key={k}
                title={title(k)}
                className={name === k ? "active" : ""}
                onClick={() => nav(k)}
              >
                <Icon />
                <span>{k === "mcp" ? "MCP servers" : title(k)}</span>
                {k === "approvals" && !!inbox.data?.total && (
                  <span
                    className="pill waiting"
                    aria-label={inbox.data.total + " pending"}
                  >
                    {inbox.data.total}
                  </span>
                )}
              </button>
            ))}
          </div>
        ))}
      </nav>
      <main>
        <header>
          <div className="row">
            <button
              className="desk"
              title="Collapse navigation"
              onClick={() => collapse(!compact)}
            >
              <PanelLeft />
            </button>
            <button className="mob" onClick={() => openMenu(!mobile)}>
              <Menu />
            </button>
            <button onClick={() => nav(name)}>{title(name)}</button>
            {(draft || target || id) && <ChevronRight />}
          </div>
          <div className="row">
            <button onClick={() => find(true)}>
              <Search /> <span className="desk">Jump to　⌘ K</span>
            </button>
            <small>{health.data ? "● Online" : "○ Offline"}</small>
          </div>
        </header>
        <div className="body">
          {!except && config.error && (
            <p role="alert">{config.error.message}</p>
          )}
          {content()}
        </div>
      </main>
      {palette && (
        <div className="shade" onClick={() => find(false)}>
          <div className="panel stack" onClick={(e) => e.stopPropagation()}>
            <input
              autoFocus
              placeholder="Find a page…"
              onChange={(e) => setSearch(e.target.value)}
            />
            {all
              .filter((k) => k.includes(search.toLowerCase()))
              .map((k) => (
                <button key={k} onClick={() => nav(k)}>
                  {title(k)}
                </button>
              ))}
          </div>
        </div>
      )}
      {notice && (
        <button className="toast" role="alert" onClick={() => notify("")}>
          {notice}
          <X />
        </button>
      )}
    </div>
  );
}
export default function Studio() {
  const [client] = useState(
    () =>
      new QueryClient({
        defaultOptions: { queries: { retry: 1, staleTime: 15000 } },
      }),
  );
  const [ready, set] = useState(false);
  useEffect(() => set(true), []);
  return (
    <QueryClientProvider client={client}>
      {ready && <Workspace />}
    </QueryClientProvider>
  );
}
