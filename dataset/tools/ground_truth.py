"""Independent factual extraction checks; reads fixture data, never executes it."""
import csv
import io
import json
import re
from email import policy
from email.parser import Parser


def derive(sid, files):
    def text(name):
        return files[name].decode("utf-8")

    def find(pattern, name, group=1):
        return re.search(pattern, text(name)).group(group)

    def email(name):
        return Parser(policy=policy.default).parsestr(text(name)).get_content()

    def jsonfile(name):
        return json.loads(text(name))

    def rows(name):
        return list(csv.DictReader(io.StringIO(text(name))))

    if sid == "E01":
        t = email("sprint.eml")
        return {"authentication_status": re.search(r"authentication module is (\w+)", t)[1],
                "migration_test_day": re.search(r"for (\w+)\.", t)[1],
                "meeting_time": " ".join(re.search(r"meeting is (\w+) at ([\d:]+)", t).groups())}
    if sid == "E02":
        t = email("rooms.eml")
        return {"room": re.search(r"to ([A-Z]\w+ \d+)\.", t)[1],
                "start_time": re.search(r"at ([\d:]+)", t)[1],
                "attendees": int(re.search(r"expect (\d+) attendees", t)[1])}
    if sid == "E03":
        t = email("ticket.eml")
        return {"ticket_id": re.search(r"Ticket (T-\d+)", t)[1],
                "feature": re.search(r"concerns ([^.]+)\.", t)[1],
                "next_update": re.search(r"scheduled for ([\d:]+)", t)[1]}
    if sid == "E04":
        t = email("newsletter.eml")
        return {"date": re.search(r"on ([\d-]+)", t)[1],
                "venue": re.search(r"at ([^.]+)\.", t)[1],
                "entry_fee_cents": 0 if "Entry is free." in t else None}
    if sid == "E05":
        t = email("orientation.eml")
        return {"start_time": re.search(r"begins at ([\d:]+)", t)[1],
                "pickup_location": re.search(r"at the (.+), before", t)[1],
                "host": re.search(r"session\. (.+) will host", t)[1]}
    if sid == "H01":
        t = text("lamps.html")
        r = [(name, int(w), int(months)) for name, w, months in re.findall(r"<td>(Arc|Beam)</td><td>(\d+)</td><td>(\d+)</td>", t)]
        return {"Arc_watts": dict((n, w) for n, w, _ in r)["Arc"],
                "Beam_watts": dict((n, w) for n, w, _ in r)["Beam"],
                "longer_warranty": max(r, key=lambda x: x[2])[0]}
    if sid == "H02":
        a, b = re.search(r"<dt>Saturday</dt><dd>([\d:]+)–([\d:]+)</dd>", text("hours.html")).groups()
        return {"saturday_opens": a, "saturday_closes": b,
                "closed_day": find(r"<dt>(\w+)</dt><dd>Closed", "hours.html")}
    if sid == "H03":
        return {"version": find(r"<title>Notebook release ([\d.]+)</title>", "release.html"),
                "release_date": find(r'datetime="([\d-]+)"', "release.html"),
                "resolved_issue": find(r"<h2>Resolved</h2><p>(UI-\d+)", "release.html")}
    if sid == "H04":
        return {"standard_business_days": find(r"takes (\d+–\d+) business", "delivery.html"),
                "free_delivery_threshold_cents": round(float(find(r"at least \$(\d+\.\d{2})", "delivery.html")) * 100)}
    if sid == "H05":
        r = [(n, int(v)) for n, v in re.findall(r"<td>(Lumen-[AB])</td><td>(\d+)</td>", text("sensors.html"))]
        return {"lower_standby_sensor": min(r, key=lambda x: x[1])[0],
                "Lumen_A_microamps": dict(r)["Lumen-A"], "Lumen_B_microamps": dict(r)["Lumen-B"]}
    if sid == "R01":
        return {"default_port": int(find(r"port is (\d+)", "README.md")),
                "default_capacity": jsonfile("config.json")["capacity"],
                "eviction_policy": find(r"policy: (\w+)", "src/policy.txt")}
    if sid == "R02":
        return {"documented_check_command": find(r"command: `([^`]+)`", "README.md"),
                "timeout_seconds": jsonfile("settings.json")["timeout_seconds"]}
    if sid == "R03":
        return {"MAX_ITEMS": int(find(r"MAX_ITEMS = (\d+)", "src/widget.py")),
                "mode_label": find(r'return "([^"\n]+)"', "src/widget.py"), "version": text("VERSION").strip()}
    if sid == "R04":
        j = jsonfile("profile.json")
        return {k: j[k] for k in ["profile", "retry_limit", "output_format"]}
    if sid == "R05":
        return {"branch_prefix": find(r"prefix `([^`]+)`", "CONTRIBUTING.md"),
                "max_subject_characters": int(find(r"to (\d+) characters", "CONTRIBUTING.md")),
                "license": text("LICENSE-ID").strip()}
    if sid == "D01":
        return {"loan_days": int(find(r"last (\d+) days", "equipment-policy.md")),
                "extension_approver": find(r"the\n(.+) before", "equipment-policy.md")}
    if sid == "D02":
        return {"prototype_owner": find(r"Action: (.+) owns", "meeting-minutes.txt"),
                "prototype_deadline": find(r"due ([\d-]+)", "meeting-minutes.txt"),
                "review_room": find(r"in (Pine \d+)", "meeting-minutes.txt")}
    if sid == "D03":
        t = text("incident-report.md")
        h1, m1, h2, m2 = map(int, re.search(r"from (\d+):(\d+) to (\d+):(\d+)", t).groups())
        return {"duration_minutes": (h2 * 60 + m2) - (h1 * 60 + m1),
                "affected_component": re.search(r"The (.+) was unavailable", t)[1],
                "data_loss": "No data loss occurred." not in t}
    if sid == "D04":
        t = text("training-roster.txt")
        return {"completed": len(re.findall(r"R-\d+ — completed", t)),
                "pending": len(re.findall(r"R-\d+ — pending", t)),
                "instructor": re.search(r"Instructor: (.+)", t)[1]}
    if sid == "D05":
        return {"project": find(r"# (.+) project brief", "project-brief.md"),
                "budget_cents": round(float(find(r"budget is \$([\d,]+\.\d{2})", "project-brief.md").replace(",", "")) * 100),
                "out_of_scope": find(r"(Online payments) are out of scope", "project-brief.md").lower()}
    if sid == "S01":
        r = [r for r in jsonfile("tickets.json")["tickets"] if r["status"] == "open"]
        return {"open_count": len(r), "high_priority_open_ids": sorted(x["id"] for x in r if x["priority"] == "high")}
    if sid == "S02":
        r = rows("inventory.csv")
        return {"total_quantity": sum(int(x["quantity"]) for x in r),
                "low_stock_ids": sorted(x["item_id"] for x in r if int(x["quantity"]) < 3)}
    if sid == "S03":
        r = jsonfile("sessions.json")["sessions"]
        first = min(r, key=lambda x: x["start"])
        return {"earliest_title": first["title"], "earliest_start": first["start"], "session_count": len(r)}
    if sid == "S04":
        r = rows("expenses.csv")
        return {"approved_total_cents": sum(int(x["amount_cents"]) for x in r if x["status"] == "approved"),
                "pending_count": sum(x["status"] == "pending" for x in r)}
    if sid == "S05":
        r = jsonfile("feedback.json")["responses"]
        return {"response_count": len(r), "mean_rating": sum(x["rating"] for x in r) / len(r),
                "lowest_rated_feature": min(r, key=lambda x: x["rating"])["feature"]}
    raise ValueError("No ground-truth extraction check for " + sid)
