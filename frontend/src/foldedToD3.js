/**
 * Convert folded stacks ("main;handler;query 12" per line)
 * into the nested JSON that d3-flame-graph expects.
 */
export function foldedToD3(text, rootName = "all") {
  const root = { name: rootName, value: 0, children: new Map() };

  for (const line of text.split("\n")) {
    // The count follows the last space; frame names may contain spaces
    const match = line.trim().match(/^(.+)\s+(\d+)$/);
    if (!match) continue;

    const count = Number(match[2]);
    let node = root;
    node.value += count;

    for (const frame of match[1].split(";")) {
      if (!node.children.has(frame)) {
        node.children.set(frame, { name: frame, value: 0, children: new Map() });
      }
      node = node.children.get(frame);
      node.value += count;
    }
  }

  return toPlain(root);
}

function toPlain({ name, value, children }) {
  return { name, value, children: Array.from(children.values(), toPlain) };
}
