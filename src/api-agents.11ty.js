import publicApi from "./_data/publicApi.js";
export const data = { permalink: "/api/agents.json", eleventyExcludeFromCollections: true };
export function render() {
  return JSON.stringify(publicApi.agents, null, 2) + "\n";
}
