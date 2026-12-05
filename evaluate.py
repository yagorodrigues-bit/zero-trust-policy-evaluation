"""Compare two OPA policies against independently labeled synthetic cases."""

import argparse
import csv
import json
import math
from pathlib import Path
import statistics
import subprocess

ROOT = Path(__file__).resolve().parent
POLICIES = ("baseline", "adaptive")
INPUT_FIELDS = ("role", "resource", "device_status")
RESULT_FIELDS = ("scenario", "policy", "trial", "expected_allow", "actual_allow", "eval_ns")


def evaluate(opa, policy, policy_input):
    command = [
        opa, "eval", "--format=json", "--metrics", "--stdin-input",
        "--data", str(ROOT / "policies"), f"data.evaluation.{policy}.allow",
    ]
    process = subprocess.run(
        command, input=json.dumps(policy_input), capture_output=True, text=True, timeout=30,
    )
    if process.returncode:
        raise ValueError(process.stderr.strip() or process.stdout.strip())
    response = json.loads(process.stdout)
    decision = response["result"][0]["expressions"][0]["value"]
    if type(decision) is not bool:
        raise ValueError(f"{policy} did not return a boolean decision")
    return decision, response["metrics"]["timer_rego_query_eval_ns"]


def run(opa, repeats):
    with (ROOT / "data/scenarios.csv").open(encoding="utf-8", newline="") as source:
        scenarios = list(csv.DictReader(source))

    rows = []
    for scenario in scenarios:
        policy_input = {field: scenario[field] for field in INPUT_FIELDS if scenario[field]}
        expected = {"true": True, "false": False}[scenario["expected_allow"]]
        for trial in range(1, repeats + 1):
            order = POLICIES if trial % 2 else reversed(POLICIES)
            for policy in order:
                decision, duration = evaluate(opa, policy, policy_input)
                rows.append(dict(zip(RESULT_FIELDS, (
                    scenario["id"], policy, trial, expected, decision, duration,
                ))))
    return rows


def summarize(rows):
    print(f"{'policy':<10} {'false allows':>12} {'false denies':>12} {'median µs':>10} {'p95 µs':>10}")
    for policy in POLICIES:
        samples = [row for row in rows if row["policy"] == policy]
        decisions = [row for row in samples if row["trial"] == 1]
        false_allows = sum(row["actual_allow"] and not row["expected_allow"] for row in decisions)
        false_denies = sum(not row["actual_allow"] and row["expected_allow"] for row in decisions)
        durations = sorted(row["eval_ns"] / 1000 for row in samples)
        p95 = durations[math.ceil(0.95 * len(durations)) - 1]
        print(f"{policy:<10} {false_allows:>12} {false_denies:>12} "
              f"{statistics.median(durations):>10.2f} {p95:>10.2f}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--opa", default="opa", help="Path to the OPA v1 executable")
    parser.add_argument("--repeats", type=int, default=10, help="Trials per scenario and policy")
    parser.add_argument("--output", type=Path, default=ROOT / "results/decisions.csv")
    args = parser.parse_args()
    if args.repeats < 1:
        parser.error("--repeats must be at least 1")
    try:
        rows = run(args.opa, args.repeats)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with args.output.open("w", encoding="utf-8", newline="") as target:
            writer = csv.DictWriter(target, fieldnames=RESULT_FIELDS)
            writer.writeheader()
            writer.writerows(rows)
    except (OSError, ValueError, KeyError, IndexError, subprocess.TimeoutExpired) as error:
        parser.exit(1, f"Evaluation failed: {error}\n")
    summarize(rows)
    print(f"Saved {len(rows)} evaluations to {args.output}")


if __name__ == "__main__":
    main()
