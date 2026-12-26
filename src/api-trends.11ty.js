import trends from "./_data/trends.js";
export const data = { permalink: "/api/trends.json", eleventyExcludeFromCollections: true };
export function render() {
  return JSON.stringify(trends.api, null, 2) + "\n";
}
