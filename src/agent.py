import json
import os
import datetime as dt

import yaml

from . import connectors
from .mapper import compute_metric
from .exceptions import BadConfig, SourceUnavailable
from .logger import get_logger

log = get_logger("agent")


class DataFetcherAgent:

    def __init__(self, config_path, base_dir=None):
        self.config_path = config_path
        self.base_dir = base_dir or os.path.dirname(os.path.dirname(os.path.abspath(config_path)))
        with open(config_path, encoding="utf-8") as f:
            self.cfg = yaml.safe_load(f)

        if "reports" not in self.cfg or "sources" not in self.cfg:
            raise BadConfig("config must define 'reports' and 'sources'")

        self._cache = {}

    
    def list_reports(self):
        return list(self.cfg["reports"].keys())

    def run_report(self, report_name):
        if report_name not in self.cfg["reports"]:
            raise BadConfig(f"no such report: {report_name}")

        report = self.cfg["reports"][report_name]
        log.info("=== running report: %s ===", report_name)

        needed = report.get("sources") or self._infer_sources(report)
        log.info("required sources: %s", needed)

        loaded, failed = {}, {}
        for s in needed:
            try:
                loaded[s] = self._load(s)
            except SourceUnavailable as e:
                failed[s] = str(e)
                log.error("source %s unavailable: %s", s, e)

        metrics = {}
        skipped = {}
        for name, spec in report["metrics"].items():
            src = spec["source"]
            if src not in loaded:
                skipped[name] = f"source '{src}' unavailable"
                continue
            try:
                metrics[name] = compute_metric(loaded[src], spec)
            except Exception as e:
                log.exception("metric %s failed", name)
                skipped[name] = str(e)

        out = {
            "report": report_name,
            "description": report.get("description", ""),
            "generated_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
            "metrics": metrics,
            "sources_used": list(loaded.keys()),
            "sources_failed": failed,
            "metrics_skipped": skipped,
            "status": "OK" if not failed and not skipped else "PARTIAL",
        }
        log.info("=== done: %s (status=%s) ===", report_name, out["status"])
        return out

    def write_report(self, report_name, out_dir):
        os.makedirs(out_dir, exist_ok=True)
        result = self.run_report(report_name)
        path = os.path.join(out_dir, f"{report_name}.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(result, f, indent=2)
        log.info("wrote %s", path)
        return path, result

   
    def _load(self, source_name):
        if source_name in self._cache:
            return self._cache[source_name]
        if source_name not in self.cfg["sources"]:
            raise BadConfig(f"source not declared: {source_name}")
        conn = connectors.build(self.cfg["sources"][source_name], self.base_dir)
        rows = conn.fetch()
        self._cache[source_name] = rows
        return rows

    @staticmethod
    def _infer_sources(report):
        return sorted({m["source"] for m in report["metrics"].values()})
