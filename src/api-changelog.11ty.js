import changelog from "./_data/changelog.js";
export const data = { permalink: "/api/changelog.json", eleventyExcludeFromCollections: true };
export function render() {
  return JSON.stringify(changelog.api, null, 2) + "\n";
}
