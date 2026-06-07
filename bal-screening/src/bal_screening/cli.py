"""Command-line entry point.

stdout is reserved for the JSON result; all diagnostics go to stderr via ``logging``.
``--debug`` raises the log level to DEBUG (the old raw-SVTM stderr dumps).
"""

from __future__ import annotations

import argparse
import json
import logging
import sys

from .domain.bal_rules import lookup_bal
from .domain.crosswalk import classify_formation
from .enums import As3959VegetationClass, BalRating
from .rules import BAL_ORDER
from .service import BalAssessmentService

_DEFAULT_ADDRESS = "12 Smith Street, Grafton NSW, Australia"


def _configure_logging(debug: bool) -> None:
    """Send logs to stderr so stdout stays pure JSON; DEBUG only when requested."""
    logging.basicConfig(
        level=logging.DEBUG if debug else logging.WARNING,
        stream=sys.stderr,
        format="%(levelname)s %(name)s: %(message)s",
    )


def _selftest() -> None:
    """Offline sanity checks (the original ``--selftest``); pytest covers these too."""
    veg = As3959VegetationClass
    assert classify_formation("Dry sclerophyll forests (Shrubby subformation)") is veg.FOREST
    assert classify_formation("Grasslands") is veg.GRASSLAND
    assert classify_formation("Rainforests") is veg.RAINFOREST
    assert classify_formation("Not classified") is veg.EXCLUDED
    assert classify_formation(None) is veg.EXCLUDED
    forest = veg.FOREST
    grass = veg.GRASSLAND
    # forest within 100 m is never BAL-LOW:
    assert lookup_bal(forest, 7, 0) is BalRating.FZ
    assert lookup_bal(forest, 75, 0) is BalRating.BAL_12_5
    assert lookup_bal(forest, 100, 0) is BalRating.BAL_12_5
    # grassland fades to LOW past 50 m:
    assert lookup_bal(grass, 30, 0) is BalRating.BAL_12_5
    assert lookup_bal(grass, 80, 0) is BalRating.LOW
    # slope only bites at >=5 deg:
    assert lookup_bal(forest, 30, 1) is lookup_bal(forest, 30, 0)
    assert BAL_ORDER.index(lookup_bal(forest, 30, 12).value) > BAL_ORDER.index(
        lookup_bal(forest, 30, 0).value
    )
    print("self-test OK")


def main() -> None:
    """Parse args and print the assessment JSON (or run the offline self-test)."""
    ap = argparse.ArgumentParser(prog="bal", description="Indicative NSW BAL screening.")
    ap.add_argument("address", nargs="?", default=_DEFAULT_ADDRESS)
    ap.add_argument("--debug", action="store_true", help="verbose diagnostics to stderr")
    ap.add_argument("--selftest", action="store_true", help="run offline self-test and exit")
    args = ap.parse_args()

    _configure_logging(args.debug)

    if args.selftest:
        _selftest()
        return

    service = BalAssessmentService()
    result = service.assess(args.address, debug=args.debug)
    print(json.dumps(result.to_dict(), indent=2))


if __name__ == "__main__":
    main()
