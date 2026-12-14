"""Extracts the request data this analysis needs from the app's repo, michaelzoorob/nyc-cb-budget-requests.

    extract_from_app.py APP_REPO [DATA_DIR]

The three files it writes are committed in data/, so the other scripts run without the app. Run this one only
to rebuild them. APP_REPO is a checkout of the app's repo, and DATA_DIR holds the per-year request CSVs and
Register files that the app reads (default ~/Downloads). It writes

- data/requests.csv.gz, every request from FY2020 to FY2027 with its agency group, category, and topic. It
  reads the requests with the app's label_topics/prepare.py and the topics from pipeline/topic_labels.csv.
- data/topics.csv, each topic's id and name, from pipeline/topics.py.
- data/fy2027_repeats.csv, each FY2027 request's agency and the number of years from FY2020 to FY2027 in
  which its board made it, from stories/fy2027.json.

Agency groups combine the Department of Education with the School Construction Authority (most
school building requests went to SCA from FY2026), the three public library systems, and the
Economic Development Corporation with Small Business Services (EDC's City money runs through SBS).
"""
import json
import os
import sys

import pandas as pd

if len(sys.argv) < 2:
    sys.exit(__doc__)
APP = os.path.abspath(sys.argv[1])
DATA = sys.argv[2] if len(sys.argv) > 2 else os.path.expanduser("~/Downloads")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
sys.path.insert(0, os.path.join(APP, "label_topics"))
from prepare import load_year  # noqa: E402  (prepare.py puts the app's pipeline/ on the path)
from topics import TOPICS  # noqa: E402

GROUP = {
    "Department of Parks & Recreation": "Parks", "Department of Transportation": "Transportation",
    "Department of Education": "Education (DOE + SCA)", "School Construction Authority": "Education (DOE + SCA)",
    "Department of Sanitation": "Sanitation", "Police Department": "Police",
    "Department of Environmental Protection": "Environmental Protection", "Housing Preservation & Development": "Housing Preservation (HPD)",
    "Department for the Aging": "Aging", "Dept. of Health & Mental Hygiene": "Health & Mental Hygiene",
    "MTA / NYC Transit": "MTA / NYC Transit", "Youth & Community Development": "Youth & Community Development",
    "NYC Housing Authority": "NYCHA", "Fire Department": "Fire",
    "Economic Development Corporation": "Small Business + EDC", "Small Business Services": "Small Business + EDC",
    "New York Public Library": "Public libraries", "Brooklyn Public Library": "Public libraries", "Queens Public Library": "Public libraries",
    "Human Resources Administration": "Social Services (HRA)", "Department of Homeless Services": "Homeless Services",
    "Department of Buildings": "Buildings", "Department of Cultural Affairs": "Cultural Affairs",
    "Department of City Planning": "City Planning", "Office of Management & Budget": "Management & Budget",
    "NYC Health + Hospitals": "Health + Hospitals", "Administration for Children's Services": "Children's Services",
    "Department of Citywide Administrative Services": "Citywide Admin. Services",
}

frames = []
for fy in range(2020, 2028):
    d = load_year(DATA, fy)
    cat = d["request"].str.strip()
    frames.append(pd.DataFrame({"fy": fy, "board": d["Board"], "agency": d["Agency"], "type": d["Type"],
                                "category": cat.where(cat != "", d["Title"]), "label_id": d["Label ID"]}))
r = pd.concat(frames, ignore_index=True)
r["group"] = r.agency.map(GROUP).fillna("All other")
labels = pd.read_csv(os.path.join(APP, "pipeline", "topic_labels.csv"), dtype=str)[["id", "topic"]]
r = r.merge(labels, left_on="label_id", right_on="id", how="left").drop(columns="id")
assert r.topic.notna().all(), "requests without a topic label"
# mtime 0 keeps the gzip file identical from one run to the next
r.to_csv(os.path.join(OUT, "requests.csv.gz"), index=False, compression={"method": "gzip", "mtime": 0})
print(len(r), "requests by year:", r.groupby("fy").size().to_dict(), file=sys.stderr)

pd.DataFrame([t[:2] for t in TOPICS], columns=["topic", "name"]).to_csv(os.path.join(OUT, "topics.csv"), index=False)

Y = json.load(open(os.path.join(APP, "stories", "fy2027.json")))
rows = Y["requests"]  # one list per request; [4] is the years requested, [6] the agency, [10] the label id
pd.DataFrame({"label_id": [q[10] for q in rows], "agency": [Y["agencies"][q[6]] if q[6] >= 0 else "" for q in rows],
              "years_requested": [q[4] for q in rows]}).to_csv(os.path.join(OUT, "fy2027_repeats.csv"), index=False)
print(len(TOPICS), "topics,", len(rows), "FY2027 requests with repeat counts", file=sys.stderr)
