import os
import time
import random
from abc import ABC, abstractmethod

from ..exceptions import SourceUnavailable
from ..logger import get_logger

log = get_logger("connector")


class BaseConnector(ABC):
    """
    Common shape for every source. Subclasses just implement _read().
    The retry / failure-injection logic lives here so we don't repeat it.
    """

    FAIL_RATE = float(os.environ.get("FETCHER_FAIL_RATE", "0.0"))  # set to e.g. 0.3 to simulate flaky sources
    MAX_RETRIES = 3
    BACKOFF = 0.4  # seconds between retries

    def __init__(self, cfg, base_dir):
        self.cfg = cfg
        self.base_dir = base_dir
        self.path = os.path.join(base_dir, cfg["path"]) if "path" in cfg else None

    def fetch(self):
        last_err = None
        for attempt in range(1, self.MAX_RETRIES + 1):
            try:
                if random.random() < self.FAIL_RATE:
                    raise ConnectionError("simulated transient failure")
                rows = self._read()
                log.info("fetched %d rows from %s (attempt %d)",
                         len(rows), self.cfg.get("path", self.cfg.get("type")), attempt)
                return rows
            except FileNotFoundError as e:
                # not retryable - file genuinely missing
                log.error("source file missing: %s", e)
                raise SourceUnavailable(str(e)) from e
            except Exception as e:
                last_err = e
                log.warning("attempt %d failed: %s", attempt, e)
                time.sleep(self.BACKOFF * attempt)

        raise SourceUnavailable(f"giving up after {self.MAX_RETRIES} retries: {last_err}")

    @abstractmethod
    def _read(self):
        ...
