package evaluation.baseline

import rego.v1

default allow := false

allow if {
    input.role in {"analyst", "admin"}
    input.resource == "internal"
}

allow if {
    input.role == "admin"
    input.resource == "restricted"
}
