import { useEffect, useRef, useState } from "react";
import { select } from "d3-selection";
import { flamegraph } from "d3-flame-graph";
import "d3-flame-graph/dist/d3-flamegraph.css";

const VIEWS = [
  { id: "threads", label: "Threads" },
  { id: "tasks", label: "Async tasks" },
];

function FlameGraph({ data }) {
  const ref = useRef(null);

  useEffect(() => {
    const element = ref.current;
    const chart = flamegraph()
      .width(element.clientWidth || 960)
      .cellHeight(18);

    select(element).datum(structuredClone(data)).call(chart);

    return () => {
      chart.destroy();
      element.replaceChildren();
    };
  }, [data]);

  return <div ref={ref} />;
}

export default function ProfileViews({ threads, tasks }) {
  const [view, setView] = useState("threads");
  const data = view === "threads" ? threads : tasks;

  return (
    <section>
      <nav>
        {VIEWS.map(({ id, label }) => (
          <button
            key={id}
            type="button"
            aria-pressed={view === id}
            onClick={() => setView(id)}
          >
            {label}
          </button>
        ))}
      </nav>

      {data?.children?.length ? (
        <FlameGraph key={view} data={data} />
      ) : (
        <p>No samples for this view.</p>
      )}
    </section>
  );
}
