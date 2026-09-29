"use strict";

(() => {
  const match = window.location.pathname.match(/^\/lectures\/([0-9a-f]{32})\/?$/);
  const error = document.getElementById("results-error");
  const state = document.getElementById("ready-state");
  const content = document.getElementById("results-content");
  const prepare = document.getElementById("prepare-downloads");
  const rebuild = document.getElementById("rebuild-downloads");
  if (!match) {
    error.textContent = "Lecture not found.";
    error.hidden = false;
    state.textContent = "Unavailable";
    return;
  }
  const lectureId = match[1];
  const base = `/api/lectures/${lectureId}`;
  document.getElementById("lecture-setup").href = `/?lecture=${lectureId}`;

  function element(tag, text, className) {
    const node = document.createElement(tag);
    if (text !== undefined) node.textContent = text;
    if (className) node.className = className;
    return node;
  }

  function size(bytes) {
    return bytes < 1024 ** 2 ? `${(bytes / 1024).toFixed(1)} KiB` : `${(bytes / 1024 ** 2).toFixed(1)} MiB`;
  }

  function action(label, file, className = "") {
    const node = element(file ? "a" : "span", label, `download-action ${className}`);
    if (file) {
      const url = new URL(file.url, window.location.origin);
      if (url.origin !== window.location.origin || !url.pathname.startsWith(`${base}/results/`)) {
        throw new Error("Invalid download link.");
      }
      node.href = url.pathname;
    } else {
      node.setAttribute("aria-disabled", "true");
    }
    return node;
  }

  function render(data) {
    if (data.lecture_id !== lectureId || !Array.isArray(data.parts)) throw new Error("Invalid lecture results.");
    const date = data.lecture_date.split("-").reverse().join(".");
    document.getElementById("lecture-heading").textContent = `${data.course_name} — ${date}`;
    document.title = `${data.course_name} — Recora`;
    state.textContent = data.status === "ready" ? "✓ Ready" : data.status === "attention_required" ? "Downloads need attention" : "Downloads not ready";
    state.classList.toggle("is-ready", data.status === "ready");
    document.getElementById("master-duration").textContent = data.master_duration;
    document.getElementById("part-count").textContent = data.part_count;
    document.getElementById("visual-count").textContent = data.visual_count;
    const warnings = document.getElementById("warning-list");
    warnings.replaceChildren(...data.warnings.map(warning => element("li", warning)));
    document.getElementById("results-warnings").hidden = !data.warnings.length;
    document.getElementById("warnings-label").textContent = `Warnings (${data.warnings.length})`;
    document.getElementById("results-message").textContent = data.message;
    document.getElementById("prepare-area").hidden = data.status === "ready";
    prepare.hidden = !data.can_prepare;
    prepare.textContent = data.status === "attention_required" ? "Rebuild downloads" : "Prepare downloads";
    document.getElementById("rebuild-area").hidden = data.status !== "ready";
    const cards = document.getElementById("part-cards");
    cards.replaceChildren();
    for (const part of data.parts) {
      const card = element("article", undefined, "card part-card");
      card.append(element("h2", `PART ${String(part.part_index).padStart(2, "0")}`));
      card.append(element("p", `Global: ${part.global_range}`, "part-range"));
      card.append(element("p", `Duration: ${part.duration} · Visuals: ${part.visual_count}`, "hint"));
      const actions = element("div", undefined, "part-actions");
      actions.append(action("Download Audio", part.downloads.audio), action("Download Manifest", part.downloads.manifest),
        action("Download Part ZIP", part.downloads.zip, "primary zip-action"));
      card.append(actions);
      if (part.visuals.length) {
        const details = element("details", undefined, "results-details visual-files");
        details.append(element("summary", `Visual files (${part.visuals.length})`));
        const list = element("ul", undefined, "visual-download-list");
        for (const visual of part.visuals) {
          const item = element("li");
          item.append(action(visual.filename, visual.download));
          if (visual.inclusion === "overlap-context") item.append(element("span", "Overlap context", "hint"));
          list.append(item);
        }
        details.append(list);
        card.append(details);
      }
      cards.append(card);
    }
    const timeline = document.getElementById("results-timeline");
    timeline.replaceChildren(...data.visual_timeline.map(visual => element("li",
      `${visual.global_time || "Time unavailable"} — ${visual.filename}${visual.status !== "aligned" ? " · Needs timing" : ""}`)));
    if (!data.visual_timeline.length) timeline.append(element("li", "No visuals uploaded."));
    const archive = document.getElementById("full-archive");
    archive.hidden = !data.full_archive;
    if (data.full_archive) archive.href = action("", data.full_archive).href;
    document.getElementById("archive-note").textContent = data.full_archive
      ? `${size(data.full_archive.size_bytes)} · Includes original media and lecture metadata.` : "Full archive unavailable until downloads are prepared.";
    content.hidden = false;
  }

  async function load(method = "GET") {
    const busy = method === "POST";
    error.hidden = true;
    prepare.disabled = rebuild.disabled = true;
    if (busy) {
      state.textContent = "Preparing downloads…";
      state.classList.remove("is-ready");
      content.setAttribute("aria-busy", "true");
    }
    try {
      const response = await fetch(`${base}/${busy ? "prepare-results" : "results"}`, { method, cache: "no-store" });
      const data = await response.json();
      if (!response.ok) throw new Error(typeof data.detail === "string" ? data.detail : "Lecture downloads are unavailable.");
      render(data);
    } catch (failure) {
      error.textContent = failure.message || "Downloads could not be loaded. Check the local connection and retry.";
      error.hidden = false;
      error.focus();
      state.textContent = "Downloads unavailable";
      state.classList.remove("is-ready");
    } finally {
      prepare.disabled = rebuild.disabled = false;
      content.removeAttribute("aria-busy");
    }
  }
  prepare.addEventListener("click", () => load("POST"));
  rebuild.addEventListener("click", () => load("POST"));
  load();
})();
