# Zero Trust Policy Evaluation

**Research question.** How does device context affect authorization errors and decision time compared with role-based access control in a synthetic environment?

This prototype compares two default-deny policies. The baseline uses role and resource. The adaptive policy adds a managed-device requirement for restricted resources.

| Resource | Baseline | Adaptive |
| --- | --- | --- |
| Internal | Analyst or admin | Analyst or admin |
| Restricted | Admin | Admin with a managed device |
| Unclassified | Deny | Deny |

## Run the experiment

Requirements are Python 3.10+ and [OPA v1](https://www.openpolicyagent.org/docs#running-opa) on your PATH. Run from the repository root.

```sh
opa version
opa check --strict policies
python3 evaluate.py --repeats 10
```

The console reports authorization errors per scenario and median and p95 evaluation times across trials. The raw decisions and timings go to `results/decisions.csv`. For timing comparisons, record the OPA version, operating system, CPU and trial count.

## Scenario labels

The expected decision in `data/scenarios.csv` represents the intended access outcome under each scenario's underlying conditions. The evaluator sends only role, resource and device status to OPA. Blank inputs are omitted.

S07 and S08 send identical inputs with different reference decisions. In S07 a managed device loses telemetry. In S08 its management status cannot be established. This pair models the information loss that occurs when the decision point receives no device status. A deterministic policy cannot distinguish the two cases from the supplied inputs.

## Expected decisions by inspection

| Policy | False allows | False denies |
| --- | ---: | ---: |
| Baseline | 3 (S05, S06, S08) | 0 |
| Adaptive | 0 | 1 (S07) |

A false allow is an allow emitted for a case labeled deny. A false deny is a denial for a case labeled allow. The script counts each case once for authorization errors. Timing summaries use all trials.

## Scope and limitations

The scenarios are hand-designed examples, so their error counts are specific to this dataset. The timer comes from OPA's query evaluator and excludes subprocess startup and network latency. Every trial starts a fresh OPA CLI process, so the experiment characterizes isolated evaluations. The current entry point is the CLI harness. A sample API and policy enforcement point would extend the study to end-to-end authorization.
