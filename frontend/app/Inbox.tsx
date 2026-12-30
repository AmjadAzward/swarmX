import { useQuery } from "@tanstack/react-query";
import { useEffect, useState } from "react";
import { ArrowUpRight, Shield, ChevronLeft, ChevronRight } from "lucide-react";
import { api, stamp } from "./client";

type Entry = {
  id: string;
  execution_id: string;
  name: string;
  action: string;
  task: string;
  expires: number;
};
export function useInbox(enabled: boolean, page = 0) {
  return useQuery<{ total: number; items: Entry[] }>({
    queryKey: ["approval-inbox", page],
    queryFn: () => api("approval-inbox?limit=10&offset=" + page * 10),
    enabled,
    refetchInterval: enabled ? 8000 : false,
    staleTime: 3000,
    retry: 1,
  });
}
export default function Inbox({
  navigate,
  compact = false,
}: {
  navigate: (s: string) => void;
  compact?: boolean;
}) {
  const [page, setPage] = useState(0);
  const { data, error } = useInbox(true, page);
  useEffect(() => {
    if (data && page > 0 && !data.items.length)
      setPage(Math.max(0, Math.ceil(data.total / 10) - 1));
  }, [data, page]);
  if (error)
    return <p role="alert">Could not load approvals. {error.message}</p>;
  if (!data) return compact ? null : <p>Checking for pending requests…</p>;
  if (!data.total)
    return compact ? null : (
      <p className="panel">No approvals waiting for review.</p>
    );
  return (
    <section className="panel stack inbox">
      <div className="heading">
        <h3>
          <Shield size={16} /> Awaiting review · {data.total}
        </h3>
        {compact ? (
          <button onClick={() => navigate("approvals")}>
            View all <ArrowUpRight />
          </button>
        ) : (
          <small>Earliest deadline first</small>
        )}
      </div>
      {data.items.slice(0, compact ? 3 : 10).map((item) => (
        <button
          key={item.id}
          className="entry"
          onClick={() => navigate("executions/" + item.execution_id)}
        >
          <span>
            <strong>{item.name}</strong> · {item.action} {item.task}
            <small>Expires {stamp(item.expires)}</small>
          </span>
          <span className="row">
            Review <ArrowUpRight />
          </span>
        </button>
      ))}
      {!compact && data.total > 10 && (
        <div className="row">
          <button disabled={!page} onClick={() => setPage(page - 1)}>
            <ChevronLeft /> Previous
          </button>
          <small>
            Page {page + 1} of {Math.ceil(data.total / 10)}
          </small>
          <button
            disabled={(page + 1) * 10 >= data.total}
            onClick={() => setPage(page + 1)}
          >
            Next <ChevronRight />
          </button>
        </div>
      )}
    </section>
  );
}
