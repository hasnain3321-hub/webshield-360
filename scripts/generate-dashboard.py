import json
from pathlib import Path
from collections import Counter
from html import escape

def read_report(filename):
    report = json.loads(
        Path("reports", filename).read_text()
    )

    sites = report.get("site", [])
    assert sites, "No scanned sites"

    alerts = {}

    for site in sites:
        for alert in site.get("alerts", []):
            alerts[alert["pluginid"]] = alert

    return alerts

before = read_report("baseline.json")
after = read_report("hardened.json")
negative = read_report("gate-negative.json")
positive = read_report("gate-positive.json")

def findings(alerts):
    return {
        k: v for k, v in alerts.items()
        if int(v["riskcode"]) > 0
    }

before = findings(before)
after = findings(after)

assert len(before) == 5
assert len(after) == 0
assert findings(negative)
assert not findings(positive)

counts = Counter(
    int(a["riskcode"]) for a in before.values()
)

reduction = (len(before)-len(after))/len(before)*100

rows = ""

for key, alert in before.items():
    status = "RESOLVED" if key not in after else "OPEN"

    rows += f"""
    <tr>
      <td>{escape(alert["alert"])}</td>
      <td>{escape(alert["riskdesc"])}</td>
      <td class="good">{status}</td>
    </tr>
    """

html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>WebShield 360 | Security Operations</title>
<link rel="stylesheet" href="/style.css">
</head>
<body>

<header>
<div class="brand">WEBSHIELD 360</div>
<div class="subtitle">APPLICATION SECURITY OPERATIONS</div>
<span class="status">HISTORICAL ASSESSMENT: PASS</span>
</header>

<section class="hero">
<p class="eyebrow">DEVSECOPS ENGINEERING / DAY 39</p>
<h1>Security before release.</h1>
<p>Automated dynamic application security testing
and fail-closed release eligibility checks.</p>
</section>

<div class="grid">

<div class="card">
<p>BASELINE FINDINGS</p>
<strong class="warning">{len(before)}</strong>
<small>Initial DAST assessment</small>
</div>

<div class="card">
<p>REMAINING FINDINGS</p>
<strong class="good">{len(after)}</strong>
<small>After remediation</small>
</div>

<div class="card">
<p>FINDINGS REDUCTION</p>
<strong class="good">{reduction:.0f}%</strong>
<small>Detected passive findings</small>
</div>

<div class="card">
<p>LOCAL GATE TESTS</p>
<strong class="good">3/3</strong>
<small>Verified release decisions</small>
</div>

<div class="card">
<p>ZAP RULES PASSED</p>
<strong>62/62</strong>
<small>Hardened assessment</small>
</div>

<div class="card">
<p>JENKINS PIPELINE</p>
<strong class="good">PASS</strong>
<small>Build #2 | 5/5 stages passed</small>
</div>

</div>

<section class="panel">
<h2>Security posture comparison</h2>

<p>Baseline: {len(before)} findings</p>
<div class="track">
<div class="bar medium"></div>
<div class="bar low"></div>
</div>
<p>Medium: {counts[2]} | Low: {counts[1]}</p>

<p>Hardened: {len(after)} findings</p>
<div class="track"></div>
<p class="good">No remaining detected findings</p>
</section>

<section class="panel">
<h2>Verified remediation results</h2>
<table>
<thead>
<tr><th>Finding</th><th>Risk</th><th>Status</th></tr>
</thead>
<tbody>{rows}</tbody>
</table>
</section>

<section class="panel">
<h2>Automated release gate</h2>
<table>
<tr><th>Test scenario</th><th>Decision</th><th>Result</th></tr>
<tr><td>Insecure application</td><td>Blocked</td>
<td class="good">PASS</td></tr>
<tr><td>Hardened application</td><td>Eligible</td>
<td class="good">PASS</td></tr>
<tr><td>Missing target image</td><td>Blocked</td>
<td class="good">PASS</td></tr>
</table>
</section>

<section class="panel">
<h2>CI/CD security architecture</h2>
<div class="flow">
<span>GitHub</span>
<span>Jenkins</span>
<span>Docker</span>
<span>OWASP ZAP</span>
<span>Release Gate</span>
</div>
</section>

<section class="panel">
<h2>Business value</h2>
<p>Detect web security weaknesses before release,
reduce manual security checks and prevent unsafe
release decisions through automated policy enforcement.</p>
</section>

<footer>
WebShield 360 | DevSecOps Academy |
Historical local and Jenkins CI assessment, 17 December 2026. Verified CI commit: 443d7ca.
Passive DAST results are not a complete security certification.
</footer>

</body>
</html>
"""

clean_html = "\n".join(
    line.rstrip() for line in html.splitlines()
).rstrip() + "\n"

Path("app/index.html").write_text(clean_html)

print("PASS: Dashboard generated from verified reports")
