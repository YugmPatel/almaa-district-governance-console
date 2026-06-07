import { AuditEvent } from "../types";

function humanAction(action: string) {
  return action.replace(".", " ").replace(/\b\w/g, (letter) => letter.toUpperCase());
}

export function AuditTable({ events, compact = false }: { events: AuditEvent[]; compact?: boolean }) {
  return (
    <div className="table-wrap overflow-x-auto">
      <table className="data-table min-w-[760px]">
        <thead>
          <tr>
            <th>Event</th>
            <th>Resource</th>
            <th>Actor</th>
            {!compact && <th>Change</th>}
            <th>Time</th>
          </tr>
        </thead>
        <tbody>
          {events.map((event) => (
            <tr key={event.id}>
              <td>
                <span className="rounded-full bg-forest-50 px-2.5 py-1 text-xs font-semibold text-forest-700">
                  {humanAction(event.action)}
                </span>
              </td>
              <td>
                <p className="font-semibold text-slate-800">{event.resource_name}</p>
                <p className="mt-0.5 text-xs text-slate-400">{event.resource_type} · {event.resource_id}</p>
              </td>
              <td className="text-slate-600">{event.actor_name}</td>
              {!compact && (
                <td className="max-w-xs">
                  <p className="truncate text-xs text-slate-500">
                    {event.metadata?.reason ? String(event.metadata.reason) : JSON.stringify(event.after_value ?? event.before_value ?? {})}
                  </p>
                </td>
              )}
              <td className="whitespace-nowrap text-xs text-slate-500">
                {new Date(event.created_at).toLocaleString([], { dateStyle: "medium", timeStyle: "short" })}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

