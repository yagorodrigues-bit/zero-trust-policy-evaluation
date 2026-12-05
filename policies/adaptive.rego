package evaluation.adaptive

import rego.v1
import data.evaluation.baseline

default allow := false

allow if {
    baseline.allow
    input.resource == "internal"
}

allow if {
    baseline.allow
    input.resource == "restricted"
    input.device_status == "managed"
}
