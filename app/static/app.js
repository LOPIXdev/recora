"use strict";

(() => {
  const form = document.getElementById("lecture-form");
  const fields = document.getElementById("upload-fields");
  const course = document.getElementById("course");
  const date = document.getElementById("lecture-date");
  const audio = document.getElementById("audio");
  const photos = document.getElementById("photos");
  const progress = document.getElementById("upload-progress");
  const progressBar = document.getElementById("progress-bar");
  const progressMessage = document.getElementById("progress-message");
  const error = document.getElementById("upload-error");
  const success = document.getElementById("upload-success");
  let uploading = false;
  let lastLecture = null;
  const normalizeButton = document.getElementById("normalize-button");
  const retryButton = document.getElementById("retry-button");
  const restartButton = document.getElementById("restart-button");
  const processingMessage = document.getElementById("success-processing");
  const processedDownload = document.getElementById("processed-download");
  const planButton = document.getElementById("plan-button");
  const segmentationMessage = document.getElementById("success-segmentation");
  let canPlan = false;
  let canExport = false;
  const exportButton = document.getElementById("export-button");
  const exportStatus = document.getElementById("export-status");
  const startForm = document.getElementById("audio-start-form");
  const startFields = document.getElementById("audio-start-fields");
  const startClock = document.getElementById("audio-start-clock");
  const startOtherDate = document.getElementById("audio-start-other-date");
  const startDate = document.getElementById("audio-start-date");
  const startOffset = document.getElementById("audio-start-offset");
  const startStatus = document.getElementById("audio-start-status");
  let lastLectureDate = null;
  const clockForm = document.getElementById("visual-clock-form");
  const clockFields = document.getElementById("visual-clock-fields");
  const clockOffset = document.getElementById("visual-clock-offset");
  const clockStatus = document.getElementById("visual-clock-status");

  function localToday() {
    const today = new Date();
    return `${today.getFullYear()}-${String(today.getMonth() + 1).padStart(2, "0")}-${String(today.getDate()).padStart(2, "0")}`;
  }

  function fileSize(bytes) {
    if (bytes < 1024) return `${bytes} B`;
    const unit = bytes < 1024 * 1024 ? "KiB" : bytes < 1024 ** 3 ? "MiB" : "GiB";
    const divisor = unit === "KiB" ? 1024 : unit === "MiB" ? 1024 ** 2 : 1024 ** 3;
    return `${(bytes / divisor).toLocaleString(undefined, { maximumFractionDigits: 1 })} ${unit}`;
  }

  function selections() {
    error.hidden = true;
    const file = audio.files[0];
    document.getElementById("audio-selection").textContent = file ? `${file.name} · ${fileSize(file.size)}` : "No audio selected";
    const count = photos.files.length;
    document.getElementById("photo-count").textContent = `${count} ${count === 1 ? "photo" : "photos"} selected`;
  }

  function showError(message) {
    error.textContent = message;
    error.hidden = false;
    error.focus();
  }

  function setBusy(value) {
    uploading = value;
    fields.disabled = value;
    startFields.disabled = value;
    clockFields.disabled = value;
    form.setAttribute("aria-busy", String(value));
    planButton.disabled = value || !canPlan;
    exportButton.disabled = value || !canExport;
  }

  function showSuccess(session) {
    // Server metadata is always inserted as text. Only a validated server ID
    // becomes a same-origin URL; filenames never become HTML or URL paths.
    if (!session || !/^[0-9a-f]{32}$/.test(session.lecture_id)
        || typeof session.course_name !== "string" || typeof session.lecture_date !== "string"
        || typeof session.original_audio_filename !== "string"
        || !Array.isArray(session.uploaded_image_filenames)) {
      throw new Error("Invalid session response");
    }
    const values = {
      "success-course": session.course_name,
      "success-date": session.lecture_date,
      "success-id": session.lecture_id,
      "success-audio": session.original_audio_filename,
      "success-images": String(session.uploaded_image_filenames.length),
    };
    for (const [id, value] of Object.entries(values)) document.getElementById(id).textContent = value;
    const probe = session.audio_probe;
    const media = probe && probe.media_metadata;
    let summary = "Not yet checked";
    if (probe && probe.success && media) {
      summary = [media.duration_human || "Duration unavailable", media.audio_codec,
        media.sample_rate ? `${media.sample_rate} Hz` : null,
        media.channels ? `${media.channels} ch` : null].filter(Boolean).join(" · ");
      if (media.warnings && media.warnings.length) summary += " · Check status for warnings";
    } else if (probe && probe.status === "failed") {
      summary = `${probe.error || "Audio check failed."} Originals saved.`;
    }
    document.getElementById("success-probe").textContent = summary;
    lastLecture = session.lecture_id;
    lastLectureDate = session.lecture_date;
    showProcessing(session);
    showSegmentation(session);
    showExports(session);
    showImages(session);
    showStartTime(session);
    showClockOffset(session);
    showVisualTimeline(session);
    showVisualParts(session);
    showLifecycle(session);
    normalizeButton.disabled = !(probe && probe.success);
    document.getElementById("lecture-status").href = `/api/lectures/${encodeURIComponent(session.lecture_id)}`;
    document.getElementById("preview-link").href = `/?lecture=${encodeURIComponent(session.lecture_id)}`;
    document.getElementById("results-link").href = `/lectures/${encodeURIComponent(session.lecture_id)}`;
    document.getElementById("results-link").hidden = false;
    success.hidden = false;
    form.reset();
    date.value = localToday();
    selections();
    document.getElementById("success-title").focus();
  }

  function showLifecycle(session) {
    const state = session.processing_status || "uploaded";
    document.getElementById("lifecycle-state").textContent = `Processing state: ${state.replaceAll("_", " ")} · Last completed: ${(session.last_successful_state || "uploaded").replaceAll("_", " ")}`;
    const error = document.getElementById("lifecycle-error");
    error.textContent = session.current_error || "";
    error.hidden = !session.current_error;
    retryButton.hidden = !session.retryable;
    restartButton.hidden = !(session.audio_probe && session.audio_probe.success);
  }

  async function recoveryAction(path, button) {
    if (uploading || !lastLecture) return;
    setBusy(true);
    retryButton.disabled = true;
    restartButton.disabled = true;
    try {
      const response = await fetch(`/api/lectures/${encodeURIComponent(lastLecture)}/${path}`, { method: "POST" });
      const session = await response.json();
      if (!response.ok) throw new Error(typeof session.detail === "string" ? session.detail : "Processing request failed.");
      showSuccess(session);
    } catch (failure) {
      document.getElementById("lifecycle-error").textContent = failure.message || "Request failed. Check lecture status before retrying.";
      document.getElementById("lifecycle-error").hidden = false;
    } finally {
      setBusy(false);
      retryButton.disabled = false;
      restartButton.disabled = false;
    }
  }

  retryButton.addEventListener("click", () => recoveryAction("retry", retryButton));
  restartButton.addEventListener("click", () => recoveryAction("restart-processing", restartButton));

  function showImages(session) {
    const body = document.getElementById("image-metadata-rows");
    body.replaceChildren();
    const records = session.image_metadata;
    document.getElementById("image-metadata-status").textContent = Array.isArray(records)
      ? (records.length ? `${records.length} images checked` : "No images uploaded")
      : "Image metadata was not checked for this earlier lecture.";
    document.getElementById("image-metadata-table").hidden = !Array.isArray(records) || !records.length;
    const corrections = new Map((session.image_clock_corrections || []).map((record) => [record.image_id, record]));
    for (const image of Array.isArray(records) ? records : []) {
      const row = document.createElement("tr");
      const time = image.capture_time || "Manual timing required";
      const correction = corrections.get(image.image_id);
      const adjusted = correction && correction.adjusted_capture_time;
      const warnings = [...(image.warnings || []), ...(correction ? correction.warnings || [] : [])];
      const values = [image.original_filename || image.filename, time,
        adjusted || "Unavailable", image.capture_time_source || "None", warnings.join(" ") || "OK"];
      for (const value of values) {
        const cell = document.createElement("td");
        cell.textContent = value;
        row.appendChild(cell);
      }
      body.appendChild(row);
    }
  }

  function showVisualTimeline(session) {
    const timeline = session.visual_timeline;
    const rows = timeline && Array.isArray(timeline.visuals) ? timeline.visuals : [];
    const body = document.getElementById("visual-timeline-rows");
    body.replaceChildren();
    document.getElementById("visual-timeline-table").hidden = !rows.length;
    document.getElementById("visual-timeline-status").textContent = rows.length
      ? `${timeline.aligned_count} aligned · ${rows.length - timeline.aligned_count} need attention · Aligned rows sorted by global audio time`
      : "No image timestamps available.";
    for (const visual of rows) {
      const row = document.createElement("tr");
      for (const value of [visual.filename, visual.adjusted_capture_time || visual.raw_capture_time || "Unavailable",
        visual.global_time || "Unavailable", [visual.status, ...(visual.warnings || [])].join(" · ")]) {
        const cell = document.createElement("td");
        cell.textContent = value;
        row.appendChild(cell);
      }
      body.appendChild(row);
    }
  }

  function showVisualParts(session) {
    const mapping = session.visual_part_mapping;
    const rows = mapping && Array.isArray(mapping.visuals) ? mapping.visuals : [];
    const body = document.getElementById("visual-parts-rows");
    body.replaceChildren();
    document.getElementById("visual-parts-table").hidden = !rows.length;
    document.getElementById("visual-parts-status").textContent = !mapping
      ? "Part mapping unavailable."
      : mapping.status === "ready" ? `${mapping.mapped_count} images mapped to exported parts`
        : mapping.error || "Export the current audio parts to map images.";
    for (const visual of rows) {
      const row = document.createElement("tr");
      const local = (visual.included_in_parts || []).map((part) =>
        `Part ${part.part_index}: ${part.local_time}${part.is_primary ? " (primary)" : " (overlap context)"}`).join(" · ");
      for (const value of [visual.filename, visual.global_time || "Unavailable",
        visual.primary_part_index == null ? "Unassigned" : String(visual.primary_part_index), local || "Unavailable",
        [visual.status, ...(visual.notes || []), ...(visual.warnings || [])].join(" · ")]) {
        const cell = document.createElement("td");
        cell.textContent = value;
        row.appendChild(cell);
      }
      body.appendChild(row);
    }
  }

  function showStartTime(session) {
    const state = session.audio_start_time || {};
    const local = state.local_datetime;
    startClock.value = local ? local.slice(11, 19) : "";
    startOtherDate.checked = state.date_source === "user_selected_date";
    startDate.value = local ? local.slice(0, 10) : session.lecture_date;
    startDate.hidden = !startOtherDate.checked;
    startDate.disabled = !startOtherDate.checked;
    startDate.required = startOtherDate.checked;
    startOffset.value = state.timezone_offset || "";
    document.getElementById("audio-start-date-help").textContent = `Uses lecture date ${session.lecture_date} unless you choose another date.`;
    startStatus.textContent = `${state.status || "unknown"}${local ? ` · ${state.aware_datetime || local} · ${state.timezone_known ? "UTC offset known" : "Timezone unknown"}` : " · Recording start not confirmed"}`;
    const candidates = state.metadata_candidates || [];
    document.getElementById("audio-start-candidate").textContent = candidates.length
      ? `Candidate from media metadata (as recorded): ${candidates.map((candidate) => `${candidate.raw_value} (${candidate.source}${candidate.status === "invalid" ? ", invalid timestamp" : ""})`).join("; ")}. Creation time may differ from recording start; confirm manually.`
      : "No start-time candidate from media metadata.";
  }

  function showClockOffset(session) {
    const seconds = session.visual_clock_offset_seconds || 0;
    clockOffset.value = String(seconds);
    clockStatus.textContent = `${seconds >= 0 ? "+" : ""}${seconds} seconds · ${session.clock_offset_source || "default_zero"}`;
  }

  clockForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    if (uploading || !lastLecture || !clockForm.reportValidity()) return;
    const seconds = Number(clockOffset.value);
    if (!Number.isInteger(seconds)) {
      clockStatus.textContent = "Enter a whole number of seconds.";
      return;
    }
    const lectureId = lastLecture;
    const normalizeWasDisabled = normalizeButton.disabled;
    normalizeButton.disabled = true;
    setBusy(true);
    clockStatus.textContent = "Saving clock correction…";
    try {
      const response = await fetch(`/api/lectures/${encodeURIComponent(lectureId)}/visual-clock-offset`, {
        method: "PATCH", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ visual_clock_offset_seconds: seconds }),
      });
      const session = await response.json();
      if (!response.ok) throw new Error(typeof session.detail === "string" ? session.detail : "Invalid clock correction. Enter integer seconds.");
      showClockOffset(session);
      showImages(session);
      showVisualTimeline(session);
      showVisualParts(session);
    } catch (failure) {
      clockStatus.textContent = failure.message || "Clock correction could not be saved. Check lecture status before retrying.";
    } finally {
      setBusy(false);
      normalizeButton.disabled = normalizeWasDisabled;
    }
  });

  startOtherDate.addEventListener("change", () => {
    startDate.hidden = !startOtherDate.checked;
    startDate.disabled = !startOtherDate.checked;
    startDate.required = startOtherDate.checked;
    if (!startOtherDate.checked) startDate.value = lastLectureDate;
  });

  async function saveStartTime(clear) {
    if (uploading || !lastLecture) return;
    if (!clear && !startForm.reportValidity()) return;
    const payload = clear ? { time: null } : {
      time: startClock.value,
      date: startOtherDate.checked ? startDate.value : null,
      timezone_offset: startOffset.value.trim() || null,
    };
    const lectureId = lastLecture;
    const normalizeWasDisabled = normalizeButton.disabled;
    normalizeButton.disabled = true;
    setBusy(true);
    startStatus.textContent = "Saving recording start…";
    try {
      const response = await fetch(`/api/lectures/${encodeURIComponent(lectureId)}/audio-start-time`, {
        method: "PATCH", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload),
      });
      const session = await response.json();
      if (!response.ok) throw new Error(typeof session.detail === "string" ? session.detail : "Invalid recording start. Check the time, date, and UTC offset.");
      showStartTime(session);
      showVisualTimeline(session);
      showVisualParts(session);
    } catch (failure) {
      startStatus.textContent = failure.message || "Recording start could not be saved. Check lecture status before retrying.";
    } finally {
      setBusy(false);
      normalizeButton.disabled = normalizeWasDisabled;
    }
  }

  startForm.addEventListener("submit", (event) => {
    event.preventDefault();
    saveStartTime(false);
  });
  document.getElementById("audio-start-clear").addEventListener("click", () => saveStartTime(true));

  audio.addEventListener("change", selections);
  photos.addEventListener("change", selections);
  course.addEventListener("input", () => course.setCustomValidity(""));

  function showProcessing(session) {
    const processing = session.audio_processing;
    canPlan = Boolean(processing && processing.success);
    planButton.disabled = uploading || !canPlan;
    processedDownload.hidden = true;
    if (!processing) {
      processingMessage.textContent = "Not requested";
    } else if (processing.success && processing.status === "not_needed") {
      processingMessage.textContent = "Normalization skipped · Original unchanged · No gain or re-encoding";
      if (processing.warnings && processing.warnings.length) processingMessage.textContent += " · Check status for warnings";
      processedDownload.href = `/api/lectures/${encodeURIComponent(session.lecture_id)}/processed-audio`;
      processedDownload.textContent = "Download original audio →";
      processedDownload.hidden = false;
    } else if (processing.success) {
      const before = Number(processing.input_duration_seconds).toFixed(2);
      const after = Number(processing.output_duration_seconds).toFixed(2);
      const gain = Number(processing.parameters.gain_filter.gain_db).toFixed(2);
      processingMessage.textContent = `Processed successfully · Low-level boost +${gain} dB · ${before}s → ${after}s`;
      if (processing.warnings && processing.warnings.length) processingMessage.textContent += " · Check status for warnings";
      processedDownload.href = `/api/lectures/${encodeURIComponent(session.lecture_id)}/processed-audio`;
      processedDownload.hidden = false;
      processedDownload.textContent = "Download processed audio →";
    } else {
      processingMessage.textContent = processing.error || "Processing is in progress.";
      if (processing.duration_integrity && !processing.duration_integrity.passed) {
        processingMessage.textContent += " Timing mismatch: output was not accepted.";
      }
    }
  }

  function timelineTime(seconds) {
    const milliseconds = Math.round(seconds * 1000);
    const hours = Math.floor(milliseconds / 3600000);
    const minutes = Math.floor(milliseconds / 60000) % 60;
    const remainder = (milliseconds % 60000) / 1000;
    return `${String(hours).padStart(2, "0")}:${String(minutes).padStart(2, "0")}:${remainder.toFixed(3).padStart(6, "0")}`;
  }

  function showSegmentation(session) {
    const analysis = session.audio_segmentation;
    const preview = document.getElementById("segmentation-preview");
    const segments = document.getElementById("segment-list");
    const boundaries = document.getElementById("boundary-list");
    canExport = Boolean(analysis && analysis.success && analysis.plan && analysis.source
      && canPlan && analysis.source.processing_run_id === session.audio_processing.run_id);
    exportButton.disabled = uploading || !canExport;
    preview.hidden = true;
    segments.replaceChildren();
    boundaries.replaceChildren();
    if (!analysis) {
      segmentationMessage.textContent = "Not requested";
      return;
    }
    if (!analysis.success || !analysis.plan) {
      segmentationMessage.textContent = analysis.error || "Quiet analysis is in progress.";
      return;
    }
    const plan = analysis.plan;
    const currentRun = session.audio_processing && session.audio_processing.run_id;
    const stale = !canPlan || !analysis.source || analysis.source.processing_run_id !== currentRun;
    segmentationMessage.textContent = `${plan.segments.length} planned segments · ${analysis.quiet_regions.length} quiet regions · ${timelineTime(plan.timeline_end_seconds)} total${stale ? " · Earlier audio processing run; plan again for current audio" : ""}`;
    for (const segment of plan.segments) {
      const item = document.createElement("li");
      item.textContent = `${timelineTime(segment.global_start_seconds)} → ${timelineTime(segment.global_end_seconds)} (${timelineTime(segment.duration_seconds)})`;
      segments.append(item);
    }
    for (const boundary of plan.boundaries) {
      const item = document.createElement("li");
      const quiet = boundary.quiet_interval;
      item.textContent = `${timelineTime(boundary.global_timestamp_seconds)} · ${quiet ? `Quiet region ${timelineTime(quiet.start_seconds)}–${timelineTime(quiet.end_seconds)}` : "Target fallback: no suitable quiet region in the search window"} · ${boundary.distance_from_ideal_seconds.toFixed(3)}s from target`;
      boundaries.append(item);
    }
    if (!plan.boundaries.length) {
      const item = document.createElement("li");
      item.textContent = "No internal boundaries needed; the recording is at or below target duration.";
      boundaries.append(item);
    }
    preview.hidden = false;
  }

  function showExports(session) {
    const exports = session.audio_exports;
    const results = document.getElementById("export-results");
    const list = document.getElementById("audio-part-list");
    results.hidden = true;
    list.replaceChildren();
    if (!exports) {
      exportStatus.textContent = "Not exported";
      return;
    }
    if (!exports.success || !Array.isArray(exports.parts) || !/^[0-9a-f]{32}$/.test(exports.run_id)) {
      exportStatus.textContent = exports.error || "Audio parts are being exported.";
      return;
    }
    const stale = !session.audio_segmentation || !canExport
      || exports.plan_run_id !== session.audio_segmentation.run_id;
    exportStatus.textContent = `${timelineTime(exports.total_duration_seconds)} total · ${exports.parts.length} parts · Up to ${exports.overlap_seconds}s overlap${stale ? " · Earlier plan; export again for the current plan" : ""}`;
    for (const part of exports.parts) {
      if (!part.success || !Number.isInteger(part.part_index) || part.part_index < 1) continue;
      const item = document.createElement("li");
      const details = document.createElement("p");
      details.textContent = `${part.global_start_human} → ${part.global_end_human} · ${timelineTime(part.duration_seconds)} · ${fileSize(part.size_bytes)}`;
      const link = document.createElement("a");
      link.className = "status-link";
      link.textContent = `Download part ${part.part_index} →`;
      link.href = `/api/lectures/${encodeURIComponent(session.lecture_id)}/audio-parts/${encodeURIComponent(exports.run_id)}/${part.part_index}`;
      item.append(details, link);
      list.append(item);
    }
    results.hidden = false;
  }

  exportButton.addEventListener("click", async () => {
    if (uploading || !lastLecture || !canExport) return;
    normalizeButton.disabled = true;
    setBusy(true);
    exportStatus.textContent = "Exporting and verifying audio parts… This may take several minutes.";
    document.getElementById("export-results").hidden = true;
    try {
      const response = await fetch(`/api/lectures/${encodeURIComponent(lastLecture)}/export-parts`, { method: "POST" });
      const session = await response.json();
      if (!response.ok) throw new Error(typeof session.detail === "string" ? session.detail : "Export request failed.");
      showExports(session);
      showVisualParts(session);
    } catch (failure) {
      exportStatus.textContent = `${failure.message || "Connection lost."} Check lecture status before retrying. Source audio retained.`;
    } finally {
      setBusy(false);
      normalizeButton.disabled = false;
    }
  });

  planButton.addEventListener("click", async () => {
    if (uploading || !lastLecture || !canPlan) return;
    normalizeButton.disabled = true;
    setBusy(true);
    segmentationMessage.textContent = "Analyzing quiet regions… This may take several minutes.";
    try {
      const response = await fetch(`/api/lectures/${encodeURIComponent(lastLecture)}/plan-segments`, { method: "POST" });
      const session = await response.json();
      if (!response.ok) throw new Error(typeof session.detail === "string" ? session.detail : "Planning request failed.");
      showSegmentation(session);
      showExports(session);
      showVisualParts(session);
    } catch (failure) {
      segmentationMessage.textContent = `${failure.message || "Connection lost."} Check lecture status before retrying. Audio retained.`;
    } finally {
      setBusy(false);
      normalizeButton.disabled = false;
    }
  });

  normalizeButton.addEventListener("click", async () => {
    if (uploading || !lastLecture) return;
    const lectureId = lastLecture;
    normalizeButton.disabled = true;
    setBusy(true);
    processingMessage.textContent = "Measuring and processing audio… This may take several minutes.";
    try {
      const response = await fetch(`/api/lectures/${encodeURIComponent(lectureId)}/normalize`, { method: "POST" });
      const session = await response.json();
      if (!response.ok) throw new Error(typeof session.detail === "string" ? session.detail : "Processing request failed.");
      showProcessing(session);
      showSegmentation(session);
      showExports(session);
      showVisualParts(session);
    } catch (failure) {
      processingMessage.textContent = `${failure.message || "Connection lost."} Check lecture status before retrying. Originals retained.`;
    } finally {
      setBusy(false);
      normalizeButton.disabled = false;
    }
  });

  const pendingKey = "recora-pending-upload-v1";
  let pendingUpload = null;
  try { pendingUpload = JSON.parse(localStorage.getItem(pendingKey)); } catch { /* Storage may be unavailable. */ }

  function rememberPending(value) {
    pendingUpload = value;
    try {
      if (value) localStorage.setItem(pendingKey, JSON.stringify(value));
      else localStorage.removeItem(pendingKey);
    } catch { /* An active page can still retry without browser storage. */ }
  }

  async function jsonRequest(url, options = {}) {
    const response = await fetch(url, { cache: "no-store", ...options });
    let body;
    try { body = await response.json(); } catch { body = null; }
    if (!response.ok) {
      const failure = new Error(body && typeof body.detail === "string" ? body.detail.slice(0, 220)
        : response.status === 413 ? "The network rejected this request as too large. Check the zone upload limit."
          : `Request failed (${response.status}). Check the connection and retry.`);
      failure.status = response.status;
      throw failure;
    }
    return body;
  }

  function sendChunk(uploadId, index, file, start, end, digest, completed, total) {
    return new Promise((resolve, reject) => {
      const request = new XMLHttpRequest();
      request.open("PUT", `/api/uploads/${uploadId}/files/${index}`);
      request.setRequestHeader("Content-Type", "application/octet-stream");
      request.setRequestHeader("Content-Range", `bytes ${start}-${end - 1}/${file.size}`);
      request.setRequestHeader("X-Chunk-SHA256", digest);
      request.upload.addEventListener("progress", (event) => {
        if (event.lengthComputable) {
          progressBar.value = Math.min(100, Math.round((completed + event.loaded) / total * 100));
          progressMessage.textContent = `Uploading… ${progressBar.value}%`;
        }
      });
      request.addEventListener("load", () => {
        if (request.status === 200) resolve();
        else {
          let body;
          try { body = JSON.parse(request.responseText); } catch { body = null; }
          reject(new Error(body && typeof body.detail === "string" ? body.detail
            : request.status === 413 ? "The network rejected a chunk as too large. Check the zone upload limit."
              : `Chunk request failed (${request.status}).`));
        }
      });
      request.addEventListener("error", () => reject(new Error("Connection lost during a chunk.")));
      request.addEventListener("abort", () => reject(new Error("Chunk upload was interrupted.")));
      request.send(file.slice(start, end));
    });
  }

  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    if (uploading) return;
    course.setCustomValidity(course.value.trim() ? "" : "Enter a course name.");
    if (!form.reportValidity()) return;
    if (audio.files.length !== 1 || audio.files[0].size === 0) {
      showError("Choose one audio file that is not empty.");
      return;
    }

    const files = [audio.files[0], ...photos.files];
    const fingerprint = JSON.stringify({ course: course.value.trim(), date: date.value,
      files: files.map(file => [file.name, file.size, file.type]) });
    const total = files.reduce((sum, file) => sum + file.size, 0);
    if (files.some(file => !file.size)) {
      showError("Selected files must not be empty.");
      return;
    }
    error.hidden = true;
    success.hidden = true;
    progress.hidden = false;
    progressBar.value = 0;
    progressMessage.textContent = "Preparing upload…";
    setBusy(true);
    try {
      let state;
      if (pendingUpload && pendingUpload.fingerprint === fingerprint) {
        try { state = await jsonRequest(`/api/uploads/${pendingUpload.uploadId}`); }
        catch (failure) {
          if (failure.status !== 404) throw failure;
          rememberPending(null);
        }
      }
      if (!state) {
        state = await jsonRequest("/api/uploads", { method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ course_name: course.value.trim(), lecture_date: date.value,
            files: files.map(file => ({ filename: file.name, content_type: file.type || "application/octet-stream",
              size_bytes: file.size })) }) });
        rememberPending({ uploadId: state.upload_id, fingerprint });
      }
      if (state.status !== "finalized") {
        if (!Array.isArray(state.files) || state.files.length !== files.length) throw new Error("Upload session metadata is invalid.");
        for (let index = 0; index < files.length; index++) {
          if (state.files[index].offset > 0) {
            const first = await files[index].slice(0, Math.min(state.chunk_bytes, files[index].size)).arrayBuffer();
            const firstHash = [...new Uint8Array(await crypto.subtle.digest("SHA-256", first))]
              .map(value => value.toString(16).padStart(2, "0")).join("");
            if (firstHash !== state.files[index].first_chunk_sha256) {
              throw new Error(`Selected ${files[index].name} differs from the saved upload. Choose the original file.`);
            }
          }
          while (state.files[index].offset < files[index].size) {
            const start = state.files[index].offset;
            const end = Math.min(start + state.chunk_bytes, files[index].size);
            const bytes = await files[index].slice(start, end).arrayBuffer();
            const hash = [...new Uint8Array(await crypto.subtle.digest("SHA-256", bytes))]
              .map(value => value.toString(16).padStart(2, "0")).join("");
            let failure;
            for (let attempt = 0; attempt < 3; attempt++) {
              const completed = files.slice(0, index).reduce((sum, file) => sum + file.size, 0) + start;
              progressMessage.textContent = `Uploading… ${Math.round(completed / total * 100)}%`;
              try {
                await sendChunk(state.upload_id, index, files[index], start, end, hash, completed, total);
                failure = null;
                break;
              } catch (caught) {
                failure = caught;
                state = await jsonRequest(`/api/uploads/${state.upload_id}`);
                if (state.status === "finalized" || state.files[index].offset >= end) { failure = null; break; }
                if (state.files[index].offset !== start) break;
              }
            }
            if (failure) throw failure;
            if (state.status === "finalized") break;
            state = await jsonRequest(`/api/uploads/${state.upload_id}`);
          }
        }
      }
      progressBar.value = 100;
      progressMessage.textContent = "Upload complete. Saving lecture…";
      await new Promise(resolve => setTimeout(resolve, 250));
      progressMessage.textContent = "Processing: checking audio and image metadata…";
      let session;
      if (state.status === "finalized") {
        session = await jsonRequest(`/api/lectures/${state.lecture_id}`);
      } else {
        try {
          session = await jsonRequest(`/api/uploads/${state.upload_id}/finalize`, { method: "POST" });
        } catch (failure) {
          let current;
          try { current = await jsonRequest(`/api/uploads/${state.upload_id}`); } catch { /* Keep original failure. */ }
          if (!current || current.status !== "finalized") throw failure;
          session = await jsonRequest(`/api/lectures/${current.lecture_id}`);
        }
      }
      rememberPending(null);
      progress.hidden = true;
      showSuccess(session);
    } catch (failure) {
      progressMessage.textContent = "Failed. Select the same files and submit to resume.";
      showError(failure.message || "Upload failed. Select the same files and try again.");
    } finally {
      setBusy(false);
    }
  });

  date.value = localToday();
  if (pendingUpload && typeof pendingUpload.fingerprint === "string") {
    try {
      const previous = JSON.parse(pendingUpload.fingerprint);
      if (typeof previous.course === "string" && typeof previous.date === "string") {
        course.value = previous.course;
        date.value = previous.date;
      }
    } catch { /* Ignore damaged browser storage. */ }
  }
  selections();
  fields.disabled = false;
  if (pendingUpload && /^[0-9a-f]{32}$/.test(pendingUpload.uploadId || "")) {
    progress.hidden = false;
    progressBar.removeAttribute("value");
    progressMessage.textContent = "Incomplete upload saved. Select the same audio and photos, then submit to resume.";
  }
  const lectureId = new URLSearchParams(window.location.search).get("lecture");
  if (lectureId && /^[0-9a-f]{32}$/.test(lectureId)) {
    setBusy(true);
    fetch(`/api/lectures/${encodeURIComponent(lectureId)}`)
      .then(async (response) => {
        const session = await response.json();
        if (!response.ok) throw new Error("Lecture status could not be loaded.");
        showSuccess(session);
      })
      .catch((failure) => showError(failure.message || "Lecture status could not be loaded."))
      .finally(() => setBusy(false));
  }
})();
