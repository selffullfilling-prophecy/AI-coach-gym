#!/usr/bin/env python3
from __future__ import annotations

from run_pushup_eval_tests import main


if __name__ == "__main__":
    raise SystemExit(
        main(
            default_enable_vlm=True,
            include_vlm_flag=False,
            output_stem="pushup_eval_vlm",
            description=(
                "Run push-up analysis against every video in data/tests with the deterministic pipeline "
                "plus VLM rep feedback."
            ),
        )
    )
