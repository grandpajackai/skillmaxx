export const data = { permalink: "/tools/mcp-lookup.json", eleventyExcludeFromCollections: true };

export function render({ mcpLookup }) {
  return JSON.stringify(mcpLookup);
}
