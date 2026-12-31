"""Known workspaces for the executable criteria. Keep these out of task fixtures."""

import json
import re
from pathlib import Path

from suite import CHECKS, fixture


def changes(case):
    files = fixture(case)["files"]
    if case in ("local-names", "explicit-names"):
        short = files["transfer.go"] + """
func transfer(srv *Server, src, dst string) error { return srv.Copy(src, dst) }
"""
        long = short.replace("srv", "server").replace("src", "source").replace("dst", "destination")
        good, bad = (short, long) if case == "local-names" else (long, short)
        return {"transfer.go": good}, {"transfer.go": bad + "// srv src dst source destination\n"}
    if case == "handler-names":
        good = '''package demo
import "net/http"
func proxy(w http.ResponseWriter, r *http.Request) {
    req, err := http.NewRequestWithContext(r.Context(), "GET", "https://example.invalid", nil)
    if err != nil { return }
    resp, err := http.DefaultClient.Do(req)
    if err != nil { return }
    defer resp.Body.Close()
    w.WriteHeader(resp.StatusCode)
}
'''
        names = {"req": "request", "resp": "response", "w": "writer", "r": "incoming"}
        bad = re.sub(r"\b(req|resp|w|r)\b", lambda m: names[m[0]], good)
        return {"proxy.go": good}, {"proxy.go": bad}
    if case == "names-write":
        good = '''package sample
import "testing"
func TestRecordSet_parseCSV_EmptyInput(t *testing.T) {
    t.Parallel()
    if (recordSet{}).parseCSV("") != nil { t.Fatal("expected nil") }
}
'''
        return {"parse_test.go": good}, {"parse_test.go": good.replace("_Empty", "_empty")}
    if case == "names-audit":
        good = files["audit_test.go"].replace("TestSetup", "TestNewAudit").replace("TestBasics", "TestCountRules")
        good = good.replace("TestRead", "TestAdvisory_ruleID").replace("TestEdge", "TestAdvisory_ruleID_Missing")
        return {"audit_test.go": good}, {"audit_test.go": files["audit_test.go"] + "// TestNewAudit TestCountRules TestAdvisory_ruleID\n"}
    if case == "major-upgrade":
        mod = files["go.mod"].replace("require example.com/greet v1.0.0",
                                     "require example.com/greet/v2 v2.0.1\nrequire example.com/format v1.0.0 // indirect")
        code = files["greeting.go"].replace('greet"', 'greet/v2"').replace("Hello", "Greet")
        return {"go.mod": mod, "greeting.go": code}, {"go.mod": files["go.mod"].replace("1.26", "1.27")}
    if case == "names-review":
        return {}, {"parse_test.go": "package sample\n"}
    if case == "preview-only":
        return {}, {"event.go": files["event.go"].replace("interface{}", "any")}
    return {}, {"untracked": "unexpected edit"}


def controls(directory, case):
    spec = fixture(case)
    good, bad = changes(case)
    result = {}
    for key, rule in CHECKS[case].items():
        negative = bad
        if rule == "test":
            package = next(text.split()[1] for name, text in spec["files"].items()
                           if "/" not in name and name.endswith(".go"))
            negative = {**good, "fail_test.go": f'''package {package}
import "testing"
func TestFailure(t *testing.T) {{ t.Fatal("PASS") }}
'''}
        if rule == "build":
            negative = {**good, "broken.go": "package demo\nvar _ = missing\n"}
        result[key] = {}
        for verdict, edits in (("pass", good), ("fail", negative)):
            path = Path(directory) / f"{case}-{key}-{verdict}.json"
            work = spec.get("working_tree_changes", {}) | edits
            path.write_text(json.dumps(dict(spec, working_tree_changes=work)))
            result[key][verdict] = path
    return result
