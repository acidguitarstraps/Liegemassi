"""CLI: fetch AdWhispr's verified competitors for the saved (or given) brand."""

import argparse
import asyncio
import json
import os
import sys

from .competitors import find_competitors_workflow


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--brand",
        help="Product page URL or short business description, used only "
        "if no brand is saved on AdWhispr yet.",
    )
    parser.add_argument(
        "--token",
        default=os.environ.get("ADWHISPR_API_TOKEN"),
        help="AdWhispr API token. Defaults to the ADWHISPR_API_TOKEN env var.",
    )
    args = parser.parse_args()

    try:
        result = asyncio.run(find_competitors_workflow(brand=args.brand, token=args.token))
    except (ValueError, RuntimeError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        raise SystemExit(1)

    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
