#!/bin/bash
set -euo pipefail
trap 'printf "%s\n" ">>>>> Tests Errored" "Invalid or missing TestNG XML report" >&2' ERR

report=$1
suite=$2
test -s "$report"

# Only TestNG needs the suite's external DTD.
expected=$(sed '1{/^<!DOCTYPE /d;}' "$suite" |
    xmlstarlet sel -t -m '/suite/test/classes/class/methods/include' \
        -v '../../@name' -o '::' -v '@name' -n)
results=$(xmlstarlet sel -t -m '/testng-results//class/test-method[not(@is-config="true")]' \
    -v '@status' -o ' ' -v '../@name' -o '::' -v '@name' -n "$report" |
    awk -v expected="$expected" '
        BEGIN {
            count = split(expected, ids, "\n")
            for (i = 1; i <= count; i++) remaining[ids[i]] = 1
            status["PASS"] = "PASSED"
            status["FAIL"] = "FAILED"
            status["SKIP"] = "SKIPPED"
        }
        NF != 2 || !($1 in status) || !($2 in remaining) { exit 2 }
        { delete remaining[$2]; print status[$1], $2 }
        END { if (NR != count) exit 2 }
    ')
printf '%s\n' "$results"
