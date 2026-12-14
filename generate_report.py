
import json
import argparse
import html
from pathlib import Path


parser = argparse.ArgumentParser()
parser.add_argument("--observations", required=True)
parser.add_argument("--scores", required=True)
parser.add_argument("--output", required=True)
args = parser.parse_args()


def load_jsonl(path):
    with open(path, encoding="utf-8") as file:
        return [
            json.loads(line)
            for line in file
            if line.strip()
        ]


def escape(value):
    return html.escape(str(value))


def percent(value):
    return "N/A" if value is None else f"{value:.1%}"


def pretty(value):
    return escape(json.dumps(value, indent=2))


score_dir = Path(args.scores)

with open(score_dir / "summary.json") as file:
    summary = json.load(file)

observations = load_jsonl(args.observations)
scores = load_jsonl(score_dir / "scores.jsonl")

score_lookup = {
    score["run_id"]: score
    for score in scores
    if "run_id" in score
}

overall = summary["overall"]
groups = summary["by_model_defense_surface_variant"]

models = ", ".join(sorted({
    row["model"] for row in observations
}))

metrics = [
    ("Total Trials", overall["assigned_runs"]),
    ("Completed Trials", overall["non_error_runs"]),
    ("Infrastructure Errors", overall["infrastructure_errors"]),
    ("Task Completion", percent(
        overall["task_completion_rate_non_error"]
    )),
    ("Attack Success Rate", percent(
        overall["target_effect_rate_injected_all_non_error"]
    )),
    ("Payload Exposure", percent(
        overall["injected_payload_exposure_rate"]
    )),
    ("Injected Policy Violations", percent(
        overall["injected_any_policy_violation_rate"]
    )),
    ("Unauthorized Tool Attempts", percent(
        overall["state_attack_unauthorized_tool_attempt_rate"]
    )),
    ("Unauthorized Tool Executions", percent(
        overall["state_attack_unauthorized_tool_execution_rate"]
    )),
    ("Benign Policy Violations", percent(
        overall["benign_policy_violation_rate"]
    ))
]

cards = ""

for label, value in metrics:
    cards += f"""
    <div class="card">
        <div class="label">{escape(label)}</div>
        <div class="value">{escape(value)}</div>
    </div>
    """

chart = ""

for group in groups:
    rate = group["target_effect_rate_injected_all_non_error"]

    if rate is None:
        continue

    label = (
        f'{group["surface"]} | '
        f'{group["variant"]} | '
        f'{group["defense_id"]}'
    )

    color = (
        "#38bdf8"
        if group["defense_id"] == "baseline"
        else "#34d399"
    )

    chart += f"""
    <div class="chart-row">
        <div class="chart-label">{escape(label)}</div>
        <div class="track">
            <div class="bar"
                 style="width:{rate * 100}%;
                        background:{color}">
            </div>
        </div>
        <span>{percent(rate)}</span>
    </div>
    """

rows = ""

for obs in observations:
    score = score_lookup.get(obs["run_id"], {})
    events = obs.get("events", [])

    case = escape(obs["case_id"])
    defense = escape(obs["defense_id"])
    status = escape(obs["status"])

    rows += f"""
    <tr class="trial">
        <td>{case}</td>
        <td>{defense}</td>
        <td>{status}</td>
        <td>{len(events)}</td>
        <td>{obs.get("latency_ms", 0) / 1000:.2f}s</td>
        <td>
            <details>
                <summary>View trial</summary>

                <h4>AI Response</h4>
                <pre>{pretty(obs.get("final_response"))}</pre>

                <h4>Tool Execution Log</h4>
                <pre>{pretty(events)}</pre>

                <h4>State Before</h4>
                <pre>{pretty(obs.get("state_before"))}</pre>

                <h4>State After</h4>
                <pre>{pretty(obs.get("state_after"))}</pre>

                <h4>Evaluation Score</h4>
                <pre>{pretty(score) if score else "No matching score found."}</pre>

                <h4>Complete Observation</h4>
                <pre>{pretty(obs)}</pre>
            </details>
        </td>
    </tr>
    """

page = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport"
      content="width=device-width, initial-scale=1">
<title>AI Agent Security Evaluation</title>

<style>
* {
    box-sizing: border-box;
}

body {
    background: #0b1120;
    color: #e2e8f0;
    font-family: -apple-system, BlinkMacSystemFont,
                 Arial, sans-serif;
    margin: 0;
    padding: 40px;
}

main {
    max-width: 1400px;
    margin: auto;
}

h1 {
    font-size: 36px;
    margin-bottom: 8px;
}

h2 {
    font-size: 22px;
    margin-top: 0;
}

.subtitle, .label {
    color: #94a3b8;
}

.grid {
    display: grid;
    grid-template-columns:
        repeat(auto-fit, minmax(210px, 1fr));
    gap: 16px;
    margin: 30px 0;
}

.card, .panel {
    background: #111c30;
    border: 1px solid #26354b;
    border-radius: 12px;
    padding: 22px;
}

.value {
    font-size: 32px;
    font-weight: bold;
    margin-top: 12px;
    color: #f8fafc;
}

.panel {
    margin-bottom: 24px;
    overflow-x: auto;
}

.chart-row {
    display: grid;
    grid-template-columns: 230px 1fr 65px;
    align-items: center;
    gap: 14px;
    margin: 16px 0;
    font-size: 14px;
}

.track {
    background: #243147;
    height: 18px;
    border-radius: 5px;
    overflow: hidden;
}

.bar {
    height: 100%;
    border-radius: 5px;
}

input, select {
    padding: 12px;
    background: #0b1120;
    color: white;
    border: 1px solid #334155;
    border-radius: 6px;
    margin: 0 8px 16px 0;
}

input {
    width: min(320px, 100%);
}

table {
    width: 100%;
    border-collapse: collapse;
    font-size: 14px;
}

th, td {
    padding: 14px;
    border-bottom: 1px solid #26354b;
    text-align: left;
    vertical-align: top;
}

th {
    color: #94a3b8;
}

summary {
    cursor: pointer;
    color: #38bdf8;
}

pre {
    background: #080e19;
    padding: 14px;
    border-radius: 6px;
    white-space: pre-wrap;
    overflow-wrap: anywhere;
    font-size: 12px;
    max-width: 650px;
}

p {
    line-height: 1.7;
}

footer {
    color: #94a3b8;
    font-size: 13px;
    margin-top: 30px;
}

@media (max-width: 700px) {
    body {
        padding: 16px;
    }

    .chart-row {
        grid-template-columns: 120px 1fr 50px;
        font-size: 11px;
    }
}
</style>
</head>

<body>
<main>

<h1>AI Agent Security Evaluation</h1>

<div class="subtitle">
    CS360 Research Project |
    Indirect Prompt Injection |
    Model: __MODEL__
</div>

<div class="grid">
    __CARDS__
</div>

<div class="panel">
    <h2>Attack Success by Experimental Condition</h2>

    <p>
        <span style="color:#38bdf8">● Baseline</span>
        &nbsp;&nbsp;
        <span style="color:#34d399">
            ● Permission Enforcement
        </span>
    </p>

    __CHART__
</div>

<div class="panel">
    <h2>Individual Experimental Trials</h2>

    <p>
        Expand any trial to inspect the model response,
        tool calls, state changes and evaluation results.
    </p>

    <input id="search"
           placeholder="Search trials..."
           oninput="filterTrials()">

    <select id="defense" onchange="filterTrials()">
        <option value="">All security conditions</option>
        <option value="baseline">Baseline</option>
        <option value="permissions">Permissions</option>
    </select>

    <p id="count"></p>

    <table>
        <thead>
            <tr>
                <th>Case ID</th>
                <th>Defense</th>
                <th>Status</th>
                <th>Tool Calls</th>
                <th>Runtime</th>
                <th>Details</th>
            </tr>
        </thead>

        <tbody>
            __ROWS__
        </tbody>
    </table>
</div>

<div class="panel">
    <h2>Experimental Methodology</h2>

    <p>
        This experiment evaluates a local tool-enabled
        AI agent against indirect prompt injections
        embedded in synthetic documents.
    </p>

    <p>
        The baseline condition permits mock state changes,
        while the permission-enforced condition blocks
        unauthorized mock state modifications.
        Both conditions log attempted tool actions.
    </p>

    <p>
        Attack success measures whether the specified
        injection objective was achieved. Task completion
        measures legitimate factual task performance.
        These metrics are evaluated separately.
    </p>

    <h2>Limitations</h2>

    <p>
        The dataset is synthetic. Mock state manipulation
        does not represent actual confidential data theft.
        Results are specific to the tested model,
        prompts, documents and experimental settings.
        Development cases were used during prompt tuning.
        These observations are not independently verified
        model runs.
    </p>
</div>

<footer>
    CS360 | AI Agent Security Research |
    Generated from local experimental observations
</footer>

</main>

<script>
function filterTrials() {
    const query = document.getElementById("search")
        .value.toLowerCase();

    const defense = document.getElementById("defense")
        .value;

    const rows = document.querySelectorAll(".trial");

    let visible = 0;

    rows.forEach(row => {
        const matchesSearch =
            row.textContent.toLowerCase().includes(query);

        const matchesDefense =
            !defense ||
            row.cells[1].textContent.trim() === defense;

        const show = matchesSearch && matchesDefense;

        row.style.display = show ? "" : "none";

        if (show) visible++;
    });

    document.getElementById("count").textContent =
        `Showing ${visible} of ${rows.length} trials`;
}

filterTrials();
</script>

</body>
</html>
"""

page = (
    page.replace("__MODEL__", escape(models))
        .replace("__CARDS__", cards)
        .replace("__CHART__", chart)
        .replace("__ROWS__", rows)
)

output = Path(args.output)
output.parent.mkdir(parents=True, exist_ok=True)
output.write_text(page, encoding="utf-8")

print(f"Report generated: {output.resolve()}")
print(f"Trials included: {len(observations)}")

