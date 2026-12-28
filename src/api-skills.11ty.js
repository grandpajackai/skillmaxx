import publicApi from "./_data/publicApi.js";
export const data = { permalink: "/api/skills.json", eleventyExcludeFromCollections: true };
export function render() {
  return JSON.stringify(publicApi.skills, null, 2) + "\n";
}
