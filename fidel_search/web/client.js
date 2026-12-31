const form = document.querySelector("#search");
const query = document.querySelector("#query");
const status = document.querySelector("#status");
const results = document.querySelector("#results");
let activeRequest;

function displayResult(result) {
  const item = document.createElement("li");
  const meta = document.createElement("div");
  meta.className = "result-meta";
  const title = document.createElement("strong");
  title.textContent = result.id;
  const match = document.createElement("span");
  match.className = "match";
  match.textContent = result.match;
  meta.append(title, match);
  const text = document.createElement("p");
  text.className = "result-text";
  text.dir = "auto";
  text.textContent = result.text;
  item.append(meta, text);
  return item;
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  activeRequest?.abort();
  const request = new AbortController();
  activeRequest = request;
  results.replaceChildren();
  status.textContent = "Searching…";
  try {
    const params = new URLSearchParams({ q: query.value });
    const response = await fetch(`/api/search?${params}`, { signal: request.signal });
    const data = await response.json();
    if (request !== activeRequest) return;
    if (!response.ok) throw new Error(data.error || "Search failed");
    results.replaceChildren(...data.results.map(displayResult));
    const count = data.results.length;
    status.textContent = count === 0 ? "No matching documents." : `${count} result${count === 1 ? "" : "s"}`;
  } catch (error) {
    if (request !== activeRequest || request.signal.aborted) return;
    status.textContent = error.message;
  }
});
