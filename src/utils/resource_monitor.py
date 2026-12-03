"""Process RSS, tracemalloc, and execution timing monitor utilities (TASK 06.17)."""

from __future__ import annotations

import os
import time
import tracemalloc
from typing import Any

import psutil


class ResourceMonitor:
    """Track step-level wall-clock durations alongside single-process psutil RSS and tracemalloc heap."""

    def __init__(self, track_tracemalloc: bool = True) -> None:
        self.process = psutil.Process(os.getpid())
        self.track_tracemalloc = track_tracemalloc
        self.peak_rss_mb = self._current_rss_mb()
        self.runtime_records: list[dict[str, Any]] = []
        self.memory_records: list[dict[str, Any]] = []
        self._t0_total = time.perf_counter()

    def _current_rss_mb(self) -> float:
        return self.process.memory_info().rss / (1024 * 1024)

    def start(self) -> None:
        self._t0_total = time.perf_counter()
        if self.track_tracemalloc and not tracemalloc.is_tracing():
            tracemalloc.start()

    def record_stage(self, stage_name: str, duration_sec: float, note: str = "") -> None:
        rss_now = self._current_rss_mb()
        if rss_now > self.peak_rss_mb:
            self.peak_rss_mb = rss_now
        tm_cur_mb, tm_peak_mb = (0.0, 0.0)
        if self.track_tracemalloc and tracemalloc.is_tracing():
            cur_b, peak_b = tracemalloc.get_traced_memory()
            tm_cur_mb = cur_b / (1024 * 1024)
            tm_peak_mb = peak_b / (1024 * 1024)
        self.runtime_records.append(
            {"Stage": stage_name, "Duration_Seconds": round(float(duration_sec), 6), "Notes": note}
        )
        self.memory_records.append(
            {
                "Stage": stage_name,
                "Process_RSS_MB": round(rss_now, 2),
                "Running_Peak_RSS_MB": round(self.peak_rss_mb, 2),
                "Tracemalloc_Current_MB": round(tm_cur_mb, 2),
                "Tracemalloc_Peak_MB": round(tm_peak_mb, 2),
                "Scope_Note": "Single-process Python RSS via psutil (distinct from tracemalloc Python heap)",
            }
        )

    def finish(self) -> dict[str, float]:
        total_sec = round(time.perf_counter() - self._t0_total, 6)
        rss_now = self._current_rss_mb()
        if rss_now > self.peak_rss_mb:
            self.peak_rss_mb = rss_now
        tm_peak_mb = 0.0
        if self.track_tracemalloc and tracemalloc.is_tracing():
            _, peak_b = tracemalloc.get_traced_memory()
            tm_peak_mb = peak_b / (1024 * 1024)
            tracemalloc.stop()
        self.runtime_records.append(
            {"Stage": "TOTAL_BASELINE_PIPELINE", "Duration_Seconds": total_sec, "Notes": "End-to-end wall-clock runtime"}
        )
        return {
            "total_runtime_sec": total_sec,
            "peak_rss_mb": round(self.peak_rss_mb, 2),
            "tracemalloc_peak_mb": round(tm_peak_mb, 2),
        }
