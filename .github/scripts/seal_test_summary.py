#!/usr/bin/env python3
# Prints an aggregate of every surefire/failsafe report in the tree: a per-module
# count line, the overall total, and every skipped test grouped by its skip reason.
import collections
import glob
import xml.etree.ElementTree as ET

reports = sorted(
    glob.glob("**/target/surefire-reports/TEST-*.xml", recursive=True)
    + glob.glob("**/target/failsafe-reports/TEST-*.xml", recursive=True)
)
per_module = collections.OrderedDict()
skipped = collections.defaultdict(list)
total = collections.Counter()
for path in reports:
    module = path.split("/target/")[0]
    try:
        root = ET.parse(path).getroot()
    except ET.ParseError as exc:
        print("Unparseable report %s: %s" % (path, exc))
        continue
    counts = per_module.setdefault(module, collections.Counter())
    for case in root.iter("testcase"):
        name = "%s#%s" % (case.get("classname"), case.get("name"))
        kind = "passed"
        for child in case:
            if child.tag in ("failure", "error", "skipped"):
                kind = child.tag
                if child.tag == "skipped":
                    reason = (child.get("message") or (child.text or "")).strip().splitlines()
                    skipped[reason[0][:200] if reason else "(no reason reported)"].append(name)
                break
        counts[kind] += 1
        counts["run"] += 1
        total[kind] += 1
        total["run"] += 1

print("=" * 80)
print("TEST RESULTS PER MODULE")
for module, c in per_module.items():
    print("%-50s run=%d passed=%d failures=%d errors=%d skipped=%d"
          % (module, c["run"], c["passed"], c["failure"], c["error"], c["skipped"]))
print("=" * 80)
print("SKIPPED TESTS BY REASON")
for reason, names in sorted(skipped.items(), key=lambda kv: -len(kv[1])):
    uniq = sorted(set(names))
    print("- %d skipped, reason: %s -> %s" % (len(names), reason, ", ".join(uniq)))
print("=" * 80)
print("TOTAL: %d tests run, %d passed, %d failures, %d errors, %d skipped (%d report files)"
      % (total["run"], total["passed"], total["failure"], total["error"], total["skipped"], len(reports)))
print("=" * 80)
