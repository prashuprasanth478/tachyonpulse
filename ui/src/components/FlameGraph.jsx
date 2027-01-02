import { useEffect, useRef } from "react";
import { select } from "d3-selection";
import flamegraph from "d3-flame-graph";
import "../../node_modules/d3-flame-graph/dist/d3-flamegraph.css";

export default function FlameGraph({ data }) {
  const containerRef = useRef(null);

  useEffect(() => {
    const container = containerRef.current;
    if (!container || !data) return;

    const chart = flamegraph()
      .width(container.clientWidth || 960)
      .cellHeight(18);

    // The library annotates the objects it draws, so pass it a copy
    select(container).datum(structuredClone(data)).call(chart);

    return () => {
      chart.destroy();
      container.replaceChildren();
    };
  }, [data]);

  return <div ref={containerRef} style={{ width: "100%" }} />;
}
