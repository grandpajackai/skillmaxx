import publicApi from "./_data/publicApi.js";
export const data = { permalink: "/api/summary.json", eleventyExcludeFromCollections: true };
export function render() {
  return JSON.stringify(publicApi.summary, null, 2) + "\n";
}
