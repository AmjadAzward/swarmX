import { create } from "zustand";
export type Data = Record<string, any>;
export type Row = Data & {
  id: string;
  name: string;
  version: number;
  created: number;
};
export type Task = {
  key: string;
  agent_id: string;
  instruction: string;
  dependencies: string[];
  approval?: boolean;
  contains?: string;
  x?: number;
  y?: number;
};
export const base =
  (process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000") + "/api/v1/";
export const useSession = create<{
  notice: string;
  notify: (s: string) => void;
}>((set) => ({ notice: "", notify: (notice) => set({ notice }) }));
// Resolve the workspace once per page. A different tab may change the next startup preference.
export const activeWorkspace =
  typeof window === "undefined"
    ? "local"
    : localStorage.getItem("workspace") || "local";
function headers() {
  const key = sessionStorage.getItem("key");
  return {
    "Content-Type": "application/json",
    "X-Workspace": activeWorkspace,
    ...(key ? { Authorization: "Bearer " + key } : {}),
  };
}
export async function request(
  path: string,
  method = "GET",
  data?: unknown,
  signal?: AbortSignal,
) {
  if (!/^[a-z0-9_/?=&.-]+$/i.test(path) || path.includes(".."))
    throw Error("Invalid endpoint");
  const r = await fetch(base + path, {
    method,
    headers: headers(),
    body: method === "GET" ? undefined : JSON.stringify(data ?? {}),
    signal,
    redirect: "error",
  });
  if (!r.ok)
    throw Error((await r.json().catch(() => ({}))).detail || r.statusText);
  return r;
}
export async function api(path: string, method = "GET", data?: unknown) {
  return (await request(path, method, data)).json();
}
export function save(name: string, value: unknown) {
  const blob =
    value instanceof Blob
      ? value
      : new Blob([JSON.stringify(value, null, 2)], {
          type: "application/json",
        });
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = name;
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 2000);
}
export async function watch(
  id: string,
  signal: AbortSignal,
  receive: (item: Row) => void,
) {
  let offset = 0;
  while (!signal.aborted) {
    try {
      const reader = (
        await request(
          "executions/" + id + "/stream?offset=" + offset,
          "GET",
          undefined,
          signal,
        )
      )
        .body!.pipeThrough(new TextDecoderStream())
        .getReader();
      let buffer = "";
      while (true) {
        const { done, value } = await reader.read();
        if (done) return;
        buffer += value;
        const parts = buffer.split("\n\n");
        buffer = parts.pop()!;
        for (const frame of parts) {
          const line = frame.split("\n").find((l) => l.startsWith("data: "));
          if (line) {
            receive(JSON.parse(line.slice(6)));
            offset++;
          }
        }
      }
    } catch {
      if (!signal.aborted)
        await new Promise((resolve) => setTimeout(resolve, 2000));
    }
  }
}
export function clean(row: Data) {
  return Object.fromEntries(
    Object.entries(row).filter(
      ([k]) =>
        !["id", "version", "updated", "created", "last_run", "error"].includes(
          k,
        ),
    ),
  );
}
export function stamp(t: number) {
  return new Date(t * 1000).toLocaleString();
}
export const sections = [
  "agents",
  "teams",
  "workflows",
  "prompts",
  "memory",
  "knowledge",
  "schedules",
];
export const executable = ["agents", "teams", "workflows"];
export const title = (s: string) =>
  s.replaceAll("-", " ").replace(/^./, (c) => c.toUpperCase());
export function notify(e: unknown) {
  useSession.getState().notify(e instanceof Error ? e.message : String(e));
}
