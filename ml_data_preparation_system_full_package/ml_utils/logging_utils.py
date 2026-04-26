"""Logging helpers for transformation audit trails."""

from __future__ import annotations

import json
import logging
from datetime import datetime
from typing import Dict, Any, List

class DataPrepLogger:
    """Track transformations and data-quality actions during preparation.

    The logger writes to stdout and stores structured in-memory history
    for reproducibility and downstream reporting.
    """
    
    def __init__(self, name: str = "DataPrepLogger") -> None:
        """Initialize logger and in-memory history store.

        Args:
            name: Logger channel name.
        """
        self.logger = logging.getLogger(name)
        if not self.logger.handlers:
            self.logger.setLevel(logging.INFO)
            handler = logging.StreamHandler()
            formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
            handler.setFormatter(formatter)
            self.logger.addHandler(handler)
            
        self.history: List[Dict[str, Any]] = []
        self._start_time = datetime.now()

    def _record(self, action_type: str, details: Dict[str, Any]) -> None:
        """Store an internal history entry.

        Args:
            action_type: Event type name.
            details: Structured details for the event.
        """
        entry = {
            "timestamp": datetime.now().isoformat(),
            "action": action_type,
            "details": details
        }
        self.history.append(entry)

    def log_rows_dropped(self, reason: str, count: int, total_before: int) -> None:
        """Log dropped-row count with reason.

        Args:
            reason: Business/technical reason for dropping rows.
            count: Number of rows dropped.
            total_before: Total rows before dropping.
        """
        self.logger.info(f"Dropped {count} rows ({reason}). Rows remaining: {total_before - count}")
        self._record("rows_dropped", {"reason": reason, "count": count, "total_before": total_before})

    def log_columns_dropped(self, columns: List[str], reason: str) -> None:
        """Log dropped columns with reason.

        Args:
            columns: List of removed columns.
            reason: Reason for removal.
        """
        self.logger.info(f"Dropped columns {columns} ({reason}).")
        self._record("columns_dropped", {"columns": columns, "reason": reason})

    def log_imputation(self, column: str, method: str, fill_value: Any = None) -> None:
        """Log imputation details for a single column.

        Args:
            column: Column name that was imputed.
            method: Imputation method used.
            fill_value: Optional filled value/details.
        """
        msg = f"Imputed '{column}' using '{method}'"
        if fill_value is not None:
             msg += f" (value: {fill_value})"
        self.logger.info(msg)
        self._record("imputation", {"column": column, "method": method, "fill_value": str(fill_value)})

    def log_transformation(self, column: str, method: str, description: str = "") -> None:
        """Log a generic transformation event.

        Args:
            column: Column name or logical scope (for example ``Multiple``).
            method: Transformation method label.
            description: Optional details.
        """
        self.logger.info(f"Transformed '{column}' using '{method}'. {description}")
        self._record("transformation", {"column": column, "method": method, "description": description})

    def reset(self) -> None:
        """Clear logger history for a fresh pipeline run."""
        self.history = []
        self._start_time = datetime.now()

    def get_history(self) -> List[Dict[str, Any]]:
        """Return a copy of recorded transformation history."""
        return list(self.history)

    def get_summary_report(self) -> str:
        """Return a formatted JSON summary of logger history."""
        return json.dumps({
            "start_time": self._start_time.isoformat(),
            "end_time": datetime.now().isoformat(),
            "total_actions": len(self.history),
            "history": self.history
        }, indent=4)

# Global default logger instance for convenience
prep_logger = DataPrepLogger()
