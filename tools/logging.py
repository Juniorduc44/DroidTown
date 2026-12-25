"""Session-based logger for DroidTown local AI tuning runs.

Console output + timestamped per-session log file under tools/logs/.
Designed to run entirely locally (no network, no external deps).
"""

from __future__ import annotations

import os
import sys
import threading
from datetime import datetime
from pathlib import Path
from typing import Optional

LOG_LEVELS = {"DEBUG": 10, "INFO": 20, "WARN": 30, "ERROR": 40, "NONE": 50}

_LOCK = threading.Lock()


def _default_log_dir() -> Path:
    """Resolve the tools/logs directory relative to this file."""
    return Path(__file__).resolve().parent / "logs"


class SessionLogger:
    """Timestamped, level-filtered logger writing to a session log file
    and (optionally) stdout. Safe to use from multiple threads."""

    def __init__(
        self,
        session_name: str = "session",
        level: str = "INFO",
        console: bool = True,
        log_dir: Optional[str | Path] = None,
    ) -> None:
        self.session_name = session_name
        self.console = console
        self.level = LOG_LEVELS.get(level.upper(), LOG_LEVELS["INFO"])
        self.log_dir = Path(log_dir) if log_dir is not None else _default_log_dir()
        self.log_dir.mkdir(parents=True, exist_ok=True)
        stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        safe_name = "".join(c if c.isalnum() or c in "-_" else "_" for c in session_name)
        self.path = self.log_dir / f"{stamp}-{safe_name}.log"
        self._started = datetime.now()
        self._write("LOGGER", "INFO", f"session started: {self.session_name} -> {self.path}")

    # -- internal ---------------------------------------------------------

    def _write(self, tag: str, level: str, message: str) -> None:
        if LOG_LEVELS.get(level, 0) < self.level:
            return
        line = f"{datetime.now().isoformat(timespec='milliseconds')} [{level}] {tag}: {message}\n"
        with _LOCK:
            with open(self.path, "a", encoding="utf-8") as handle:
                handle.write(line)
            if self.console:
                sys.stdout.write(line)
                sys.stdout.flush()

    # -- public API -------------------------------------------------------

    def debug(self, tag: str, message: str) -> None:
        self._write(tag, "DEBUG", message)

    def info(self, tag: str, message: str) -> None:
        self._write(tag, "INFO", message)

    def warn(self, tag: str, message: str) -> None:
        self._write(tag, "WARN", message)

    def error(self, tag: str, message: str) -> None:
        self._write(tag, "ERROR", message)

    def event(self, tag: str, message: str) -> None:
        """Alias for INFO, used for milestone events (model load, pull, tune, test)."""
        self.info(tag, message)

    def log_run(
        self,
        model: str,
        quantization: str,
        prompt: str,
        response: str,
        params: Optional[dict] = None,
        tokens_in: Optional[int] = None,
        tokens_out: Optional[int] = None,
        duration_s: Optional[float] = None,
    ) -> None:
        """Structured single-inference log entry."""
        self.info("RUN", f"model={model} quant={quantization}")
        if params:
            self.info("RUN", f"params={params}")
        if tokens_in is not None:
            self.info("RUN", f"tokens_in={tokens_in} tokens_out={tokens_out}")
        if duration_s is not None:
            self.info("RUN", f"duration_s={duration_s:.3f}")
        self.info("RUN", f"prompt>>> {prompt}")
        self.info("RUN", f"<<<response {response}")
        self.info("RUN", f"<<<end {model}")

    def close(self) -> None:
        self.info("LOGGER", f"session ended, duration={datetime.now() - self._started}")


# Module-level default logger for quick one-off use
default_logger = SessionLogger("droidtown-tools")

__all__ = ["SessionLogger", "default_logger", "LOG_LEVELS"]
