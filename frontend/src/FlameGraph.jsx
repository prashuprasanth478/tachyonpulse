import { useEffect, useRef } from "react";
import { select } from "d3-selection";
import { flamegraph } from "d3-flame-graph";
import "d3-flame-graph/dist/d3-flamegraph.css";

// Placeholder data until folded stacks are converted to D3 JSON
const sampleData = {
  name: "root",
  value: 100,
  children: [
    {
      name: "handle_request",
      value: 70,
      children: [
        { name: "time.sleep", value: 45 },
        { name: "serialize", value: 15 },
      ],
    },
    { name: "background_worker", value: 30 },
  ],
};

export default function FlameGraph({ data = sampleData }) {
  const containerRef = useRef(null);

  useEffect(() => {
    const container = containerRef.current;
    const chart = flamegraph()
      .width(container.clientWidth || 960)
      .cellHeight(20);

    // Copy the data so the library cannot change the caller's object
    select(container).datum(structuredClone(data)).call(chart);

    return () => {
      chart.destroy();
      container.replaceChildren();
    };
  }, [data]);

  return <div ref={containerRef} style={{ width: "100%" }} />;
}
