"""Deterministic nominal boundary planning. No audio writes or exports."""

import math

from app.config import Settings


def plan_boundaries(duration: float, quiet_regions: list[dict], settings: Settings) -> dict:
    if type(duration) not in (int, float) or not math.isfinite(duration) or duration <= 0:
        raise ValueError("Planning requires a positive finite audio duration.")
    regions = []
    for region in quiet_regions:
        start, end = region["start_seconds"], region["end_seconds"]
        if any(type(value) not in (int, float) or not math.isfinite(value) for value in (start, end)):
            raise ValueError("Quiet intervals must contain finite timestamps.")
        if not 0 <= start < end <= duration:
            raise ValueError("Quiet intervals must remain on the full source timeline.")
        if end - start + 1e-5 >= settings.minimum_quiet_seconds:
            regions.append((start, end))
    boundaries = []
    previous = 0.0
    while duration - previous > settings.target_segment_seconds:
        ideal = previous + settings.target_segment_seconds
        left = previous + settings.segment_window_min_seconds
        right = min(previous + settings.segment_window_max_seconds, duration)
        # Midpoints avoid speech edges. For a long quiet interval whose midpoint
        # lies outside the window, use its intersection with the window instead.
        candidates = []
        for start, end in regions:
            midpoint = (start + end) / 2
            if not left <= midpoint <= right:
                overlap_start, overlap_end = max(left, start), min(right, end)
                if overlap_end - overlap_start + 1e-5 < settings.minimum_quiet_seconds:
                    continue
                midpoint = (overlap_start + overlap_end) / 2
            if midpoint < duration:
                candidates.append((midpoint, start, end))
        if candidates:
            chosen, start, end = min(candidates, key=lambda item: (
                abs(item[0] - ideal), -(item[2] - item[1]), item[0], item[1], item[2]))
            quiet = {"start_seconds": start, "end_seconds": end}
            reason = "quiet_region"
        else:
            chosen, quiet, reason = ideal, None, "fallback_target"
        boundaries.append({
            "boundary_index": len(boundaries) + 1, "global_timestamp_seconds": chosen,
            "reason": reason, "quiet_interval": quiet, "ideal_target_seconds": ideal,
            "distance_from_ideal_seconds": abs(chosen - ideal),
        })
        previous = chosen
    points = [0.0, *(boundary["global_timestamp_seconds"] for boundary in boundaries), duration]
    return {
        "schema_version": 1, "timeline": "original_media_relative_seconds",
        "timeline_start_seconds": 0.0, "timeline_end_seconds": duration,
        "target_segment_seconds": settings.target_segment_seconds,
        "search_window_seconds": {"minimum": settings.segment_window_min_seconds,
                                  "maximum": settings.segment_window_max_seconds},
        "selection_policy": "window_midpoint_nearest_target_then_longest_then_earliest",
        "boundaries": boundaries,
        "segments": [{"segment_index": index, "global_start_seconds": start,
                      "global_end_seconds": end, "duration_seconds": end - start}
                     for index, (start, end) in enumerate(zip(points, points[1:]), 1)],
        "audio_split": False, "silence_removed": False,
    }
