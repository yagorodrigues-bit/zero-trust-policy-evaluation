# Zero Trust Policy Evaluation

This project compares role-based and device-aware access policies using Open Policy Agent (OPA), Rego, and Python.

**Research question.** How does requiring a managed device for restricted resources affect authorization errors and policy evaluation time?

## Policies

Both policies deny access by default.

| Resource | Baseline policy | Adaptive policy |
| --- | --- | --- |
| Internal | Analyst or admin | Analyst or admin |
| Restricted | Admin | Admin using a managed device |
| Unclassified | Denied | Denied |

## Experimental design

The [12 synthetic scenarios](data/scenarios.csv) specify the expected authorization decision and its rationale. The script sends the user's role, the resource, and the reported device status to OPA. Missing fields are omitted.

Scenarios `S07` and `S08` send identical inputs to OPA but have different expected decisions. In `S07`, an authorized administrator uses a managed device during a telemetry outage. In `S08`, access should be denied because the device's managed status cannot be established. The policy receives no device status in either case, so it makes the same decision for both.

## Results

The experiment ran on macOS ARM64 with OPA 1.23.0 and Python 3.14.0. Ten repetitions per scenario and policy produced [240 evaluations](results/decisions.csv).

| Policy | False allows | False denies | Median evaluation time | P95 evaluation time |
| --- | ---: | ---: | ---: | ---: |
| Baseline | 3 (`S05`, `S06`, `S08`) | 0 | 17.92 µs | 23.58 µs |
| Adaptive | 0 | 1 (`S07`) | 19.25 µs | 25.29 µs |

A **false allow** grants access when the scenario calls for denial. A **false deny** blocks access when the scenario calls for approval. Decisions were consistent across repetitions. Error counts are reported per scenario, and timing statistics use all 120 evaluations per policy.

In this run, the adaptive policy prevented all three false allows while denying one authorized request during the simulated telemetry outage. Its median evaluation time was 1.33 µs higher.

## Reproduce the experiment

Install [OPA](https://www.openpolicyagent.org/docs) 1.x and Python 3.10 or newer. Run these commands from the repository root:

```bash
opa version
opa check --strict policies
python3 evaluate.py --repeats 10 --output results/local-run.csv
```

The script prints a summary and writes the individual decisions and timing measurements to `results/local-run.csv`. This keeps the published `results/decisions.csv` available for comparison.

## Limitations

The scenarios were designed to illustrate specific authorization outcomes. Error counts therefore describe this dataset. Each trial starts a fresh OPA CLI process, and the timing metric covers policy evaluation inside OPA. End-to-end request latency and deployed-system performance are outside the scope of this experiment.
