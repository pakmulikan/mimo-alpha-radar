"""Structured logging configuration."""
from __future__ import annotations
import logging
import sys
from pathlib import Path

_initialized = False


def get_logger(name: str) -> logging.Logger:
    """Get a configured logger instance."""
    global _initialized
    if not _initialized:
        _setup_root_logger()
        _initialized = True
    return logging.getLogger(name)


def _setup_root_logger() -> None:
    """Configure the root logger with structured format."""
    root = logging.getLogger("mimo_alpha_radar")
    root.setLevel(logging.DEBUG)

    formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)-8s | %(name)-25s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    console = logging.StreamHandler(sys.stdout)
    console.setLevel(logging.INFO)
    console.setFormatter(formatter)
    root.addHandler(console)

    log_dir = Path("logs")
    log_dir.mkdir(exist_ok=True)
    file_handler = logging.FileHandler(log_dir / "radar.log")
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(formatter)
    root.addHandler(file_handler)
