"""Liczy mutation score z wyników mutmut (mutants/**/*.meta) i kończy błędem poniżej progu.

Użycie: python3 scripts/mutation_score.py [--min 60] [--report mutation-report.txt]
"""

import argparse
import json
import sys
from pathlib import Path

NO_TESTS = 33  # kod wyjścia mutmut: mutant bez pokrywających go testów


def collect(root: Path) -> dict[str, int | None]:
    results: dict[str, int | None] = {}
    for meta in sorted(root.rglob("*.meta")):
        data = json.loads(meta.read_text(encoding="utf-8"))
        results.update(data.get("exit_code_by_key", {}))
    return results


def score(results: dict[str, int | None]) -> tuple[int, int]:
    """Zwraca (zabite, wszystkie). Przeżyłe, bez testów i niesprawdzone nie są zabite."""
    killed = sum(1 for code in results.values() if code not in (None, 0, NO_TESTS))
    return killed, len(results)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--min", type=float, default=60.0, dest="minimum")
    parser.add_argument("--root", type=Path, default=Path("mutants"))
    parser.add_argument("--report", type=Path, default=Path("mutation-report.txt"))
    args = parser.parse_args()

    results = collect(args.root)
    killed, total = score(results)
    if total == 0:
        print("Brak wyników mutmut - czy `mutmut run` się wykonał?", file=sys.stderr)
        return 2

    pct = 100 * killed / total
    lines = [f"Mutation score: {pct:.1f}% ({killed}/{total} zabitych, próg {args.minimum:.0f}%)"]
    lines += [f"  PRZEŻYŁ: {key}" for key, code in sorted(results.items()) if code == 0]
    report = "\n".join(lines)
    print(report)
    args.report.write_text(report + "\n", encoding="utf-8")
    return 0 if pct >= args.minimum else 1


if __name__ == "__main__":
    sys.exit(main())
