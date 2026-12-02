"""CLI for the groundedness checker."""
import argparse
import json
from pathlib import Path

from app.checker import check_groundedness


def main():
    parser = argparse.ArgumentParser(
        description="Check whether answer claims are grounded in a reference document."
    )
    parser.add_argument("--reference", required=True, help="Path to reference text file")
    parser.add_argument("--answer", required=True, help="Path to answer text file")
    args = parser.parse_args()

    reference = Path(args.reference).read_text(encoding="utf-8")
    answer = Path(args.answer).read_text(encoding="utf-8")
    print(json.dumps(check_groundedness(reference, answer), indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
