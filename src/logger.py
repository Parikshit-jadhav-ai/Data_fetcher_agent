import logging
import os
import sys
from logging.handlers import RotatingFileHandler

_LOG_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "logs")
os.makedirs(_LOG_DIR, exist_ok=True)

_FMT = "%(asctime)s | %(levelname)-7s | %(name)s | %(message)s"


def get_logger(name="data_fetcher"):
    lg = logging.getLogger(name)
    if lg.handlers:                     # already configured
        return lg

    lg.setLevel(logging.DEBUG)

    sh = logging.StreamHandler(sys.stdout)
    sh.setLevel(logging.INFO)
    sh.setFormatter(logging.Formatter(_FMT))

    fh = RotatingFileHandler(
        os.path.join(_LOG_DIR, "fetcher.log"),
        maxBytes=512_000, backupCount=3,
    )
    fh.setLevel(logging.DEBUG)
    fh.setFormatter(logging.Formatter(_FMT))

    lg.addHandler(sh)
    lg.addHandler(fh)
    return lg
