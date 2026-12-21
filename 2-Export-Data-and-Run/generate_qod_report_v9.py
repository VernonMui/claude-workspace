"""
QOD Report generator, version 9.

How to run: put this file in the same folder as your Airtable CSV export and run it
(in VS Code: open the folder, open this file, click the Run button).
It uses only built-in Python, so nothing needs to be installed.
If the folder holds more than one CSV, the most recently saved one is used and its name is printed.

It writes one organized package into the same folder. The folder name carries the script version and the data
file name, so packages made from different exports never overwrite each other:
  QOD_Output_Package_v9_<csv name>/
    00_START_HERE_v9.html                 what every file is for, and the order to read them
    1_Results_and_Visuals/   Teacher Report (.md and .html), One-Page Class Sheet, Question Explorer (pick what you need)
    2_How_To_Guides/         Analysis Guide, Classroom Use Guide (examples come from your data)
    3_Backend_and_Checks/    Data Sheet (has student codes), Data Checks (good to have, to verify)
The script version is in every file name.

Website navigation (added 2026-12-21): every .html page gets a small line that loads the site's
navigation bar (Previous / Main Menu / Next) from the site-files folder at the top of the workspace,
and the file names on the Start Here page are links. Keep the package one folder below the top of
the workspace (in 2-Export-Data-and-Run or 3-Results) so the bar can find it. Opened on its own,
each page still works; it just shows no bar.

Settings you may change are in the block below: which sections to print, the coverage thresholds,
when percentages are shown, how many sessions the routine was practiced before recording, and the steps of each component.
The same data always produce the same text. Nothing is averaged.
"""

import csv
import html
import re
from collections import Counter
from math import ceil
from pathlib import Path

# ----------------------------------------------------------------------
# SETTINGS (safe to change)
# ----------------------------------------------------------------------
# None = include every student in the CSV.
# To include only students whose consent is confirmed, list their codes, e.g. {"S01", "S02"}.
CONSENTED_STUDENTS = None

MIN_DIFF_EVENTS_FOR_INTERPRETATION = 4   # a code needs at least this many difficulty events
MIN_SESSIONS_FOR_RECURRENCE = 2          # and must appear in at least this many sessions
MIN_NO_FOR_COVERAGE_QUESTION = 2         # ask the coverage question at this many NO opportunities
MIN_INCOMPLETE_FOR_FOLLOWUP_QUESTION = 3 # ask what remained unfinished at this many events
MIN_ASSIST_GAP_BETWEEN_COMPONENTS = 3    # note the contrast in help between components at this gap

# Coverage labels. The share of opportunities observed that earns each label (conventions, not tests).
COVERAGE_HIGH = 0.90      # this share or more = High
COVERAGE_PARTIAL = 0.75   # this share up to High = Partial; below it = Low

# How many sessions the routine was practiced before recording began. None = do not print.
SESSIONS_PRACTICED_BEFORE_RECORDING = 4

# What each component asks of students. Written once by the researcher; printed in the report.
# Edit these to describe your own routine.
COMPONENT_STEPS = {
    "Individual response": [
        "Select a response from the previously practiced book response.",
        "Transcribe the selected response onto the worksheet.",
        "Extend the response with additional detail while keeping its core meaning.",
    ],
    "Synthesis": [
        "Choose one Orange answer.",
        "Write the blue answer and the chosen Orange answer as sentences in the designated space on page 2.",
    ],
    "Structured peer interaction": [
        "Present the written sentences to a partner in the assigned speaking role.",
        "Respond to the partner's sentences by stating similarity or difference, using the provided sentence frames.",
        "Ask two follow-up questions, one of them an Orange question, and answer the partner's questions.",
    ],
}


# Which sections to print. Section 1 (coverage) always prints.
#   "full"   = sections 1 to 8
#   "short"  = sections 1, 2, 3 and 7 (coverage, struggle, help, questions to consider)
#   "custom" = the numbers listed in CUSTOM_SECTIONS
REPORT_MODE = "full"
CUSTOM_SECTIONS = [1, 2, 3]
SHORT_SECTIONS = [1, 2, 3, 7]
MAKE_HTML = True   # also write the printable web page with charts

SCRIPT_VERSION = "v9"
OUTPUT_NAME = f"QOD_Teacher_Report_{SCRIPT_VERSION}.md"
HTML_NAME = f"QOD_Teacher_Report_{SCRIPT_VERSION}.html"
CHECKS_NAME = f"QOD_Data_Checks_{SCRIPT_VERSION}.md"
ONEPAGE_NAME = f"QOD_OnePage_Class_Sheet_{SCRIPT_VERSION}.html"
DATASHEET_NAME = f"QOD_Data_Sheet_{SCRIPT_VERSION}.html"
PACKAGE_NAME = f"QOD_Output_Package_{SCRIPT_VERSION}"
START_HERE_NAME = f"00_START_HERE_{SCRIPT_VERSION}.html"
ANALYSIS_GUIDE_NAME = f"QOD_Analysis_Guide_{SCRIPT_VERSION}.html"
CLASSROOM_GUIDE_NAME = f"QOD_Classroom_Use_Guide_{SCRIPT_VERSION}.html"
RESULTS_DIR, GUIDES_DIR, BACKEND_DIR = "1_Results_and_Visuals", "2_How_To_Guides", "3_Backend_and_Checks"
EXPLORER_NAME = f"QOD_Question_Explorer_{SCRIPT_VERSION}.html"
REPORT_TITLE = "QOD Teacher Report"

# Percentages are shown only in sentences (never in tables), only when the total is at least this large,
# and never for 0 or 100 percent. 0 decimals gives 56%; 1 decimal gives 56.1%.
PERCENT_MIN_TOTAL = 20
PERCENT_DECIMALS = 0
COMPONENT_ORDER = ["Individual response", "Synthesis", "Structured peer interaction"]

SECTION_INFO = {
    1: ("Can I trust this record?", "Coverage: how many opportunities could be seen."),
    2: ("Where do students struggle?", "Difficulty codes in each component."),
    3: ("What help happened, and from whom?", "Teacher and peer support and what it was directed at."),
    4: ("What followed the help?", "The response recorded after support."),
    5: ("Did it change across sessions?", "The same measures, split by session."),
    6: ("Is it a few students or many?", "How widely the difficulty events are spread."),
    7: ("Questions to consider", "The most important questions from this report, gathered in one place."),
    8: ("Observer notes", "The notes as recorded, for you to read."),
}

# Purpose, weight, and risk of each section. Printed in the "How to read" table and under each section heading.
SECTION_META = {
    1: ("Shows how much of the routine could be observed, so no count is misread.", "Essential",
        "A count from a Low-coverage cell can be mistaken for the whole group."),
    2: ("Shows where in the routine, and in what form, difficulty appeared. The most actionable section.", "Highest",
        "The number of difficulty events largely restates low initial performance, so read the code types. A code is not a cause."),
    3: ("Shows who helped and what the help was about. This is your central phenomenon, including natural peer support.", "High",
        "Teacher help is easier for the teacher-observer to see than peer help, so the teacher's share can look larger than it was."),
    4: ("Shows whether the expected action was completed after help.", "Medium",
        "Riskiest to misread. Teacher and peer counts look like a contest, but the support level reflects how much help was recorded, not how much was needed."),
    5: ("Shows whether patterns changed from session to session.", "High for studying change",
        "Needs 2 or more sessions. A change is real only when the possible ranges do not overlap, and it is not learning or fading, because the question changes."),
    6: ("Shows whether to look at the routine or at particular students or pairings.", "High",
        "Counts only. A few students can carry most of the events, and no student codes are shown."),
    7: ("Gathers the most important questions in one place so you do not have to search for them.", "High",
        "These are prompts, not findings, and they depend on what the fixed rules flagged."),
    8: ("Shows the observer's own words, for context the codes cannot hold.", "High",
        "Notes are not coded or analyzed here, and they may include the observer's own reading."),
}
# ----------------------------------------------------------------------

DIFF_LABELS = {
    "U": "possible misunderstanding of the instruction (U)",
    "P": "following the procedure or sequence (P)",
    "E": "disengagement (E)",
    "O": "other or unclear (O)",
}

DIFF_PLAIN_DESC = {
    "U": "possible misunderstanding of instructions or task demands",
    "P": "following the procedure, sequence, or turn structure",
    "E": "disengagement from task-related activity",
}

FUNC_LABELS = {
    "T": "task directions (T)",
    "M": "monitoring task requirements (M)",
    "P": "procedural guidance (P)",
    "L": "language/wording support (L)",
    "E": "re-engagement (E)",
}

# ----------------------------------------------------------------------
# Small helpers
# ----------------------------------------------------------------------
def cap_first(text: str) -> str:
    """Capitalize only the first letter, so '(U)' stays '(U)'."""
    return text[:1].upper() + text[1:]


def natural_key(text: str):
    return [int(t) if t.isdigit() else t.lower() for t in re.split(r"(\d+)", text)]


def and_join(items) -> str:
    items = list(items)
    if not items:
        return ""
    if len(items) == 1:
        return items[0]
    if len(items) == 2:
        return f"{items[0]} and {items[1]}"
    return ", ".join(items[:-1]) + f", and {items[-1]}"


def pct(x, n):
    """Returns ' (56%)' for use in a sentence. Empty when the total is under PERCENT_MIN_TOTAL, or x is 0 or all of n."""
    if n < PERCENT_MIN_TOTAL or x <= 0 or x >= n:
        return ""
    return f" ({100 * x / n:.{PERCENT_DECIMALS}f}%)"


def by_session_phrase(sessions, pairs, unit="", with_pct=False) -> str:
    """pairs = [(x, y), ...] in session order.
    Gives '5 of 27 opportunities in Session 1, 6 of 27 in Session 2, and 15 of 27 in Session 3'.
    The unit is written once, after the first count. Percentages are added only if every total is large enough."""
    show = with_pct and all(y >= PERCENT_MIN_TOTAL for _, y in pairs)
    parts = []
    for i, (sess, (x, y)) in enumerate(zip(sessions, pairs)):
        u = f" {unit}" if (unit and i == 0) else ""
        p = pct(x, y) if show else ""
        parts.append(f"{x} of {y}{p}{u} in {sess}" if p == "" else f"{x} of {y}{p}{u} in {sess}")
    return and_join(parts)


def split_codes(value: str) -> list:
    if not value:
        return []
    cleaned = value.replace("/", ",").replace(";", ",")
    return [p.strip().upper() for p in cleaned.split(",") if p.strip()]


def clean(value) -> str:
    return (value or "").strip()


def find_csv_file(folder: Path) -> Path:
    csv_files = list(folder.glob("*.csv"))
    if not csv_files:
        raise FileNotFoundError(f"No .csv file found in {folder}.")
    named = [c for c in csv_files if "qod" in c.stem.lower() or "airtable" in c.stem.lower()] or csv_files
    named.sort(key=lambda c: c.stat().st_mtime, reverse=True)
    if len(named) > 1:
        print(f"Found {len(named)} CSV files. Using the most recently saved one: {named[0].name}")
    return named[0]


def find_column(fieldnames, candidates):
    lower_map = {name.strip().lower(): name for name in fieldnames}
    for cand in candidates:
        if cand.lower() in lower_map:
            return lower_map[cand.lower()]
    for cand in candidates:
        for low_name, orig_name in lower_map.items():
            if cand.lower() in low_name:
                return orig_name
    return None


def parse_level(val: str):
    """Returns (text, number). 'NO' has no number."""
    s = clean(val)
    if not s:
        return ("", None)
    if s.upper() == "NO":
        return ("NO", None)
    try:
        return (str(int(float(s))), int(float(s)))
    except ValueError:
        return (s, None)


def classify_response(resp: str) -> str:
    if resp == "2":
        return "completed"
    if resp == "1":
        return "partial"
    if resp == "0":
        return "not_completed"
    if resp == "NO":
        return "not_observed"
    return "other"


# ----------------------------------------------------------------------
# Step 1: turn each CSV row into one clean "opportunity"
# ----------------------------------------------------------------------
def build_columns(fieldnames):
    cols = {
        "comp": find_column(fieldnames, ["Component"]),
        "session": find_column(fieldnames, ["Session"]),
        "student": find_column(fieldnames, ["Student", "Focal Student"]),
        "class": find_column(fieldnames, ["Class"]),
        "init": find_column(fieldnames, ["Initial Performance"]),
        "diff": find_column(fieldnames, ["Observable Difficulty", "Difficulty codes", "Difficulty"]),
        "notes": find_column(fieldnames, ["Observer Notes", "Factual Notes", "Brief factual note", "Notes"]),
        "t_lvl": find_column(fieldnames, ["Teacher Support Level", "Teacher support level"]),
        "t_fn": find_column(fieldnames, ["Teacher Support Function", "Teacher support function"]),
        "t_resp": find_column(fieldnames, ["Teacher Response After Support", "Response after teacher"]),
        "p_lvl": find_column(fieldnames, ["Peer Support Level", "Peer support level"]),
        "p_fn": find_column(fieldnames, ["Peer Support Function", "Peer support function"]),
        "p_resp": find_column(fieldnames, ["Peer Response After Support", "Response after peer"]),
    }
    required = {
        "comp": "Component", "session": "Session", "student": "Student",
        "init": "Initial Performance", "diff": "Observable Difficulty",
        "t_lvl": "Teacher Support Level", "p_lvl": "Peer Support Level",
    }
    missing = [name for key, name in required.items() if not cols[key]]
    if missing:
        raise ValueError(
            "These columns were not found in the CSV: " + ", ".join(missing)
            + ". Check the column names in the Airtable export."
        )
    return cols


def build_opportunity(row, cols) -> dict:
    def get(key):
        return clean(row.get(cols[key])) if cols.get(key) else ""

    t_str, t_num = parse_level(get("t_lvl"))
    p_str, p_num = parse_level(get("p_lvl"))
    diff_raw = split_codes(get("diff"))
    t_raw = split_codes(get("t_fn"))
    p_raw = split_codes(get("p_fn"))

    o = {
        "session": get("session"),
        "student": get("student"),
        "class": get("class"),
        "component": get("comp") or "Unspecified Component",
        "init": get("init"),
        "note": get("notes"),
        "diff_raw": diff_raw,
        "diff_codes": sorted({c for c in diff_raw if c in DIFF_LABELS}),
        "t_str": t_str, "t_num": t_num,
        "p_str": p_str, "p_num": p_num,
        "t_funcs_raw": t_raw, "p_funcs_raw": p_raw,
        "t_funcs": [f for f in dict.fromkeys(t_raw) if f in FUNC_LABELS],
        "p_funcs": [f for f in dict.fromkeys(p_raw) if f in FUNC_LABELS],
        "t_resp": get("t_resp").upper(),
        "p_resp": get("p_resp").upper(),
    }
    o["t_event"] = t_num in (1, 2)
    o["p_event"] = p_num in (1, 2, 3)
    o["has_help"] = (t_num is not None and t_num >= 1) or (p_num is not None and p_num >= 1)
    o["any_no"] = t_str == "NO" or p_str == "NO"
    o["init_recorded"] = o["init"] in ("0", "1", "2")

    # Assistance status for the opportunity (same rule as the first version of the script)
    if o["t_event"] or o["p_event"]:
        o["assist_status"] = "assist"
    elif (t_str == "NO" and p_str in {"0", "NO", ""}) or (p_str == "NO" and t_str in {"0", "NO", ""}):
        o["assist_status"] = "unable"
    else:
        o["assist_status"] = "none"

    # Difficulty status: the old "unsupported" is now split in two.
    if not o["diff_codes"]:
        o["diff_status"] = None
    elif o["has_help"]:
        o["diff_status"] = "supported"
    elif o["any_no"]:
        o["diff_status"] = "not_judged"   # no help recorded, but a support level was NO
    else:
        o["diff_status"] = "no_help"      # both support levels were 0
    return o


def read_opportunities(csv_path: Path):
    with csv_path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
        fieldnames = reader.fieldnames or []
    cols = build_columns(fieldnames)
    opps = [build_opportunity(r, cols) for r in rows]
    excluded = 0
    if CONSENTED_STUDENTS is not None:
        kept = [o for o in opps if o["student"] in CONSENTED_STUDENTS]
        excluded = len(opps) - len(kept)
        opps = kept
    return opps, excluded, cols


# ----------------------------------------------------------------------
# Step 2: count things (works on any group of opportunities)
# ----------------------------------------------------------------------
def summarize(opps: list) -> dict:
    t_events = [o for o in opps if o["t_event"]]
    p_events = [o for o in opps if o["p_event"]]
    diff_opps = [o for o in opps if o["diff_codes"]]

    t_resp = Counter(classify_response(o["t_resp"]) for o in t_events)
    p_resp = Counter(classify_response(o["p_resp"]) for o in p_events)
    observed = sum(t_resp[k] + p_resp[k] for k in ("completed", "partial", "not_completed"))

    code_events = {c: [o for o in diff_opps if c in o["diff_codes"]] for c in DIFF_LABELS}
    code_counts = Counter({c: len(v) for c, v in code_events.items() if v})
    code_sessions = {c: {o["session"] for o in v if o["session"]} for c, v in code_events.items()}

    t_funcs = Counter(f for o in t_events for f in o["t_funcs"])
    p_funcs = Counter(f for o in p_events for f in o["p_funcs"])

    return {
        "opps": opps,
        "n": len(opps),
        "init_counts": Counter(o["init"] if o["init"] else "Not Recorded" for o in opps),
        "init_recorded": sum(1 for o in opps if o["init_recorded"]),
        "any_no": sum(1 for o in opps if o["any_no"]),
        "t_no": sum(1 for o in opps if o["t_str"] == "NO"),
        "p_no": sum(1 for o in opps if o["p_str"] == "NO"),
        "t_lvl_counts": Counter(o["t_str"] for o in opps),
        "p_lvl_counts": Counter(o["p_str"] for o in opps),
        "assist": sum(1 for o in opps if o["assist_status"] == "assist"),
        "no_assist": sum(1 for o in opps if o["assist_status"] == "none"),
        "unable": sum(1 for o in opps if o["assist_status"] == "unable"),
        "t_events": t_events,
        "p_events": p_events,
        "t_count": len(t_events),
        "p_count": len(p_events),
        "t_only": sum(1 for o in opps if o["t_event"] and not o["p_event"]),
        "p_only": sum(1 for o in opps if o["p_event"] and not o["t_event"]),
        "both": sum(1 for o in opps if o["t_event"] and o["p_event"]),
        "t_funcs": t_funcs,
        "p_funcs": p_funcs,
        "t_init2": sum(1 for o in t_events if o["init"] == "2"),
        "p_init2": sum(1 for o in p_events if o["init"] == "2"),
        "t_resp": t_resp,
        "p_resp": p_resp,
        "resp_completed": t_resp["completed"] + p_resp["completed"],
        "resp_observed": observed,
        "resp_not_observed": t_resp["not_observed"] + p_resp["not_observed"],
        "resp_incomplete": sum(t_resp[k] + p_resp[k] for k in ("partial", "not_completed")),
        "peer_level_3": sum(1 for o in opps if o["p_num"] == 3),
        "diff_opps": diff_opps,
        "diff_events": len(diff_opps),
        "diff_supported": sum(1 for o in diff_opps if o["diff_status"] == "supported"),
        "diff_no_help": sum(1 for o in diff_opps if o["diff_status"] == "no_help"),
        "diff_not_judged": sum(1 for o in diff_opps if o["diff_status"] == "not_judged"),
        "code_events": code_events,
        "code_counts": code_counts,
        "code_sessions": code_sessions,
        "diff_students": {o["student"] for o in diff_opps if o["student"]},
    }


def qualifying_code(s: dict):
    """A code gets an interpretation only if it is predominant (more than half, no tie,
    at least the minimum number of events) and recurring (in enough sessions). Never O."""
    d_total = s["diff_events"]
    if d_total < MIN_DIFF_EVENTS_FOR_INTERPRETATION:
        return None
    counts = s["code_counts"]
    max_cnt = max(counts.values(), default=0)
    top_codes = [c for c, cnt in counts.items() if cnt == max_cnt]
    if len(top_codes) == 1 and max_cnt > d_total / 2.0:
        code = top_codes[0]
        if code != "O" and len(s["code_sessions"][code]) >= MIN_SESSIONS_FOR_RECURRENCE:
            return code
    return None


def format_func_list(counter: Counter) -> str:
    if not counter:
        return "none marked"
    return ", ".join(f"{FUNC_LABELS[k]} in {v}" for k, v in counter.most_common() if k in FUNC_LABELS)


# ----------------------------------------------------------------------
# Step 3: write the report, one section per teacher question
# ----------------------------------------------------------------------
# ----------------------------------------------------------------------
# Coverage labels, possible ranges, and reading keys
# ----------------------------------------------------------------------
def cov_label(x, n):
    if n <= 0:
        return "n/a"
    share = x / n
    if share >= COVERAGE_HIGH:
        return "High"
    if share >= COVERAGE_PARTIAL:
        return "Partial"
    return "Low"


def cov_cell(x, n):
    return f"{x} of {n} ({cov_label(x, n)})"


def cov_cell_pct(x, n):
    share = pct(x, n).strip()
    label = cov_label(x, n)
    return f"{x} of {n} ({share[1:-1]}, {label})" if share else f"{x} of {n} ({label})"


def coverage_triplet(s):
    """(initial performance recorded, teacher level judged, peer level judged, n)"""
    n = s["n"]
    return s["init_recorded"], n - s["t_no"], n - s["p_no"], n


def possible_ranges(s):
    """What each count could have been if every opportunity that could not be observed had counted."""
    n = s["n"]
    return {
        "diff": (s["diff_events"], s["diff_events"] + (n - s["init_recorded"])),
        "teacher": (s["t_count"], s["t_count"] + s["t_no"]),
        "peer": (s["p_count"], s["p_count"] + s["p_no"]),
    }


def rng_text(lo, hi):
    return str(lo) if lo == hi else f"{lo} to {hi}"


def range_cell(obs, rng, n):
    lo, hi = rng
    if lo == hi:
        return f"{obs} of {n} (none unobserved)"
    return f"{obs} of {n} (possible range {lo} to {hi})"


def change_text(ra, rb, a, b):
    lo1, hi1 = ra
    lo2, hi2 = rb
    if lo2 > hi1:
        return f"Higher in {b}, under any assumption ({lo2} is above the most {a} could have had, {hi1})"
    if hi2 < lo1:
        return f"Lower in {b}, under any assumption ({hi2} is below the fewest {a} could have had, {lo1})"
    return f"Cannot tell: the ranges overlap ({a}: {rng_text(lo1, hi1)}; {b}: {rng_text(lo2, hi2)})"


READING_KEYS = {
    2: {
        "shows": "The kinds of observable difficulty recorded in each component.",
        "read": ("Compare the codes across components. U: the student's action did not match what was asked, or the "
                 "student showed they did not know what to do. P: the student was out of step with the routine's order "
                 "or turns. E: no task-related behavior after peers had started. O: unclear; see the observer notes. "
                 "A code is interpreted only if the component has at least 4 difficulty events, the code is in more than "
                 "half of them with no tie, and it appears in at least 2 sessions."),
        "cannot": "Why a difficulty occurred, including whether wording, language, prior knowledge, memory, or the "
                  "structure of the routine contributed.",
    },
    3: {
        "shows": "Who helped, how often, and what the help was directed at.",
        "read": ("Teacher help and peer help are counted separately, out of the opportunities where each could be judged. "
                 "A function letter records what the helper said or did, so the letters marked show which part of the "
                 "routine the help was about. Compare the components."),
        "cannot": "Whether help was needed, or whether it worked. A level of 0 means no help was seen, not that none happened after the observer moved on.",
    },
    4: {
        "shows": "What the student did after help was recorded.",
        "read": ("A response of 2 means the expected action was completed as specified, 1 partly, and 0 not completed. "
                 "Teacher rows and peer rows are different events, so these counts are not a comparison of how well each "
                 "kind of help works."),
        "cannot": "Whether the help caused the response, or how much help was needed. What followed a difficulty that had no help is not recorded in any field.",
    },
    5: {
        "shows": "The same counts split by session.",
        "read": ("Compare across a row, from the first session to the last. The range in brackets is what the count "
                 "could have been if every opportunity that could not be observed had counted. When the ranges of two "
                 "sessions overlap, the data cannot show a change between them."),
        "cannot": "Learning or fading of support. The question changes from session to session.",
    },
    6: {
        "shows": "Whether the difficulty events came from many students or a few.",
        "read": ("Counts only, with no student codes. If a few students account for more than half of the events, the "
                 "pattern may belong to those students or their pairings as much as to the routine. For example (not "
                 "your data): if 2 of 10 students accounted for 30 of 40 events, the difficulty may be about those two "
                 "students, or about who works with whom, more than about the routine itself."),
        "cannot": "Who the students are, or why.",
    },
    8: {
        "shows": "The observer's notes, as written.",
        "read": ("Notes on difficulty events come first. Notes on opportunities with no difficulty coded follow; these "
                 "often describe pace, strengths, or helping others. Notes may include the observer's own reading."),
        "cannot": "Nothing here is coded or analyzed. The notes are for the reader to review.",
    },
}


def reading_key(num):
    k = READING_KEYS[num]
    return [f"* **What this shows:** {k['shows']}", f"* **How to read it:** {k['read']}",
            f"* **What it cannot tell you:** {k['cannot']}", ""]


# ----------------------------------------------------------------------
# Sections 1-8
# ----------------------------------------------------------------------
def section_how_to_read(selected):
    lines = [
        "## How to read this report",
        "",
        "Each section answers one question a teacher can ask. Read section 1 first, because it shows how much of "
        "the routine could be observed, and every count depends on that. Each section starts with its purpose, weight, "
        "and risk, and has a short key: what it shows, how to read it, and what it cannot tell you. "
        "Percentages appear only in sentences, and only when the total is 20 or more. Tables show counts. "
        "Data checks for the researcher are in a separate file.",
        "",
        "**What 0, NO, and Not Recorded mean.** Three different things can go unseen, and the report keeps them apart.",
        "",
        "* **Initial performance Not Recorded:** the first attempt was not seen, so it is not known whether there was a "
        "difficulty. Section 1 counts these.",
        "* **Support level NO:** whether that source (teacher or peer) helped could not be seen or judged. Section 1 counts "
        "these, and they widen the possible ranges.",
        "* **Response After Support NO:** help was seen, but not what followed it. Section 4 counts these.",
        "",
        "A support level of **0** means that source was seen and gave no help. So \"no help recorded\" means no help was "
        "seen. It does not show that nobody helped after the observer moved on. When a difficulty had no help, no field "
        "records whether it was resolved or whether the observer left before it ended, so the report cannot separate "
        "those cases. The observer's notes (section 8) may.",
        "",
        "| # | Question | Purpose | Weight |",
        "|---|---|---|---|",
    ]
    for num in selected:
        title, _ = SECTION_INFO[num]
        purpose, weight, _risk = SECTION_META[num]
        lines.append(f"| {num} | {title} | {purpose} | {weight} |")
    lines.append("")
    return lines


def low_cells(comp_sess_s, comps, sessions):
    out = []
    for comp in comps:
        for sess in sessions:
            s = comp_sess_s[(comp, sess)]
            p, t, pe, n = coverage_triplet(s)
            if "Low" in (cov_label(p, n), cov_label(t, n), cov_label(pe, n)):
                out.append(f"{comp} in {sess} (initial performance {p} of {n}, teacher support {t} of {n}, "
                           f"peer support {pe} of {n})")
    return out


def section_coverage(all_s, sess_s, comp_s, comp_sess_s, comps, sessions):
    hi, lo = int(round(COVERAGE_HIGH * 100)), int(round(COVERAGE_PARTIAL * 100))
    lines = ["## 1. Can I trust this record? (coverage)", ""]
    lines.append(
        "* **What this shows:** how much of the routine could be observed. Coverage is counted three ways: opportunities "
        "where **initial performance** was recorded, and opportunities where the **teacher support** level and the "
        "**peer support** level could be judged (not NO). NO means the observer could not observe or judge. It does not "
        "mean nothing happened."
    )
    lines.append(
        f"* **How to read it:** the labels are conventions set in the script. High is {hi}% or more, Partial is {lo}% to "
        f"just under {hi}%, and Low is under {lo}%. They describe the record. They do not rule any count out. "
        "A count from a Low cell describes only the part that could be seen; section 5 shows how far the unobserved "
        "opportunities could change each count."
    )
    lines.append("* **What it cannot tell you:** what happened in the opportunities that could not be observed.")
    lines.append("")
    p, t, pe, n = coverage_triplet(all_s)
    lines.append(f"* Overall: initial performance recorded in {cov_cell_pct(p, n)}; teacher support judged in "
                 f"{cov_cell_pct(t, n)}; peer support judged in {cov_cell_pct(pe, n)}.")
    lines.append("")

    def table(first, groups):
        out = [f"| {first} | Initial performance recorded | Teacher support judged | Peer support judged |", "|---|---|---|---|"]
        for name, s in groups:
            p, t, pe, n = coverage_triplet(s)
            out.append(f"| {name} | {cov_cell(p, n)} | {cov_cell(t, n)} | {cov_cell(pe, n)} |")
        out.append("")
        return out

    lines.extend(table("Session", [(x, sess_s[x]) for x in sessions]))
    lines.extend(table("Component", [(c, comp_s[c]) for c in comps]))
    lows = low_cells(comp_sess_s, comps, sessions)
    if lows:
        lines.append(f"* Low coverage in at least one measure: {and_join(lows)}.")
    else:
        lines.append("* No component and session had Low coverage on any measure.")
    lines.append("")
    return lines


def section_difficulty(comp_s, comps, n_students):
    lines = ["## 2. Where do students struggle?", ""]
    lines.extend(reading_key(2))
    for comp in comps:
        s = comp_s[comp]
        d_c = s["code_counts"]
        lines.append(f"### {comp}")
        steps = COMPONENT_STEPS.get(comp)
        if steps:
            lines.append("* **What this component asks of students:** "
                         + " ".join(f"({i}) {t}" for i, t in enumerate(steps, start=1)))
        lines.append(f"* **Coverage:** initial performance was recorded in {s['init_recorded']} of {s['n']}{pct(s['init_recorded'], s['n'])} opportunities "
                     f"({cov_label(s['init_recorded'], s['n'])} coverage).")
        lines.append(
            f"* **What was recorded:** {s['diff_events']} of {s['n']}{pct(s['diff_events'], s['n'])} opportunities were difficulty events "
            f"({s['diff_supported']} followed by help, {s['diff_no_help']} with no help recorded, "
            f"{s['diff_not_judged']} with support not judged): "
            f"{DIFF_LABELS['U']} in {d_c.get('U', 0)}, {DIFF_LABELS['P']} in {d_c.get('P', 0)}, "
            f"{DIFF_LABELS['E']} in {d_c.get('E', 0)}, {DIFF_LABELS['O']} in {d_c.get('O', 0)}. "
            f"Difficulty events were recorded for {len(s['diff_students'])} of {n_students} focal students "
            "(events carrying more than one code are counted under each code present)."
        )
        code = qualifying_code(s)
        if code:
            lines.append(
                f"* **Possible interpretation:** {cap_first(DIFF_LABELS[code])} was recorded in {d_c[code]} of "
                f"{s['diff_events']} difficulty events during {comp}, in {len(s['code_sessions'][code])} of "
                f"{len({o['session'] for o in s['opps']})} sessions. This may indicate that {DIFF_PLAIN_DESC[code]} "
                f"was a recurring source of difficulty in {comp} during these observations."
            )
            if steps:
                lines.append("* **Check against your notes:** do the observer notes place the difficulty at one of the "
                             "steps listed above? (See section 8.)")
            else:
                lines.append(f"* **Check against your notes:** which part of {comp} do the observer notes place the "
                             "difficulty in? (See section 8.)")
        else:
            lines.append(
                "* **Counts only:** no single difficulty code met both the predominance (more than half of difficulty "
                f"events, no tie, minimum {MIN_DIFF_EVENTS_FOR_INTERPRETATION} events) and recurrence (in at least "
                f"{MIN_SESSIONS_FOR_RECURRENCE} sessions) conditions in {comp}."
            )
        if s["peer_level_3"] > 0:
            lines.append(
                f"* In {s['peer_level_3']} of {s['n']} opportunities in {comp}, peer support level 3 was recorded, "
                "meaning a peer completed a substantial part on the student's behalf; the student's independent "
                "performance may not be fully reflected in the response recorded."
            )
        lines.append("")
    lines.append("### Limits (apply to every component above)")
    lines.append(
        "* These records describe observable behavior. They do not establish why a difficulty occurred, including whether "
        "wording, language, prior knowledge, memory, or the structure of the routine contributed."
    )
    lines.append("* Other or unclear (O) is not interpreted; see the observer notes (section 8).")
    lines.append(
        "* No help recorded means both support levels were 0. These records do not show whether help was needed, not "
        "noticed, or not requested. Support not judged means no help was recorded and at least one support level was NO. "
        "These records do not show whether help occurred."
    )
    lines.append("")
    return lines


def section_support(all_s, comp_s, comps):
    lines = ["## 3. What help happened, and from whom?", ""]
    lines.extend(reading_key(3))
    lines.append(
        "A support event is a teacher support row at level 1 or 2, or a peer support row at level 1 to 3."
    )
    lines.append("")

    def block(label, s):
        tj, pj = s["n"] - s["t_no"], s["n"] - s["p_no"]
        return [
            f"* **{label}:** teacher support was recorded in {s['t_count']} of {tj}{pct(s['t_count'], tj)} opportunities where the teacher "
            f"level could be judged, and peer support in {s['p_count']} of {pj}{pct(s['p_count'], pj)} where the peer level could be judged. "
            f"In {s['t_only']} opportunities only the teacher helped, in {s['p_only']} only a peer helped, and in "
            f"{s['both']} both did.",
            f"  * Support functions marked, by source: among {s['t_count']} teacher support events, "
            f"{format_func_list(s['t_funcs'])}; among {s['p_count']} peer support events, "
            f"{format_func_list(s['p_funcs'])}.",
            f"  * Initial performance was already 2 in {s['t_init2']} of {s['t_count']} teacher support events "
            f"and in {s['p_init2']} of {s['p_count']} peer support events.",
        ]

    lines.extend(block("All components", all_s))
    for comp in comps:
        lines.extend(block(comp, comp_s[comp]))
    multi = (sum(1 for o in all_s["t_events"] if len(o["t_funcs"]) >= 3)
             + sum(1 for o in all_s["p_events"] if len(o["p_funcs"]) >= 3))
    total_events = all_s["t_count"] + all_s["p_count"]
    lines.append("")
    lines.append(
        "* Functions are counted once for every letter marked, so a support event with three letters counts under "
        f"three functions. {multi} of {total_events}{pct(multi, total_events)} support events had three or more letters marked."
    )
    ranked = sorted(comps, key=lambda c: comp_s[c]["assist"], reverse=True)
    top, bottom = ranked[0], ranked[-1]
    if comp_s[top]["assist"] - comp_s[bottom]["assist"] >= MIN_ASSIST_GAP_BETWEEN_COMPONENTS:
        lines.append(
            f"* More help was recorded in {top} ({comp_s[top]['assist']} of {comp_s[top]['n']} opportunities) than in "
            f"{bottom} ({comp_s[bottom]['assist']} of {comp_s[bottom]['n']}). The steps of each component are listed in "
            "section 2."
        )
    lines.append("")
    return lines


def incomplete_followup_parts(comp_s, comps):
    flagged = [c for c in comps if comp_s[c]["resp_incomplete"] >= MIN_INCOMPLETE_FOR_FOLLOWUP_QUESTION]
    if not flagged:
        return None
    counts = and_join(f"{c} ({comp_s[c]['resp_incomplete']} of {comp_s[c]['resp_observed']})" for c in flagged)
    return (f"Help was followed by partial or no completion in {counts} support events with an observed response.",
            "What remained unfinished after help? Do your notes name the same step each time?")


def incomplete_followup_text(comp_s, comps):
    parts = incomplete_followup_parts(comp_s, comps)
    return None if parts is None else f"{parts[0]} {parts[1]}"


def section_response(all_s, comp_s, comps):
    lines = ["## 4. What followed the help?", ""]
    lines.extend(reading_key(4))
    lines.append("| | Teacher support events | Peer support events | Completed (2) | Partly (1) | Not completed (0) | Could not observe (NO) |")
    lines.append("|---|---|---|---|---|---|---|")

    def row(label, s):
        t, p = s["t_resp"], s["p_resp"]
        def cell(key):
            return f"teacher {t[key]}; peer {p[key]}"
        return (f"| {label} | {s['t_count']} | {s['p_count']} | {cell('completed')} | {cell('partial')} | "
                f"{cell('not_completed')} | {cell('not_observed')} |")

    lines.append(row("All components", all_s))
    for comp in comps:
        lines.append(row(comp, comp_s[comp]))
    lines.append("")
    lines.append(
        f"* Across all components, the expected action was completed in {all_s['resp_completed']} of "
        f"{all_s['resp_observed']}{pct(all_s['resp_completed'], all_s['resp_observed'])} support events with an observed response "
        f"({all_s['resp_not_observed']} could not be observed)."
    )
    for comp in comps:
        s = comp_s[comp]
        lines.append(
            f"* {comp}: completed in {s['resp_completed']} of {s['resp_observed']} support events with an observed "
            f"response ({s['resp_not_observed']} could not be observed)."
        )
    follow = incomplete_followup_text(comp_s, comps)
    if follow:
        lines.append(f"* {follow}")
    lines.append("")
    return lines


def session_table(label, group, sessions):
    lines = [f"**{label}**", ""]
    lines.append("| Measure | " + " | ".join(sessions) + " |")
    lines.append("|---|" + "---|" * len(sessions))

    def row(name, fn):
        return f"| {name} | " + " | ".join(fn(group[x]) for x in sessions) + " |"

    lines.append(row("Opportunities with initial performance recorded", lambda s: f"{s['init_recorded']} of {s['n']}"))
    lines.append(row("Opportunities with at least one NO entry", lambda s: f"{s['any_no']} of {s['n']}"))
    lines.append(row("Difficulty events", lambda s: range_cell(s["diff_events"], possible_ranges(s)["diff"], s["n"])))
    for code in ("U", "P", "E", "O"):
        if any(group[x]["code_counts"].get(code, 0) for x in sessions):
            lines.append(row(
                f"Of the difficulty events, those with {DIFF_LABELS[code]}",
                lambda s, c=code: f"{s['code_counts'].get(c, 0)} of {s['diff_events']}",
            ))
    lines.append(row("Teacher support events", lambda s: range_cell(s["t_count"], possible_ranges(s)["teacher"], s["n"])))
    lines.append(row("Peer support events", lambda s: range_cell(s["p_count"], possible_ranges(s)["peer"], s["n"])))
    lines.append(row("Expected action completed after support (of observed responses)",
                     lambda s: f"{s['resp_completed']} of {s['resp_observed']}"))
    lines.append(row("Responses that could not be observed (NO)", lambda s: f"{s['resp_not_observed']}"))
    lines.append("")
    return lines


def change_table(sess_s, sessions):
    pairs = list(zip(sessions[:-1], sessions[1:]))
    lines = ["**Can the change between sessions be seen?**", ""]
    if not pairs:
        lines.append("Only one session is available, so no comparison is possible.")
        lines.append("")
        return lines
    lines.append("| Measure | " + " | ".join(f"{a} to {b}" for a, b in pairs) + " |")
    lines.append("|---|" + "---|" * len(pairs))
    for key, name in (("diff", "Difficulty events"), ("teacher", "Teacher support events"), ("peer", "Peer support events")):
        cells = [change_text(possible_ranges(sess_s[a])[key], possible_ranges(sess_s[b])[key], a, b) for a, b in pairs]
        lines.append(f"| {name} | " + " | ".join(cells) + " |")
    lines.append("")
    lines.append(
        "A change is called higher or lower only when the possible ranges of the two sessions do not overlap. "
        "Otherwise the counts alone cannot show whether anything changed."
    )
    lines.append("")
    return lines


def section_sessions(sess_s, comp_sess_s, comps, sessions):
    lines = ["## 5. Did it change across sessions?", ""]
    lines.extend(reading_key(5))
    lines.append(
        "* **Reading guide.** This routine repeats the same structure with new content in each session. A pattern that "
        "recurs across sessions may point to the structure of the routine or to stable features of the students, and "
        "section 6 helps tell these apart. A pattern that appears in only one session may point to that session's content "
        "or conditions. These are ways to read the counts, not findings."
    )
    lines.append("")
    lines.extend(session_table("All components together", sess_s, sessions))
    lines.extend(change_table(sess_s, sessions))

    def pairs(key):
        return [(sess_s[x][key], sess_s[x]["n"]) for x in sessions]

    lines.append(f"* Difficulty events were recorded in {by_session_phrase(sessions, pairs('diff_events'), 'opportunities', True)}.")
    lines.append(
        f"* Teacher support events were recorded in {by_session_phrase(sessions, pairs('t_count'), 'opportunities', True)}. "
        f"Peer support events were recorded in {by_session_phrase(sessions, pairs('p_count'), 'opportunities', True)}."
    )
    comp_pairs = [(sess_s[x]["resp_completed"], sess_s[x]["resp_observed"]) for x in sessions]
    lines.append(
        "* The expected action was completed after support in "
        f"{by_session_phrase(sessions, comp_pairs, 'support events with an observed response', True)}."
    )
    lines.append("")
    for comp in comps:
        group = {x: comp_sess_s[(comp, x)] for x in sessions}
        lines.extend(session_table(comp, group, sessions))
    return lines


def spread_info(opps, all_s, n_students):
    diff_by = Counter(o["student"] for o in opps if o["diff_codes"])
    sup_by = Counter()
    for o in opps:
        sup_by[o["student"]] += int(o["t_event"]) + int(o["p_event"])
    r = ceil(n_students / 3)
    d = all_s["diff_events"]
    top_diff = sum(v for _, v in diff_by.most_common(r))
    z = all_s["t_count"] + all_s["p_count"]
    top_sup = sum(v for _, v in sup_by.most_common(r))
    return {"k": len(diff_by), "r": r, "d": d, "top_diff": top_diff, "z": z, "top_sup": top_sup,
            "flag": bool(d) and top_diff * 2 > d}


def section_spread(opps, all_s, n_students):
    lines = ["## 6. Is it a few students or many?", ""]
    lines.extend(reading_key(6))
    sp = spread_info(opps, all_s, n_students)
    lines.append(
        f"* Difficulty events were recorded for {sp['k']} of {n_students} focal students. The {sp['r']} focal students "
        f"with the most difficulty events (one third of {n_students}, rounded up) accounted for {sp['top_diff']} of "
        f"{sp['d']}{pct(sp['top_diff'], sp['d'])} difficulty events."
    )
    lines.append(
        f"* The {sp['r']} focal students with the most support events (teacher and peer together) accounted for "
        f"{sp['top_sup']} of {sp['z']}{pct(sp['top_sup'], sp['z'])} support events."
    )
    if sp["flag"]:
        lines.append(
            "* A small number of focal students account for more than half of the difficulty events. Is this a feature "
            "of the routine (spread across students) or of particular students or pairings? "
            "Check the observer notes for who and with whom."
        )
    lines.append("")
    return lines


def section_notes(opps, comps):
    lines = ["## 8. Observer notes", ""]
    lines.extend(reading_key(8))

    def group(title, rows):
        out = [f"### {title}", ""]
        if not rows:
            out += ["No notes.", ""]
            return out
        for comp in comps:
            items = [o for o in rows if o["component"] == comp]
            if not items:
                continue
            items.sort(key=lambda o: (natural_key(o["session"]), natural_key(o["student"])))
            out.append(f"**{comp}**")
            out.append("")
            for o in items:
                codes = ",".join(o["diff_codes"]) if o["diff_codes"] else "none"
                out.append(f"* {o['student']} ({o['session']}; difficulty codes: {codes}): {o['note']}")
            out.append("")
        return out

    noted = [o for o in opps if o["note"]]
    lines.extend(group("Notes on difficulty events", [o for o in noted if o["diff_codes"]]))
    lines.extend(group("Notes on opportunities with no difficulty coded", [o for o in noted if not o["diff_codes"]]))
    return lines


def section_header(opps, sessions, students, csv_name, excluded, all_s):
    lines = [f"# {REPORT_TITLE}", ""]
    lines.append(
        f"**Dataset scope:** {len(opps)} opportunities across {len(sessions)} sessions "
        f"({', '.join(sessions) or 'N/A'}) and {len(students)} focal students "
        f"({', '.join(students) or 'N/A'}) from `{csv_name}`."
    )
    if excluded:
        lines.append(f"**Consent gate:** {excluded} rows were left out because the student is not on the consent list.")
    p, t, pe, n = coverage_triplet(all_s)
    lines.append(f"**Report version:** {SCRIPT_VERSION} (generate_qod_report_{SCRIPT_VERSION}.py).")
    lines.append(f"**Coverage:** initial performance recorded in {cov_cell_pct(p, n)}; teacher support judged in "
                 f"{cov_cell_pct(t, n)}; peer support judged in {cov_cell_pct(pe, n)}. See section 1.")
    if SESSIONS_PRACTICED_BEFORE_RECORDING is not None:
        lines.append(f"**Routine practice:** the routine was practiced for {SESSIONS_PRACTICED_BEFORE_RECORDING} sessions "
                     "before recording began (entered by the researcher in the script settings). QOD is intended for a "
                     "routine that has been modeled and practiced before recording. This report assumes that and does "
                     "not check it.")
    lines.append(
        "**Units:** An *opportunity* is one focal student in one component and one session. "
        "A *difficulty event* is an opportunity with at least one difficulty code. "
        "A *support event* is a teacher support row at level 1 or 2, or a peer support row at level 1 to 3. "
        "A difficulty event is *followed by help* if either support level is 1 or higher; it has *no help recorded* "
        "if both support levels are 0; and *support not judged* means no help was recorded and at least one support "
        "level was NO."
    )
    lines.append("")
    return lines


def coverage_gaps(comp_sess_s, comps, sessions):
    gaps = []
    for comp in comps:
        for sess in sessions:
            s = comp_sess_s[(comp, sess)]
            if s["any_no"] >= MIN_NO_FOR_COVERAGE_QUESTION:
                gaps.append(f"{comp} in {sess}: {s['any_no']} of {s['n']} opportunities had a NO entry "
                            f"(initial performance recorded in {s['init_recorded']}, teacher level judged in "
                            f"{s['n'] - s['t_no']}, peer level judged in {s['n'] - s['p_no']})")
    return gaps


def section_questions(opps, all_s, comp_s, comps, n_students):
    lines = ["## 7. Questions to consider", ""]
    lines.append(
        "These are the most important questions raised by this report, gathered in one place so you do not have to "
        "look through every section. They are for you to think about when you read the data. "
        "They do not ask you to change how you run QOD."
    )
    lines.append("")
    patterns = []
    for comp in comps:
        s_ = comp_s[comp]
        code = qualifying_code(s_)
        if code:
            patterns.append((s_["code_counts"][code], comps.index(comp), comp, code))
    patterns.sort(key=lambda x: (-x[0], x[1]))

    def pattern_item(label, item):
        cnt, _, comp, code = item
        s_ = comp_s[comp]
        total_sess = len({o["session"] for o in s_["opps"]})
        name = DIFF_LABELS[code].rsplit(" (", 1)[0]
        head = (f"In {comp}, {cnt} of {s_['diff_events']}{pct(cnt, s_['diff_events'])} difficulty events were coded "
                f"{code} ({name}), and {code} appeared in {len(s_['code_sessions'][code])} of {total_sess} sessions.")
        steps = COMPONENT_STEPS.get(comp)
        if steps:
            steps_text = " ".join(f"({i}) {t}" for i, t in enumerate(steps, start=1))
            question = (f"Do your notes on these events say which step of {comp} the student struggled with? "
                        f"The steps are: {steps_text}")
        else:
            question = f"Do your notes on these events say which part of {comp} the student struggled with?"
        notes = [o for o in s_["code_events"][code] if o["note"]]
        notes.sort(key=lambda o: (natural_key(o["session"]), natural_key(o["student"])))
        return {"label": label, "head": head, "question": question, "notes": notes}

    slots = []
    if patterns:
        slots.append(pattern_item("Most frequent recurring difficulty", patterns[0]))
    sp = spread_info(opps, all_s, n_students)
    if sp["flag"]:
        slots.append({
            "label": "Spread",
            "head": (f"{sp['top_diff']} of {sp['d']}{pct(sp['top_diff'], sp['d'])} difficulty events came from "
                     f"{sp['r']} of {n_students} focal students."),
            "question": ("Is the difficulty more about the routine (spread across many students) or about particular "
                         "students or pairings? Your notes in section 8 may say who sat or worked with whom."),
            "notes": None,
        })
    extras = [pattern_item("Another recurring difficulty", p) for p in patterns[1:]]
    follow = incomplete_followup_parts(comp_s, comps)
    if follow:
        extras.append({"label": "After help", "head": follow[0], "question": follow[1], "notes": None})
    for item in extras:
        if len(slots) >= 3:
            break
        slots.append(item)
    slots = slots[:3]
    if not slots:
        lines.append("The fixed rules raised no questions for this data.")
    for i, item in enumerate(slots, start=1):
        lines.append(f"* **{i}. {item['label']}.** {item['head']}")
        lines.append(f"  * **Question:** {item['question']}")
        if item["notes"] is not None:
            if item["notes"]:
                lines.append(f"  * **Your notes on these events ({len(item['notes'])}), as recorded:**")
                for o in item["notes"]:
                    lines.append(f"  * {o['student']} ({o['session']}): {o['note']}")
            else:
                lines.append("  * **Your notes on these events:** none were recorded.")
        lines.append("")
    lines.append(
        "*How these were chosen:* a fixed order, at most three. First the recurring difficulty with the most events. "
        "Then a concentration in a few students, if there is one. Any empty place is filled by the next recurring "
        "difficulty, then by what remained unfinished after help."
    )
    lines.append("")
    return lines


def run_data_checks(opps):
    """Entries that may need a second look. The report counts them exactly as recorded."""
    flags = []
    for o in opps:
        where = f"{o['student']} ({o['session']}, {o['component']})"
        for who, lvl_str, lvl_num, raw, resp in (
            ("teacher", o["t_str"], o["t_num"], o["t_funcs_raw"], o["t_resp"]),
            ("peer", o["p_str"], o["p_num"], o["p_funcs_raw"], o["p_resp"]),
        ):
            shown = resp.title() if resp else "blank"
            if lvl_num is not None and lvl_num >= 1 and not raw:
                flags.append((where, f"{who} support level is {lvl_str}, but no support function letter is marked "
                                     "(fine if you saw the help but could not tell what it was about)."))
            if raw and lvl_num == 0:
                flags.append((where, f"{who} support level is 0 (no help was given), but support function letters are marked: "
                                     f"{','.join(raw)}. A function letter records what help was about, so leave it blank when "
                                     "no help was given. The difficulty belongs in Observable Difficulty."))
            elif raw and lvl_str == "NO":
                flags.append((where, f"{who} support level is NO (help could not be judged), but support function letters are "
                                     f"marked: {','.join(raw)}. Leave the function blank (the difficulty belongs in Observable Difficulty), or change the level if you did see the help."))
            if lvl_str == "NO" and resp != "NO":
                flags.append((where, f"{who} support level is NO, but the response after support is {shown}. Loop is only for "
                                     "support level 0. If you saw no help from this source, the level should be 0 (response Loop, "
                                     "function blank). If you could not tell, keep NO and set the response to NO."))
            elif lvl_num is not None and lvl_num >= 1 and resp == "LOOP":
                flags.append((where, f"{who} support level is {lvl_str}, but the response is Loop. Loop is only for support level 0."))
            unknown = [f for f in raw if f not in FUNC_LABELS]
            if unknown:
                flags.append((where, f"{who} support function letters not recognized: {','.join(unknown)}."))
        if (o["t_event"] or o["p_event"]) and not o["diff_codes"]:
            flags.append((where, "support was recorded, but no difficulty code is marked."))
        if not o["init_recorded"] and (o["t_str"] != "NO" or o["p_str"] != "NO"):
            flags.append((where, "initial performance is Not Recorded, so both support levels should be NO "
                                 f"(teacher is {o['t_str'] or 'blank'}, peer is {o['p_str'] or 'blank'}). "
                                 "If the student was absent or not observed, record NO and say so in the notes."))
        unknown_d = [c for c in o["diff_raw"] if c not in DIFF_LABELS]
        if unknown_d:
            flags.append((where, f"difficulty code letters not recognized: {','.join(unknown_d)}."))
    flags.sort(key=lambda f: natural_key(f[0]))
    return flags



FOOTER = (
    "**Footer:** This report presents descriptive observations from a small focal sample. "
    "Observations were recorded live by the teacher-researcher, as the only observer, and were not independently "
    "checked for inter-rater agreement. Recorded events do not necessarily represent different students. "
    "Performance, support, and response ratings are reported as separate ordinal categories and are not combined "
    "into averages or composite scores. Thresholds are reporting conventions, not statistical tests. "
    "Observed patterns do not establish the causes of student actions or difficulties."
)



# ----------------------------------------------------------------------
# Charts (plain SVG, no extra software needed) and the printable web page
# ----------------------------------------------------------------------
FIG_PREFIX = "@@FIG@@"
PALETTE = ["#1f5f99", "#d98a0b", "#3b8c5a", "#8a5a9e"]


def _xml(text) -> str:
    return html.escape(str(text), quote=True)


def _wrap_label(text: str, width: int = 17):
    words, lines, cur = text.split(), [], ""
    for w in words:
        if cur and len(cur) + 1 + len(w) > width:
            lines.append(cur)
            cur = w
        else:
            cur = (cur + " " + w).strip()
    if cur:
        lines.append(cur)
    return lines[:3]


def _nice_step(ymax: float) -> int:
    for step in (1, 2, 5, 10, 20, 50, 100):
        if ymax / step <= 6:
            return step
    return 100


def svg_grouped_bars(title, categories, series, values, y_label):
    """values[series_index][category_index] -> grouped bar chart as an SVG string."""
    W, H = 680, 350
    left, right, top, bottom = 60, 20, 50, 108
    plot_w, plot_h = W - left - right, H - top - bottom
    flat = [v for row in values for v in row]
    step = _nice_step(max(flat + [1]))
    ymax = max(step, ceil(max(flat + [1]) / step) * step)
    out = [f'<svg viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg" role="img" '
           f'aria-label="{_xml(title)}" font-family="Arial, Helvetica, sans-serif">',
           f'<title>{_xml(title)}</title>',
           f'<text x="{left}" y="24" font-size="15" font-weight="bold" fill="#111">{_xml(title)}</text>']
    for t in range(0, ymax + 1, step):
        y = top + plot_h - (t / ymax) * plot_h
        out.append(f'<line x1="{left}" y1="{y:.1f}" x2="{W - right}" y2="{y:.1f}" stroke="#d0d0d0" stroke-width="1"/>')
        out.append(f'<text x="{left - 8}" y="{y + 4:.1f}" font-size="12" text-anchor="end" fill="#333">{t}</text>')
    out.append(f'<line x1="{left}" y1="{top + plot_h}" x2="{W - right}" y2="{top + plot_h}" stroke="#333" stroke-width="1.2"/>')
    out.append(f'<text x="16" y="{top + plot_h / 2:.1f}" font-size="12" fill="#333" text-anchor="middle" '
               f'transform="rotate(-90 16 {top + plot_h / 2:.1f})">{_xml(y_label)}</text>')
    group_w = plot_w / max(1, len(categories))
    bar_w = min(38, group_w * 0.8 / max(1, len(series)))
    for gi, cat in enumerate(categories):
        inner = bar_w * len(series)
        x0 = left + gi * group_w + (group_w - inner) / 2
        for si in range(len(series)):
            v = values[si][gi]
            h = (v / ymax) * plot_h
            x = x0 + si * bar_w
            y = top + plot_h - h
            out.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{bar_w - 3:.1f}" height="{h:.1f}" fill="{PALETTE[si % len(PALETTE)]}"/>')
            out.append(f'<text x="{x + (bar_w - 3) / 2:.1f}" y="{y - 4:.1f}" font-size="12" text-anchor="middle" fill="#111">{v}</text>')
        for li, part in enumerate(_wrap_label(cat)):
            out.append(f'<text x="{left + gi * group_w + group_w / 2:.1f}" y="{top + plot_h + 18 + li * 14}" '
                       f'font-size="12" text-anchor="middle" fill="#111">{_xml(part)}</text>')
    lx, ly = left, H - 34
    for si, name in enumerate(series):
        item_w = len(name) * 6.4 + 30
        if lx + item_w > W - 10:
            lx, ly = left, ly + 16
        out.append(f'<rect x="{lx}" y="{ly - 10}" width="12" height="12" fill="{PALETTE[si % len(PALETTE)]}"/>')
        out.append(f'<text x="{lx + 17}" y="{ly}" font-size="12" fill="#111">{_xml(name)}</text>')
        lx += item_w
    out.append("</svg>")
    return "".join(out)


def build_figures(all_s, comp_s, sess_s, comp_sess_s, comps, sessions):
    """Returns {section number: [figure lines]}."""
    code_names = ["U: possible misunderstanding of the instruction", "P: following the procedure or sequence",
                  "E: disengagement", "O: other or unclear"]
    figs = {
        1: [FIG_PREFIX + svg_grouped_bars(
            "Coverage by session",
            sessions, ["Initial performance recorded", "At least one NO entry"],
            [[sess_s[x]["init_recorded"] for x in sessions], [sess_s[x]["any_no"] for x in sessions]],
            "Opportunities")],
        2: [FIG_PREFIX + svg_grouped_bars(
            "Difficulty events by code and component",
            comps, code_names,
            [[comp_s[c]["code_counts"].get(code, 0) for c in comps] for code in "UPEO"],
            "Difficulty events")],
        3: [FIG_PREFIX + svg_grouped_bars(
            "Support events by component",
            comps, ["Teacher support events", "Peer support events"],
            [[comp_s[c]["t_count"] for c in comps], [comp_s[c]["p_count"] for c in comps]],
            "Support events")],
        5: [FIG_PREFIX + svg_grouped_bars(
                "Difficulty events by component and session",
                comps, list(sessions),
                [[comp_sess_s[(c, x)]["diff_events"] for c in comps] for x in sessions],
                "Difficulty events"),
            FIG_PREFIX + svg_grouped_bars(
                "Support events by session (all components together)",
                sessions, ["Teacher support events", "Peer support events"],
                [[sess_s[x]["t_count"] for x in sessions], [sess_s[x]["p_count"] for x in sessions]],
                "Support events")],
    }
    return figs


HTML_CSS = """
body{font-family:Georgia,'Times New Roman',serif;max-width:900px;margin:24px auto;padding:0 18px;color:#111;line-height:1.45;font-size:15px}
h1{font-size:23px;margin-bottom:6px} h2{font-size:18px;border-bottom:1px solid #999;padding-bottom:3px;margin-top:30px}
h3{font-size:15px;margin-top:20px}
table{border-collapse:collapse;width:100%;font-size:13px;margin:10px 0}
th,td{border:1px solid #888;padding:4px 6px;text-align:left;vertical-align:top} th{background:#eee}
figure{margin:12px 0;padding:0} figure svg{width:100%;height:auto}
ul,ol{margin-top:4px} li{margin-bottom:4px} code{font-family:Consolas,monospace;font-size:12.5px}
hr{margin:26px 0} p.sub{font-size:12.5px;color:#444;margin:2px 0 10px 0}
@media print{body{margin:0;max-width:none;font-size:12.5px} h2{page-break-after:avoid} table,figure{page-break-inside:avoid}}
"""


def _inline(text: str) -> str:
    t = html.escape(text, quote=False)
    t = re.sub(r"`([^`]+)`", r"<code>\1</code>", t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<em>\1</em>", t)
    return t


def _cells(row: str):
    return [c.strip() for c in row.strip().strip("|").split("|")]


def md_to_html(lines, title: str) -> str:
    out, i, n = [], 0, len(lines)
    state = {"list": None, "li_open": False, "nested": False}

    def close_lists():
        if state["nested"]:
            out.append("</ul>")
            state["nested"] = False
        if state["li_open"]:
            out.append("</li>")
            state["li_open"] = False
        if state["list"]:
            out.append(f"</{state['list']}>")
            state["list"] = None

    while i < n:
        line = lines[i]
        if line.startswith(FIG_PREFIX):
            close_lists()
            out.append("<figure>" + line[len(FIG_PREFIX):] + "</figure>")
            i += 1
            continue
        if not line.strip():
            close_lists()
            i += 1
            continue
        if line.startswith("|"):
            close_lists()
            rows = []
            while i < n and lines[i].startswith("|"):
                rows.append(lines[i])
                i += 1
            head, body = _cells(rows[0]), rows[2:]
            out.append("<table><thead><tr>" + "".join(f"<th>{_inline(c)}</th>" for c in head) + "</tr></thead><tbody>")
            for r in body:
                out.append("<tr>" + "".join(f"<td>{_inline(c)}</td>" for c in _cells(r)) + "</tr>")
            out.append("</tbody></table>")
            continue
        if line.startswith("> "):
            close_lists()
            out.append(f'<p class="sub">{_inline(line[2:])}</p>')
            i += 1
            continue
        m = re.match(r"^(#{1,3}) (.*)", line)
        if m:
            close_lists()
            level = len(m.group(1))
            out.append(f"<h{level}>{_inline(m.group(2))}</h{level}>")
            i += 1
            continue
        if line.strip() == "---":
            close_lists()
            out.append("<hr>")
            i += 1
            continue
        m = re.match(r"^( *)\* (.*)", line)
        if m:
            nested = len(m.group(1)) >= 2
            if state["list"] != "ul":
                close_lists()
                out.append("<ul>")
                state["list"] = "ul"
            if nested:
                if not state["nested"]:
                    out.append("<ul>")
                    state["nested"] = True
                out.append(f"<li>{_inline(m.group(2))}</li>")
            else:
                if state["nested"]:
                    out.append("</ul>")
                    state["nested"] = False
                if state["li_open"]:
                    out.append("</li>")
                out.append(f"<li>{_inline(m.group(2))}")
                state["li_open"] = True
            i += 1
            continue
        m = re.match(r"^(\d+)\. (.*)", line)
        if m:
            if state["list"] != "ol":
                close_lists()
                out.append("<ol>")
                state["list"] = "ol"
            if state["li_open"]:
                out.append("</li>")
            out.append(f'<li value="{m.group(1)}">{_inline(m.group(2))}')
            state["li_open"] = True
            i += 1
            continue
        close_lists()
        out.append(f"<p>{_inline(line)}</p>")
        i += 1
    close_lists()
    return (f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>{_xml(title)}</title>'
            f"<style>{HTML_CSS}</style></head><body>" + "\n".join(out) + "</body></html>")



# ----------------------------------------------------------------------
# One-page class sheet
# ----------------------------------------------------------------------
def svg_hbars(title, rows, total, width=250, label_w=64):
    """rows = [(label, value, color, text)]. Bars are drawn as a share of `total`."""
    row_h, top = 19, 17
    height = top + row_h * len(rows) + 4
    bar_w = width - label_w - 52
    out = [f'<svg viewBox="0 0 {width} {height}" width="100%" xmlns="http://www.w3.org/2000/svg" '
           f'font-family="Arial, Helvetica, sans-serif">',
           f'<text x="0" y="11" font-size="10.5" font-weight="bold" fill="#111">{_xml(title)}</text>']
    for i, (label, val, color, txt) in enumerate(rows):
        y = top + i * row_h
        w = (val / total) * bar_w if total else 0
        out.append(f'<text x="0" y="{y + 12}" font-size="10" fill="#111">{_xml(label)}</text>')
        out.append(f'<rect x="{label_w}" y="{y + 2}" width="{bar_w}" height="12" fill="#ececec"/>')
        if w > 0:
            out.append(f'<rect x="{label_w}" y="{y + 2}" width="{w:.1f}" height="12" fill="{color}"/>')
        out.append(f'<text x="{label_w + bar_w + 4}" y="{y + 12}" font-size="10" fill="#111">{_xml(txt)}</text>')
    out.append("</svg>")
    return "".join(out)


def svg_stacked(title, parts, width=250):
    """parts = [(label, value, color)]. One bar split into segments, with a legend under it."""
    total = sum(v for _, v, _ in parts)
    out_parts, x = [], 0.0
    for label, val, color in parts:
        if total and val:
            w = val / total * width
            out_parts.append(f'<rect x="{x:.1f}" y="18" width="{w:.1f}" height="16" fill="{color}"/>')
            if w >= 14:
                out_parts.append(f'<text x="{x + w / 2:.1f}" y="30" font-size="10" text-anchor="middle" fill="#fff" '
                                 f'font-weight="bold">{val}</text>')
            x += w
    lx, ly, legend = 0, 50, []
    for label, val, color in parts:
        text = f"{label}: {val}"
        item_w = len(text) * 5.4 + 16
        if lx + item_w > width:
            lx, ly = 0, ly + 13
        legend.append(f'<rect x="{lx}" y="{ly - 8}" width="9" height="9" fill="{color}"/>'
                      f'<text x="{lx + 12}" y="{ly}" font-size="9.5" fill="#111">{_xml(text)}</text>')
        lx += item_w
    height = ly + 6
    return (f'<svg viewBox="0 0 {width} {height}" width="100%" xmlns="http://www.w3.org/2000/svg" '
            f'font-family="Arial, Helvetica, sans-serif">'
            f'<text x="0" y="11" font-size="10.5" font-weight="bold" fill="#111">{_xml(title)}</text>'
            f'<rect x="0" y="18" width="{width}" height="16" fill="#ececec"/>' + "".join(out_parts) + "".join(legend) + "</svg>")


ONEPAGE_CSS = """
@page{size:A4;margin:9mm}
body{font-family:Arial,Helvetica,sans-serif;color:#111;margin:0 auto;max-width:790px;font-size:11px;line-height:1.35}
h1{font-size:19px;margin:0 0 2px 0} h2{font-size:13px;margin:0 0 4px 0;border-bottom:1px solid #888}
.sub{font-size:10.5px;color:#333;margin-bottom:6px}
.chips{margin:6px 0 8px 0} .chip{display:inline-block;border:1px solid #888;border-radius:4px;padding:3px 7px;margin-right:6px;font-size:10.5px}
.High{background:#d8efdc} .Partial{background:#fbe9c6} .Low{background:#f6d3cf}
table.cols{width:100%;border-collapse:separate;border-spacing:6px 0;table-layout:fixed}
table.cols td{vertical-align:top;border:1px solid #aaa;padding:6px 7px}
.oneline{font-size:10.5px;margin:4px 0 0 0} .panel{margin-bottom:7px}
table.sess{border-collapse:collapse;width:100%;font-size:10.5px;margin:4px 0 6px 0}
table.sess th,table.sess td{border:1px solid #888;padding:3px 5px;text-align:left}
table.sess th{background:#eee}
.legend{font-size:9.5px;color:#333;margin:3px 0} .foot{font-size:9px;color:#333;margin-top:6px;border-top:1px solid #aaa;padding-top:4px}
"""


def top_code_text(s):
    d = s["diff_events"]
    if not d:
        return "No difficulty events were recorded."
    counts = s["code_counts"]
    mx = max(counts.values())
    tops = [c for c, v in counts.items() if v == mx]
    if len(tops) > 1:
        return f"The most frequent difficulty codes were tied ({and_join(DIFF_LABELS[c] for c in tops)}, {mx} each of {d} events)."
    return f"Most frequent difficulty: {DIFF_LABELS[tops[0]]}, in {mx} of {d} difficulty events."


def build_onepage(all_s, comp_s, sess_s, comps, sessions, n_students):
    p, t, pe, n = coverage_triplet(all_s)
    def chip(name, x):
        return f'<span class="chip {cov_label(x, n)}"><b>{name}:</b> {x} of {n}, {cov_label(x, n)}</span>'
    out = ['<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>QOD at a glance (class level)</title>'
           f"<style>{ONEPAGE_CSS}</style></head><body>",
           "<h1>QOD at a glance (class level)</h1>",
           f'<div class="sub">{len(sessions)} sessions, {n_students} focal students, {n} opportunities. '
           f"Counts only. This sheet carries no student codes. Script version {SCRIPT_VERSION}.</div>",
           '<div class="chips"><b>Coverage</b> &nbsp; ' + chip("Initial performance recorded", p)
           + chip("Teacher support judged", t) + chip("Peer support judged", pe) + "</div>",
           '<table class="cols"><tr>']
    for comp in comps:
        s = comp_s[comp]
        ic = s["init_counts"]
        tj, pj = s["n"] - s["t_no"], s["n"] - s["p_no"]
        out.append(f"<td><h2>{_xml(comp)}</h2>")
        out.append('<div class="panel">' + svg_stacked(
            f"Initial performance ({s['n']} opportunities)",
            [("0", ic.get("0", 0), "#b3412f"), ("1", ic.get("1", 0), "#d98a0b"),
             ("2", ic.get("2", 0), "#3b8c5a"), ("Not recorded", ic.get("Not Recorded", 0), "#8c8c8c")]) + "</div>")
        d = s["diff_events"]
        out.append('<div class="panel">' + svg_hbars(
            f"Difficulty events: {d} of {s['n']}",
            [(code, s["code_counts"].get(code, 0), PALETTE[i], f"{s['code_counts'].get(code, 0)} of {d}")
             for i, code in enumerate("UPEO")], max(1, d)) + "</div>")
        out.append('<div class="panel">' + svg_hbars(
            "Help recorded (of opportunities judged)",
            [("Teacher", s["t_count"], PALETTE[0], f"{s['t_count']} of {tj}"),
             ("Peer", s["p_count"], PALETTE[1], f"{s['p_count']} of {pj}")], max(1, max(tj, pj))) + "</div>")
        comp_resp = s["resp_completed"]
        partly = s["t_resp"]["partial"] + s["p_resp"]["partial"]
        notc = s["t_resp"]["not_completed"] + s["p_resp"]["not_completed"]
        out.append('<div class="panel">' + svg_stacked(
            "After help (support events)",
            [("Completed", comp_resp, "#3b8c5a"), ("Partly", partly, "#d98a0b"),
             ("Not completed", notc, "#b3412f"), ("Not observed", s["resp_not_observed"], "#8c8c8c")]) + "</div>")
        out.append(f'<p class="oneline">{_xml(top_code_text(s))}</p>')
        out.append("</td>")
    out.append("</tr></table>")
    out.append('<div class="legend">Difficulty codes: U = possible misunderstanding of the instruction; P = following the '
               "procedure or sequence; E = disengagement; O = other or unclear. Initial performance: 0 = incorrect or no "
               "relevant action, 1 = partial or unclear, 2 = correct. Events with two codes count under each.</div>")
    ranges = {x: possible_ranges(sess_s[x]) for x in sessions}
    def cell(x, key, obs):
        lo, hi = ranges[x][key]
        return f"{obs}" if lo == hi else f"{obs} (could be {lo} to {hi})"
    out.append("<h2>Across sessions (all components)</h2>")
    out.append('<table class="sess"><tr><th>Measure</th>' + "".join(f"<th>{_xml(x)}</th>" for x in sessions) + "</tr>")
    out.append("<tr><td>Initial performance recorded</td>"
               + "".join(f"<td>{sess_s[x]['init_recorded']} of {sess_s[x]['n']}</td>" for x in sessions) + "</tr>")
    out.append("<tr><td>Difficulty events</td>"
               + "".join(f"<td>{cell(x, 'diff', sess_s[x]['diff_events'])}</td>" for x in sessions) + "</tr>")
    out.append("<tr><td>Teacher support events</td>"
               + "".join(f"<td>{cell(x, 'teacher', sess_s[x]['t_count'])}</td>" for x in sessions) + "</tr>")
    out.append("<tr><td>Peer support events</td>"
               + "".join(f"<td>{cell(x, 'peer', sess_s[x]['p_count'])}</td>" for x in sessions) + "</tr></table>")
    out.append('<div class="legend">"Could be" gives the range if every opportunity that could not be observed had counted. '
               "When two sessions' ranges overlap, the counts alone cannot show a change.</div>")
    out.append('<div class="foot"><b>How to read this sheet.</b> QOD has no norms or reference ranges, so nothing here is '
               "normal or abnormal. The bars show what was recorded out of what could be observed. This sheet describes recorded "
               "patterns. It does not diagnose causes or prescribe action. The full report has the reading keys, limits, and "
               "observer notes. A support level of 0 means no help was seen; it does not show that none happened after the observer moved on. "
               "Observations were recorded live by one teacher-researcher and were not independently checked.</div>")
    out.append("</body></html>")
    return "".join(out)


# ----------------------------------------------------------------------
# Organized data sheet (researcher copy: contains student codes)
# ----------------------------------------------------------------------
DATASHEET_CSS = """
@page{size:A4 landscape;margin:8mm}
body{font-family:Arial,Helvetica,sans-serif;font-size:10.5px;color:#111;margin:0 auto;max-width:1150px}
h1{font-size:18px;margin:4px 0} h2{font-size:14px;margin:16px 0 4px 0;border-bottom:1px solid #888}
.note{font-size:10px;color:#333;margin:2px 0 6px 0}
table{border-collapse:collapse;width:100%;margin-bottom:8px}
th,td{border:1px solid #999;padding:2px 4px;vertical-align:top;text-align:left}
th{background:#e6e6e6} th.g{text-align:center}
tr.s1 td{background:#fff} tr.s2 td{background:#f3f6fa}
td.no{background:#e1e1e1;color:#555} td.c{text-align:center} td.note{max-width:260px}
"""


def build_datasheet(opps, sessions, csv_name):
    rank = {c: i for i, c in enumerate(COMPONENT_ORDER)}
    def resp(v):
        return "—" if v == "LOOP" else v
    out = ['<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>QOD Data Sheet</title>'
           f"<style>{DATASHEET_CSS}</style></head><body>",
           "<h1>QOD Data Sheet (researcher copy)</h1>",
           f'<div class="note">Source: {_xml(csv_name)}. One row per opportunity (one student, one component, one session). '
           f"This sheet contains student codes. Do not share it. Script version {SCRIPT_VERSION}.</div>",
           '<div class="note"><b>Key.</b> Initial performance: 0 incorrect or no relevant action, 1 partial or unclear, 2 correct. '
           "Difficulty: U possible misunderstanding of the instruction, P following the procedure or sequence, "
           "E disengagement, O other or unclear. Support level: teacher 0 to 2, peer 0 to 3, NO = could not be observed or judged. "
           "Functions: T task directions, M monitoring task requirements, P procedural guidance, L language/wording support, "
           "E re-engagement. Response after support: 2 completed, 1 partly, 0 not completed, NO not observed, — no support. "
           "Notes are shown exactly as recorded.</div>"]
    for sess in sessions:
        rows = [o for o in opps if o["session"] == sess]
        rows.sort(key=lambda o: (natural_key(o["student"]), rank.get(o["component"], 99)))
        out.append(f"<h2>{_xml(sess)}</h2>")
        out.append('<table><tr><th rowspan="2">Student</th><th rowspan="2">Class</th><th rowspan="2">Component</th>'
                   '<th rowspan="2">Initial</th><th rowspan="2">Difficulty</th>'
                   '<th class="g" colspan="3">Teacher support</th><th class="g" colspan="3">Peer support</th>'
                   '<th rowspan="2">Observer note</th></tr>'
                   "<tr><th>Level</th><th>Functions</th><th>Response</th><th>Level</th><th>Functions</th><th>Response</th></tr>")
        shade, last = 1, None
        for o in rows:
            if o["student"] != last:
                shade = 2 if shade == 1 else 1
                last = o["student"]
            tno = ' class="no c"' if o["t_str"] == "NO" else ' class="c"'
            pno = ' class="no c"' if o["p_str"] == "NO" else ' class="c"'
            out.append(
                f'<tr class="s{shade}"><td><b>{_xml(o["student"])}</b></td><td>{_xml(o["class"])}</td>'
                f'<td>{_xml(o["component"])}</td><td class="c">{_xml(o["init"])}</td>'
                f'<td class="c">{_xml(",".join(o["diff_raw"]))}</td>'
                f'<td{tno}>{_xml(o["t_str"])}</td><td class="c">{_xml(",".join(o["t_funcs_raw"]))}</td>'
                f'<td class="c">{_xml(resp(o["t_resp"]))}</td>'
                f'<td{pno}>{_xml(o["p_str"])}</td><td class="c">{_xml(",".join(o["p_funcs_raw"]))}</td>'
                f'<td class="c">{_xml(resp(o["p_resp"]))}</td><td class="note">{_xml(o["note"])}</td></tr>'
            )
        out.append("</table>")
    out.append("</body></html>")
    return "".join(out)


# ----------------------------------------------------------------------
# Researcher file: observation gaps and entries to look at again
# ----------------------------------------------------------------------
def write_checks(flags, gaps, path: Path) -> None:
    lines = ["# QOD Researcher Checks (not for teachers)", ""]
    lines.append("## A. Observation gaps")
    lines.append("")
    lines.append(
        "These are the component-and-session cells with two or more opportunities where a NO entry occurred. "
        "For your Methods and limitations: what prevented observation in each, in your own words. "
        "NO means the observer could not observe or judge; it does not mean nothing happened, and the reason can differ "
        "from cell to cell (for example, students finishing at the same time)."
    )
    lines.append("")
    if gaps:
        for g in gaps:
            lines.append(f"* {g}")
    else:
        lines.append("No cell had two or more NO opportunities.")
    lines.append("")
    lines.append("## B. Entries to look at again")
    lines.append("")
    lines.append(
        "The report counts every entry exactly as recorded. Nothing was changed or removed. "
        "Compare each entry with the paper sheet before deciding anything."
    )
    lines.append("")
    if not flags:
        lines.append("No entries were flagged.")
    else:
        lines.append(f"{len(flags)} entries were flagged.")
        lines.append("")
        for where, msg in flags:
            lines.append(f"* {where}: {msg}")
    lines.append("")
    lines.append("**What is checked:** a support level of 1 or higher with no function letter (a legitimate record if you "
                 "saw the help but not what it was about); function letters at support level 0 or NO (a letter records what "
                 "help was about, so it belongs only where help was given); a support level of NO whose "
                 "response is not NO; a Loop response at any level other than 0; support recorded with no difficulty code; "
                 "initial performance Not Recorded while a support level is not NO; and letters that are not part of the codes.")
    lines.append("")
    path.write_text("\n".join(lines), encoding="utf-8")


# ----------------------------------------------------------------------
# Output package: Start Here page, Analysis Guide, Classroom Use Guide
# ----------------------------------------------------------------------
def claim_grade(comp_s, comp, code, n_students):
    """A simple evidence ladder for one interpreted pattern. All three tests passed = Well supported."""
    s = comp_s[comp]
    cov_ok = cov_label(s["init_recorded"], s["n"]) == "High"
    sess_ok = len(s["code_sessions"][code]) >= MIN_SESSIONS_FOR_RECURRENCE
    students = len({o["student"] for o in s["code_events"][code] if o["student"]})
    spread_ok = students * 2 > n_students
    score = int(cov_ok) + int(sess_ok) + int(spread_ok)
    grade = "Well supported" if score == 3 else ("Supported with caution" if score == 2 else "Tentative")
    reasons = [
        ("initial performance coverage in this component is High" if cov_ok else "initial performance coverage in this component is not High"),
        (f"the code appears in {len(s['code_sessions'][code])} sessions" if sess_ok else "the code appears in fewer than 2 sessions"),
        (f"the events come from {students} of {n_students} focal students" if spread_ok else
         f"the events come from only {students} of {n_students} focal students"),
    ]
    return grade, reasons


def top_component(comp_s, comps):
    return max(comps, key=lambda c: (comp_s[c]["diff_events"], -comps.index(c)))


def build_start_here(csv_name, n_opps, n_sessions, n_students, files):
    L = [f"# QOD Output Package ({SCRIPT_VERSION}): start here", ""]
    L.append(f"This package was generated from `{csv_name}`: {n_opps} opportunities, {n_sessions} sessions, {n_students} focal students. "
             "Nothing in your data was changed. Each file below says what it is for, how it helps, and where it serves. "
             "The files are in three groups. Group A is what you pick from when you analyze. Group B teaches you how. Group C is good to have, to check your numbers.")
    L.append("")
    groups = [("A. Results and visuals: pick what you need", "Results and visuals"),
              ("B. How-to guides: follow the steps", "How-to guide"),
              ("C. Backend and checks: good to have, to verify", "Backend and checks")]
    for title, key in groups:
        L.append(f"## {title}")
        L.append("")
        L.append("| File | Who it is for | Purpose | How it helps | Where it serves |")
        L.append("|---|---|---|---|---|")
        for path, cat, who, purpose, helps, serves in files:
            if cat == key:
                L.append(f"| `{path}` | {who} | {purpose} | {helps} | {serves} |")
        L.append("")
    L.append("## Read in this order")
    L.append("")
    L.append("1. **QOD_Data_Checks** (group C). Look at the observation gaps and flagged entries first. Compare them with the paper sheets. If you change anything in Airtable, export again and re-run.")
    L.append("2. **QOD_OnePage_Class_Sheet** (group A). Skim it to see the whole class in one view.")
    L.append("3. **QOD_Teacher_Report**, sections 1 to 8, in order (group A). Section 1 (coverage) first.")
    L.append("4. **QOD_Question_Explorer** (group A). Pick the questions that fit the angle you want to take. Each sits next to its picture.")
    L.append("5. **QOD_Analysis_Guide** (group B). Follow its steps to describe your results, with examples from your own data.")
    L.append("6. **QOD_Classroom_Use_Guide** (group B). Ideas to consider for your class, tied to the patterns in your data.")
    L.append("7. **QOD_Data_Sheet** (group C) whenever you need to check a number against the raw data.")
    L.append("")
    L.append("## If something looks wrong")
    L.append("")
    L.append("Check `QOD_Data_Checks` first. Then compare the entry with the paper sheet. Change Airtable only if the paper sheet disagrees. Export the CSV again and re-run the script. The same data always give the same report.")
    L.append("")
    return L


def build_analysis_guide(opps, all_s, comp_s, sess_s, comp_sess_s, comps, sessions, n_students):
    L = ["# QOD Analysis Guide: how to analyze your results", ""]
    L.append("> **Purpose:** teaches you how to turn the report's numbers into sentences about your research question. "
             "**How it helps:** each step gives a direction, an example written from your own data, and a sentence frame to adapt. "
             "**Where it serves:** the Results and Analysis sections of a write-up. The sentences describe what was recorded; interpretation belongs in a Discussion.")
    L.append("")
    p, t, pe, n = coverage_triplet(all_s)
    L.append("## Step 1. Start with coverage")
    L.append("")
    L.append("**Direction.** Before you describe any pattern, say how much of the routine could be observed. Every count depends on it. NO means could not observe or judge, not that nothing happened. A support level of 0 means that source was seen and gave no help, so \"no help recorded\" means no help was seen, not that none happened after you moved on.")
    L.append("")
    lows = low_cells(comp_sess_s, comps, sessions)
    low_txt = (f"Coverage was Low in {and_join(lows)}." if lows else "No component and session had Low coverage.")
    L.append(f"**Example from your data.** Initial performance was recorded in {cov_cell_pct(p, n)}, the teacher support level could be judged in {cov_cell_pct(t, n)}, and the peer support level in {cov_cell_pct(pe, n)}. {low_txt}")
    L.append("")
    L.append("**Sentence frame.** Initial performance was recorded in [x of n]. Coverage was lowest in [component, session], where [x of n] opportunities could be observed.")
    L.append("")
    L.append("## Step 2. Describe each component")
    L.append("")
    L.append("**Direction.** For each component, say how many opportunities were difficulty events and which code was most frequent. Name the unit every time. Events with two codes count under both. Describe the code in the researcher's plain words (U: the action did not match what was asked, or the student showed they did not know what to do; P: out of step with the routine's order or turns; E: no task-related behavior after peers had started).")
    L.append("")
    tc = top_component(comp_s, comps)
    s = comp_s[tc]
    code = qualifying_code(s)
    if code:
        ex = (f"In {tc}, {s['diff_events']} of {s['n']}{pct(s['diff_events'], s['n'])} opportunities were difficulty events. "
              f"{cap_first(DIFF_LABELS[code])} was recorded in {s['code_counts'][code]} of {s['diff_events']} of them, in "
              f"{len(s['code_sessions'][code])} of {len({o['session'] for o in s['opps']})} sessions.")
    else:
        ex = f"In {tc}, {s['diff_events']} of {s['n']}{pct(s['diff_events'], s['n'])} opportunities were difficulty events, and no single code met the interpretation conditions."
    L.append(f"**Example from your data.** {ex}")
    L.append("")
    L.append("**Sentence frame.** In [component], [x of n] opportunities were difficulty events. [Code name] was recorded in [k of d] of them, in [s of t] sessions.")
    L.append("")
    L.append("## Step 3. Describe the help")
    L.append("")
    L.append("**Direction.** Report teacher help and peer help separately, each out of the opportunities where it could be judged, because teacher help is easier for the teacher-observer to see. Then say what the help was about, using the function letters.")
    L.append("")
    tj, pj = n - all_s["t_no"], n - all_s["p_no"]
    L.append(f"**Example from your data.** Teacher support was recorded in {all_s['t_count']} of {tj}{pct(all_s['t_count'], tj)} opportunities where the teacher level could be judged, and peer support in {all_s['p_count']} of {pj}{pct(all_s['p_count'], pj)} where the peer level could be judged. Among teacher support events, the functions marked were {format_func_list(all_s['t_funcs'])}.")
    L.append("")
    L.append("**Sentence frame.** Teacher support was recorded in [x of judged] opportunities and peer support in [y of judged]. Among teacher support events, [function] was marked most often.")
    L.append("")
    L.append("## Step 4. Describe what followed the help")
    L.append("")
    L.append("**Direction.** Say how often the expected action was completed after help, out of the support events with an observed response. Do not compare teacher and peer rows as if they were a contest: the support level reflects how much help was recorded, not how much was needed.")
    L.append("")
    L.append(f"**Example from your data.** The expected action was completed in {all_s['resp_completed']} of {all_s['resp_observed']}{pct(all_s['resp_completed'], all_s['resp_observed'])} support events with an observed response ({all_s['resp_not_observed']} could not be observed).")
    L.append("")
    L.append("**Sentence frame.** After support, the expected action was completed in [x of y] support events with an observed response ([k] could not be observed).")
    L.append("")
    L.append("## Step 5. Compare sessions with possible ranges")
    L.append("")
    L.append("**Direction.** For each count, find the range it could have had if every opportunity that could not be observed had counted (the report prints it). Call a change higher or lower only when the two sessions' ranges do not overlap. Otherwise say the counts alone cannot show a change. Do not call a change learning or fading, because the question differs by session.")
    L.append("")
    if len(sessions) >= 2:
        a, b = sessions[-2], sessions[-1]
        rd, rt = possible_ranges(sess_s[a]), possible_ranges(sess_s[b])
        L.append(f"**Example from your data.** Difficulty events, {a} to {b}: {change_text(rd['diff'], possible_ranges(sess_s[b])['diff'], a, b)}. "
                 f"Teacher support events, {a} to {b}: {change_text(rd['teacher'], rt['teacher'], a, b)}.")
    else:
        L.append("**Example from your data.** Only one session is available, so no comparison is possible yet.")
    L.append("")
    L.append("**Sentence frame.** [Measure] was [higher/lower in session B] under any assumption about unobserved opportunities. / The counts alone cannot show whether [measure] changed, because the possible ranges overlap.")
    L.append("")
    sp = spread_info(opps, all_s, n_students)
    L.append("## Step 6. Check whether it is a few students or many")
    L.append("")
    L.append("**Direction.** Count how many focal students the difficulty events came from, and how much of the total the top third of students account for. If a few students account for more than half, say the pattern may belong to those students or their pairings as much as to the routine. Do not use averages.")
    L.append("")
    L.append(f"**Example from your data.** Difficulty events were recorded for {sp['k']} of {n_students} focal students. The {sp['r']} students with the most events accounted for {sp['top_diff']} of {sp['d']}{pct(sp['top_diff'], sp['d'])} difficulty events.")
    L.append("")
    L.append("**Sentence frame.** The [r] focal students with the most difficulty events accounted for [x of d] difficulty events.")
    L.append("")
    L.append("## Step 7. Grade each claim before you write it")
    L.append("")
    L.append("**Direction.** For each pattern the report interprets, give it a strength. Three tests: (1) initial performance coverage in that component is High; (2) the code appears in at least 2 sessions; (3) the code's events come from more than half of the focal students. All three: **Well supported**. Two: **Supported with caution**. One or none: **Tentative**. These tests are conventions, not statistics. A grade says how steady the pattern is. It does not say why it happened.")
    L.append("")
    graded = []
    for comp in comps:
        code = qualifying_code(comp_s[comp])
        if code:
            grade, reasons = claim_grade(comp_s, comp, code, n_students)
            graded.append(f"{comp}, {DIFF_LABELS[code]}: **{grade}** ({'; '.join(reasons)}).")
    L.append("**Example from your data.**")
    L.append("")
    for g in graded:
        L.append(f"* {g}")
    if not graded:
        L.append("* No pattern met the interpretation conditions, so there is nothing to grade.")
    L.append("")
    L.append("**Sentence frame.** [Pattern] was [grade]: [the reasons].")
    L.append("")
    L.append("## Step 8. Finish with the limits")
    L.append("")
    L.append("**Direction.** Every finding travels with what it cannot say. Use hedged verbs (may indicate, was recorded). Never name a student's inner state. Observation records behavior, not reasons.")
    L.append("")
    L.append("**Sentence frame.** These records describe observable behavior. They do not establish why [the difficulty] occurred, including whether [wording, language, memory, prior knowledge, or the structure of the routine] contributed.")
    L.append("")
    return L


def build_classroom_guide(opps, all_s, comp_s, sess_s, comp_sess_s, comps, sessions, n_students):
    L = ["# QOD Classroom Use Guide: ideas to consider", ""]
    L.append("> **Purpose:** connects the patterns in your data to things you could try in your class. "
             "**How it helps:** each idea is tied to a pattern that appears in your results, with what to look for the next time you run QOD. "
             "**Where it serves:** your own planning, as proposals. QOD records what happened. It cannot tell you why, and it cannot tell you that an idea will work.")
    L.append("")
    L.append("## How to use this guide")
    L.append("")
    L.append("Read only the blocks that appear below, because each appears only when your data show its pattern. Pick one idea, change one thing, and run QOD again with the same kind of question. Compare the next session with this one using the possible ranges (Step 5 of the Analysis Guide). Call it a change only when the ranges do not overlap.")
    L.append("")
    blocks = 0
    printed_codes = set()

    def steps_text(comp):
        st = COMPONENT_STEPS.get(comp)
        return " ".join(f"({i}) {t}" for i, t in enumerate(st, start=1)) if st else ""

    for comp in comps:
        s = comp_s[comp]
        code = qualifying_code(s)
        if code not in ("U", "P", "E"):
            continue
        blocks += 1
        cnt = s["code_counts"][code]
        L.append(f"## Pattern: {DIFF_LABELS[code]} in {comp}")
        L.append("")
        L.append(f"**What your data show.** {cnt} of {s['diff_events']} difficulty events in {comp} carried this code, in {len(s['code_sessions'][code])} sessions."
                 + (f" The steps of this component are: {steps_text(comp)}" if COMPONENT_STEPS.get(comp) else ""))
        L.append("")
        L.append("**Ideas to consider (proposals).**")
        L.append("")
        if code in printed_codes:
            L.append(f"* The ideas listed above for {DIFF_LABELS[code]} apply here too. Apply them to the steps of {comp} listed in this block.")
            L.append("")
            L.append("**How you would know.** The same signs as above: fewer events with this code, and the matching function letters marked less often. Check coverage first.")
            L.append("")
            continue
        printed_codes.add(code)
        if code == "U":
            L.append("* Read your notes on these events and mark which step each one points to. Begin with that step.")
            L.append("* Model that step aloud with one student example before the routine starts, then let students try it once with the same content.")
            L.append("* Put the steps where students can see them during the activity, as a short checklist on the worksheet or board.")
            L.append("* Add a check-your-work prompt before you step in, such as asking the student whether the sentence answers the question.")
            L.append("* If the notes mention particular question words or terms, practice them separately, outside the routine.")
            L.append("")
            L.append("**How you would know.** The share of difficulty events coded U falls, notes name the step less often, and teacher function letters T and M are marked less often. Check coverage first.")
        elif code == "P":
            L.append("* Rehearse the order or rotation once with very simple content before the real question.")
            L.append("* Keep the rotation map or step cards visible while students work in pairs.")
            L.append("* Use role cards (who speaks first, who reacts) for a few sessions until the turns settle.")
            L.append("* Check your notes for pairing or seating issues, and keep partners fixed for a few sessions to see whether the pattern changes.")
            L.append("")
            L.append("**How you would know.** Fewer events are coded P, and procedural guidance (P) is marked less often in teacher support. Check coverage first.")
        else:
            L.append("* Give a clear first action and a visible start signal, so beginning does not depend on noticing that peers have started.")
            L.append("* Pair a student with a partner who starts promptly, and see whether the pattern shifts.")
            L.append("* Look at your notes for whether it happens at the start or later, and respond to that part.")
            L.append("")
            L.append("**How you would know.** Fewer events are coded E, and re-engagement (E) is marked less often. Check coverage first.")
        L.append("")
    sp = spread_info(opps, all_s, n_students)
    if sp["flag"]:
        blocks += 1
        L.append("## Pattern: a few students account for much of the difficulty")
        L.append("")
        L.append(f"**What your data show.** {sp['top_diff']} of {sp['d']}{pct(sp['top_diff'], sp['d'])} difficulty events came from {sp['r']} of {n_students} focal students.")
        L.append("")
        L.append("**Ideas to consider (proposals).**")
        L.append("")
        L.append("* Use the private per-student page (when available) to see, for those students, which component, which code, which help, and what followed.")
        L.append("* Consider a short check-in with those students at the start of the component where their difficulty appears.")
        L.append("* Review pairings and seating before changing the routine for everyone.")
        L.append("* Do not label students. The data are small counts of recorded behavior.")
        L.append("")
        L.append("**How you would know.** The same students still carry most of the events, or the events spread more evenly. Compare the top-third count in the next run.")
        L.append("")
    if all_s["t_count"] > all_s["p_count"] and all_s["p_count"] > 0:
        blocks += 1
        pc = [c for c in comps if comp_s[c]["p_count"] > 0]
        L.append("## Pattern: more teacher help than peer help, with peer help in several components")
        L.append("")
        L.append(f"**What your data show.** Teacher support events: {all_s['t_count']}; peer support events: {all_s['p_count']}, in {and_join(pc)}. Peer-only help occurred in {all_s['p_only']} opportunities and teacher-only help in {all_s['t_only']}. Teacher help is easier for you to see, so the gap may be wider than it was.")
        L.append("")
        L.append("**Ideas to consider (proposals).**")
        L.append("")
        L.append("* Teach students two or three helper phrases (for example, pointing to the step and asking a short question) so peer help is more consistent. Peer help is not automatically accurate.")
        L.append("* Look at the peer-only opportunities and whether the expected action was completed afterward before deciding to build on them.")
        L.append("* Plan where you stand during the component with the most help so you reach the students whose difficulty clusters there.")
        L.append("")
        L.append("**How you would know.** The number of peer support events whose response was 2 (completed) rises, and the function letters peers use broaden. Check peer coverage first.")
        L.append("")
    follow = incomplete_followup_parts(comp_s, comps)
    if follow:
        blocks += 1
        L.append("## Pattern: help was often followed by partial or no completion")
        L.append("")
        L.append(f"**What your data show.** {follow[0]}")
        L.append("")
        L.append("**Ideas to consider (proposals).**")
        L.append("")
        L.append("* Use your notes to find which step was left unfinished, and add support for that step (a sentence frame, a word bank placed next to it, or a model).")
        L.append("* Consider staying with the student until the first attempt at the unfinished step, instead of leaving after the first prompt.")
        L.append("")
        L.append("**How you would know.** More support events end with the expected action completed (response 2).")
        L.append("")
    lows = low_cells(comp_sess_s, comps, sessions)
    if lows:
        blocks += 1
        L.append("## Pattern: parts of the routine could not be observed")
        L.append("")
        L.append(f"**What your data show.** Coverage was Low in {and_join(lows)}.")
        L.append("")
        L.append("**Ideas to consider (proposals).**")
        L.append("")
        L.append("* Observe fewer focal students per observer in the component that was hardest to watch, or ask a second adult to help for that component.")
        L.append("* Write the reason for each NO in the observer notes (for example, students finishing at the same time) so the gaps can be understood.")
        L.append("* Decide in advance what NO means, so it is used the same way each session.")
        L.append("")
        L.append("**How you would know.** More opportunities have initial performance recorded and fewer have a NO entry.")
        L.append("")
    if len(sessions) >= 2:
        a, b = sessions[-2], sessions[-1]
        if change_text(possible_ranges(sess_s[a])["diff"], possible_ranges(sess_s[b])["diff"], a, b).startswith("Cannot tell"):
            blocks += 1
            L.append("## Pattern: the data cannot yet show whether difficulty changed")
            L.append("")
            L.append("**What your data show.** The possible ranges for difficulty events overlap between sessions, because some opportunities could not be observed.")
            L.append("")
            L.append("**Ideas to consider (proposals).**")
            L.append("")
            L.append("* Do not decide on a change from these counts alone. Collect more sessions with fuller coverage first.")
            L.append("")
    if blocks == 0:
        L.append("No pattern in your data triggered an idea block. Re-run after more sessions.")
        L.append("")
    L.append("## Cautions")
    L.append("")
    L.append("* These are proposals, not findings. QOD cannot say why a pattern occurred.")
    L.append("* The content changes from session to session, so a change in counts is not proof that an idea worked.")
    L.append("* Counts come from one teacher-observer and have not been independently checked.")
    L.append("* Keep student codes inside your own files.")
    L.append("")
    return L


# ----------------------------------------------------------------------
# Question Explorer: each analysis question next to the picture that answers it
# ----------------------------------------------------------------------
LEVEL_MEANING = {"0": "incorrect or no relevant action", "1": "partial or unclear action", "2": "correct action"}
FUNC_SHORT = {"T": "T task directions", "M": "M monitoring requirements", "P": "P procedural guidance",
              "L": "L language/wording", "E": "E re-engagement"}
CODE_FULL = {"U": "U possible misunderstanding of the instruction", "P": "P following the procedure or sequence",
             "E": "E disengagement", "O": "O other or unclear"}
GREEN, AMBER, RED, GRAY, BLUE, ORANGE, PURPLE = "#3b8c5a", "#d98a0b", "#b3412f", "#8c8c8c", "#1f5f99", "#d98a0b", "#8a5a9e"


def svg_stacked_multi(title, rows, width=600, label_w=190):
    """rows = [(label, [(segment, value, color), ...])]: one horizontal stacked bar per row, shared legend."""
    row_h, top = 26, 24
    bar_w = width - label_w - 44
    legend = []
    for _, parts in rows:
        for seg, _, col in parts:
            if (seg, col) not in legend:
                legend.append((seg, col))
    out = []
    y = top
    for label, parts in rows:
        total = sum(v for _, v, _ in parts)
        out.append(f'<text x="0" y="{y + 16}" font-size="11" fill="#111">{_xml(label)}</text>')
        out.append(f'<rect x="{label_w}" y="{y + 2}" width="{bar_w}" height="20" fill="#ececec"/>')
        x = float(label_w)
        for seg, val, col in parts:
            if total and val:
                w = val / total * bar_w
                out.append(f'<rect x="{x:.1f}" y="{y + 2}" width="{w:.1f}" height="20" fill="{col}"/>')
                if w >= 16:
                    out.append(f'<text x="{x + w / 2:.1f}" y="{y + 16}" font-size="11" font-weight="bold" '
                               f'text-anchor="middle" fill="#fff">{val}</text>')
                x += w
        out.append(f'<text x="{label_w + bar_w + 6}" y="{y + 16}" font-size="10.5" fill="#333">n={total}</text>')
        y += row_h
    lx, ly = 0, y + 18
    for seg, col in legend:
        item_w = len(seg) * 6 + 22
        if lx + item_w > width:
            lx, ly = 0, ly + 15
        out.append(f'<rect x="{lx}" y="{ly - 9}" width="10" height="10" fill="{col}"/>'
                   f'<text x="{lx + 14}" y="{ly}" font-size="11" fill="#111">{_xml(seg)}</text>')
        lx += item_w
    height = ly + 8
    head = (f'<svg viewBox="0 0 {width} {height}" width="100%" xmlns="http://www.w3.org/2000/svg" '
            f'font-family="Arial, Helvetica, sans-serif"><text x="0" y="13" font-size="13" font-weight="bold" '
            f'fill="#111">{_xml(title)}</text>')
    return head + "".join(out) + "</svg>"


def svg_range_bars(title, labels, obs, lo, hi, ylabel, width=560, height=300):
    """Bars show the observed count. The line shows the range the count could have had."""
    left, right, top, bottom = 52, 14, 38, 66
    plot_w, plot_h = width - left - right, height - top - bottom
    step = _nice_step(max(hi + [1]))
    ymax = max(step, ceil(max(hi + [1]) / step) * step)
    out = [f'<svg viewBox="0 0 {width} {height}" width="100%" xmlns="http://www.w3.org/2000/svg" '
           f'font-family="Arial, Helvetica, sans-serif">',
           f'<text x="0" y="14" font-size="13" font-weight="bold" fill="#111">{_xml(title)}</text>']
    for t in range(0, ymax + 1, step):
        y = top + plot_h - t / ymax * plot_h
        out.append(f'<line x1="{left}" y1="{y:.1f}" x2="{width - right}" y2="{y:.1f}" stroke="#d6d6d6"/>')
        out.append(f'<text x="{left - 6}" y="{y + 4:.1f}" font-size="11" text-anchor="end" fill="#333">{t}</text>')
    out.append(f'<line x1="{left}" y1="{top + plot_h}" x2="{width - right}" y2="{top + plot_h}" stroke="#333"/>')
    out.append(f'<text x="12" y="{top + plot_h / 2:.1f}" font-size="11" fill="#333" text-anchor="middle" '
               f'transform="rotate(-90 12 {top + plot_h / 2:.1f})">{_xml(ylabel)}</text>')
    gw = plot_w / len(labels)
    bw = min(46, gw * 0.5)
    for i, name in enumerate(labels):
        cx = left + i * gw + gw / 2
        h = obs[i] / ymax * plot_h
        out.append(f'<rect x="{cx - bw / 2:.1f}" y="{top + plot_h - h:.1f}" width="{bw:.1f}" height="{h:.1f}" fill="{BLUE}"/>')
        y_lo = top + plot_h - lo[i] / ymax * plot_h
        y_hi = top + plot_h - hi[i] / ymax * plot_h
        out.append(f'<line x1="{cx:.1f}" y1="{y_lo:.1f}" x2="{cx:.1f}" y2="{y_hi:.1f}" stroke="#111" stroke-width="2"/>')
        out.append(f'<line x1="{cx - 8:.1f}" y1="{y_hi:.1f}" x2="{cx + 8:.1f}" y2="{y_hi:.1f}" stroke="#111" stroke-width="2"/>')
        out.append(f'<text x="{cx:.1f}" y="{top + plot_h + 15}" font-size="11" text-anchor="middle" fill="#111">{_xml(name)}</text>')
        rng = f"{obs[i]}" if lo[i] == hi[i] else f"{obs[i]} (could be {lo[i]} to {hi[i]})"
        out.append(f'<text x="{cx:.1f}" y="{top + plot_h + 29}" font-size="10.5" text-anchor="middle" fill="#333">{_xml(rng)}</text>')
    out.append(f'<text x="{left}" y="{height - 6}" font-size="10" fill="#333">Bar: observed. Line: the most it could have been if every unobserved opportunity counted.</text>')
    out.append("</svg>")
    return "".join(out)


def _shade(v, mx):
    if mx <= 0 or v <= 0:
        return "#ffffff", "#111"
    a = 0.12 + 0.70 * (v / mx)
    return f"rgba(31,95,153,{a:.2f})", ("#fff" if a > 0.55 else "#111")


def heat_table(corner, col_labels, rows, extra_header=None):
    """rows = [(row label, [values], extra text)]. Darker cells have larger counts."""
    mx = max([v for _, vals, _ in rows for v in vals] + [0])
    out = ['<table class="heat"><tr><th>' + _xml(corner) + "</th>" + "".join(f"<th>{_xml(c)}</th>" for c in col_labels)
           + (f"<th>{_xml(extra_header)}</th>" if extra_header else "") + "</tr>"]
    for label, vals, extra in rows:
        cells = ""
        for v in vals:
            bg, fg = _shade(v, mx)
            cells += f'<td style="background:{bg};color:{fg};text-align:center">{v}</td>'
        out.append(f"<tr><th class='rl'>{_xml(label)}</th>{cells}" + (f"<td>{_xml(extra)}</td>" if extra_header else "") + "</tr>")
    out.append("</table>")
    return "".join(out)


def coverage_heat(comp_sess_s, comps, sessions):
    colors = {"High": "#d8efdc", "Partial": "#fbe9c6", "Low": "#f6d3cf", "n/a": "#eee"}
    rank = {"High": 0, "Partial": 1, "Low": 2, "n/a": 0}
    out = ['<table class="heat"><tr><th>Component</th>' + "".join(f"<th>{_xml(x)}</th>" for x in sessions) + "</tr>"]
    for comp in comps:
        row = f"<tr><th class='rl'>{_xml(comp)}</th>"
        for x in sessions:
            s = comp_sess_s[(comp, x)]
            p, t, pe, n = coverage_triplet(s)
            worst = max((cov_label(p, n), cov_label(t, n), cov_label(pe, n)), key=lambda l: rank[l])
            row += (f'<td style="background:{colors[worst]}">Initial performance {p} of {n}<br>Teacher support {t} of {n}'
                    f'<br>Peer support {pe} of {n}<br><b>{worst}</b></td>')
        out.append(row + "</tr>")
    out.append("</table>")
    return "".join(out)


def _top_funcs(counter, k=2):
    items = [(f, c) for f, c in counter.most_common(k) if f in FUNC_LABELS]
    return and_join(f"{FUNC_LABELS[f]} in {c}" for f, c in items) if items else "none marked"


EXPLORER_CSS = """
@page{size:A4 landscape;margin:10mm}
body{font-family:Arial,Helvetica,sans-serif;color:#111;margin:0 auto;max-width:1180px;font-size:13px;line-height:1.4;padding:0 14px}
h1{font-size:23px;margin:14px 0 4px 0} h2{font-size:17px;margin:26px 0 6px 0;border-bottom:2px solid #1f5f99;padding-bottom:3px}
h3{font-size:14.5px;margin:0 0 6px 0} p{margin:5px 0} .sub{color:#333;font-size:12.5px}
table.menu{border-collapse:collapse;width:100%;font-size:12.5px;margin:8px 0}
table.menu th,table.menu td{border:1px solid #999;padding:4px 7px;text-align:left;vertical-align:top} table.menu th{background:#e8eef5}
table.q{width:100%;border-collapse:collapse;margin:10px 0 16px 0;page-break-inside:avoid}
table.q td{border:1px solid #aaa;vertical-align:top;padding:10px 12px}
table.q td.txt{width:36%;background:#fafafa} table.q td.vis{width:64%}
.ans{background:#eef4fa;border-left:4px solid #1f5f99;padding:5px 8px} .tag{font-size:11.5px;color:#333}
.fig{margin-bottom:10px} table.heat{border-collapse:collapse;width:100%;font-size:12px}
table.heat th,table.heat td{border:1px solid #999;padding:4px 6px} table.heat th{background:#e8eef5} th.rl{text-align:left;background:#f3f3f3}
.foot{font-size:11px;color:#333;margin-top:14px;border-top:1px solid #aaa;padding-top:6px}
"""


def build_explorer(opps, all_s, comp_s, sess_s, comp_sess_s, comps, sessions, n_students, csv_name):
    multi = len(sessions) >= 2
    Q = []   # each: angle, question, why, look, answer, cannot, good, section, visuals

    def add(angle, question, why, look, answer, cannot, good, section, visuals):
        Q.append(dict(angle=angle, question=question, why=why, look=look, answer=answer, cannot=cannot,
                      good=good, section=section, visuals=visuals))

    # ---- A. trust
    lows = low_cells(comp_sess_s, comps, sessions)
    p, t, pe, n = coverage_triplet(all_s)
    low_names = []
    for c in comps:
        bad = []
        for x in sessions:
            pp, tt, ee, nn_ = coverage_triplet(comp_sess_s[(c, x)])
            if "Low" in (cov_label(pp, nn_), cov_label(tt, nn_), cov_label(ee, nn_)):
                bad.append(x)
        if bad:
            low_names.append(f"{c} ({and_join(bad)})")
    add("A. Can I trust the record?",
        "How much of the routine could be observed, in each component and session?",
        "Every count depends on it. A pattern from a low-coverage cell describes only the part you could see.",
        "The colour of each cell: green is High, amber is Partial, red is Low. Each cell shows how many opportunities had initial performance recorded and each support level judged.",
        f"Overall, initial performance was recorded in {cov_cell_pct(p, n)}, teacher support was judged in {cov_cell_pct(t, n)}, and peer support in {cov_cell_pct(pe, n)}. "
        + (f"Coverage was Low in {and_join(low_names)}. The cell colours show where." if lows else "No component and session had Low coverage."),
        "What happened in the opportunities you could not observe. A support level of 0 means that source was seen and gave no help; NO means it could not be seen; initial performance Not Recorded means the first attempt was not seen.",
        "Methods and limitations", "1", [coverage_heat(comp_sess_s, comps, sessions)])

    # ---- B. struggle
    starts = []
    for c in comps:
        s = comp_s[c]
        best = max("012", key=lambda k: s["init_counts"].get(k, 0))
        starts.append(f"{c}: most began at {best} ({LEVEL_MEANING[best]}), {s['init_counts'].get(best, 0)} of {s['init_recorded']} recorded opportunities")
    rows = [(c, [("0", comp_s[c]["init_counts"].get("0", 0), RED), ("1", comp_s[c]["init_counts"].get("1", 0), AMBER),
                 ("2", comp_s[c]["init_counts"].get("2", 0), GREEN),
                 ("Not recorded", comp_s[c]["init_counts"].get("Not Recorded", 0), GRAY)]) for c in comps]
    add("B. Where do students struggle?",
        "Where did students begin, before any help, in each component?",
        "The starting point shows how demanding each component was at the outset.",
        "0 is incorrect or no relevant action, 1 is partial or unclear, 2 is correct. A longer green bar means more students began correctly.",
        "; ".join(starts) + ".",
        "Why students began there.", "Results", "2",
        [svg_stacked_multi("Initial performance, by component (opportunities)", rows)])

    fig_codes = svg_grouped_bars(
        "Difficulty events by code and component", comps, [CODE_FULL[c] for c in "UPEO"],
        [[comp_s[c]["code_counts"].get(code, 0) for c in comps] for code in "UPEO"], "Difficulty events")
    add("B. Where do students struggle?",
        "Which kinds of difficulty appeared in each component?",
        "The same count of difficulty can mean different things: not knowing what to do (U), losing the order (P), not beginning (E), or unclear (O).",
        "Compare bar heights within a component, then across components. A code in more than half of a component's events is the one the report interprets.",
        " ".join(top_code_text(comp_s[c]).replace("Most frequent difficulty:", f"{c}: most frequent was").replace("No difficulty events were recorded.", f"{c}: none recorded.") for c in comps),
        "Why a difficulty occurred. An event with two codes counts under each.", "Results, Discussion", "2", [fig_codes])

    # ---- E. change (kinds over sessions)
    if multi:
        figs, parts = [], []
        for c in comps:
            top = max(comp_s[c]["code_counts"], key=lambda k: comp_s[c]["code_counts"][k]) if comp_s[c]["code_counts"] else None
            figs.append(svg_grouped_bars(f"{c}: difficulty codes by session", sessions, [CODE_FULL[k] for k in "UPEO"],
                                         [[comp_sess_s[(c, x)]["code_counts"].get(k, 0) for x in sessions] for k in "UPEO"], "Difficulty events"))
            if top:
                per = [(comp_sess_s[(c, x)]["code_counts"].get(top, 0), comp_sess_s[(c, x)]["diff_events"]) for x in sessions]
                parts.append(f"{c}: {top} was recorded in {by_session_phrase(sessions, per, 'difficulty events')}")
        add("E. Did anything change across sessions?",
            "Does the kind of difficulty change from session to session?",
            "A kind of difficulty that stays the same across sessions may belong to the routine's structure. One that moves may belong to that session's content.",
            "One chart per component. Follow one colour across the sessions.",
            "; ".join(parts) + ".",
            "Which explanation is right. The question differs by session.", "Discussion", "5", figs)

    # ---- C. help
    rows = []
    for name, s in [("All components", all_s)] + [(c, comp_s[c]) for c in comps]:
        rows.append((name, [("Teacher only", s["t_only"], BLUE), ("Peer only", s["p_only"], ORANGE), ("Both", s["both"], PURPLE),
                            ("No support event", s["n"] - s["assist"], GRAY)]))
    add("C. Who helped, and with what?",
        "Who helped: the teacher, a peer, both, or no one?",
        "Shows how much help came from classmates in a routine built to include peer interaction.",
        "Blue is teacher only, orange is peer only, purple is both, gray is no support event.",
        f"Across all components, the teacher alone helped in {all_s['t_only']} opportunities, a peer alone in {all_s['p_only']}, and both in {all_s['both']}.",
        "Whether help was needed. Teacher help is easier for the teacher-observer to see, so blue may look larger than it was. Gray means no help was seen, not that none happened after you moved on.",
        "Results, Classroom planning", "3", [svg_stacked_multi("Who helped, by component (opportunities)", rows)])

    short = [FUNC_SHORT[f] for f in "TMPLE"]
    f_src = svg_grouped_bars("Support functions marked, by source", short, ["Teacher support events", "Peer support events"],
                             [[all_s["t_funcs"].get(f, 0) for f in "TMPLE"], [all_s["p_funcs"].get(f, 0) for f in "TMPLE"]], "Letters marked")
    f_t = svg_grouped_bars("Teacher functions, by component", short, comps,
                           [[comp_s[c]["t_funcs"].get(f, 0) for f in "TMPLE"] for c in comps], "Letters marked")
    f_p = svg_grouped_bars("Peer functions, by component", short, comps,
                           [[comp_s[c]["p_funcs"].get(f, 0) for f in "TMPLE"] for c in comps], "Letters marked")
    add("C. Who helped, and with what?",
        "What was the help about?",
        "Function letters show whether help was about the task (T), checking (M), the procedure (P), language (L), or beginning (E).",
        "The tallest bars. Compare teacher with peer, then compare components.",
        f"Among {all_s['t_count']} teacher support events: {_top_funcs(all_s['t_funcs'])}. Among {all_s['p_count']} peer support events: {_top_funcs(all_s['p_funcs'])}.",
        "Whether the help worked. An event with three letters counts under three functions.", "Results, Discussion", "3", [f_src, f_t, f_p])

    ev = [o for o in opps if o["diff_codes"] and o["has_help"]]
    rows, bits = [], []
    for code in "UPEO":
        sub = [o for o in ev if code in o["diff_codes"]]
        vals = [sum(1 for o in sub if f in o["t_funcs"] or f in o["p_funcs"]) for f in "TMPLE"]
        rows.append((CODE_FULL[code], vals, f"{len(sub)} events"))
        if sub and code != "O":
            top = max("TMPLE", key=lambda f: vals["TMPLE".index(f)])
            bits.append(f"for {code}, {FUNC_LABELS[top]} was marked most often ({vals['TMPLE'.index(top)]} of {len(sub)} events)")
    add("C. Who helped, and with what?",
        "Does the help match the difficulty?",
        "If help about the procedure follows procedure difficulty, the help and the difficulty point to the same part of the routine.",
        "Rows are difficulty codes, columns are function letters, darker means more events. Look for dark cells along the expected pairs (P with P, U with T and M, E with E).",
        "Among difficulty events followed by help, " + "; ".join(bits) + ".",
        "Independent confirmation. One observer coded both, so a match shows consistency only.", "Discussion", "2 and 3",
        [heat_table("Difficulty code", [FUNC_SHORT[f] for f in "TMPLE"], rows, "Events followed by help")])

    # ---- D. what followed
    rows = []
    for c in comps:
        for src, key in (("Teacher", "t_resp"), ("Peer", "p_resp")):
            r = comp_s[c][key]
            rows.append((f"{c}: {src}", [("Completed", r["completed"], GREEN), ("Partly", r["partial"], AMBER),
                                          ("Not completed", r["not_completed"], RED), ("Not observed", r["not_observed"], GRAY)]))
    comp_bits = "; ".join(f"{c}: {comp_s[c]['resp_completed']} of {comp_s[c]['resp_observed']}" for c in comps)
    add("D. What followed help?",
        "What followed help, in each component?",
        "Shows whether the expected action was completed after help.",
        "Green is completed, amber partly, red not completed, gray not observed. Compare components.",
        f"The expected action was completed in {all_s['resp_completed']} of {all_s['resp_observed']} support events with an observed response ({comp_bits}).",
        "Whether the help caused the result. Teacher and peer rows are different events, not a contest. What followed a difficulty that had no help is not recorded.", "Results", "4",
        [svg_stacked_multi("Response after support (support events)", rows)])

    rows, bits = [], []
    for code in "UPEO":
        res = {"completed": 0, "partial": 0, "not_completed": 0, "not_observed": 0}
        for o in opps:
            if code in o["diff_codes"]:
                if o["t_event"]:
                    k = classify_response(o["t_resp"])
                    if k in res:
                        res[k] += 1
                if o["p_event"]:
                    k = classify_response(o["p_resp"])
                    if k in res:
                        res[k] += 1
        tot = sum(res.values())
        rows.append((CODE_FULL[code], [res["completed"], res["partial"], res["not_completed"], res["not_observed"]], f"{tot} events"))
        obs_n = res["completed"] + res["partial"] + res["not_completed"]
        if code != "O" and obs_n:
            bits.append(f"{code}: completed in {res['completed']} of {obs_n}")
    add("D. What followed help?",
        "After which kinds of difficulty was the action most often left unfinished?",
        "Points to the kinds of difficulty that help alone did not resolve.",
        "Rows are difficulty codes, columns are what followed. Darker means more support events.",
        "Support events with an observed response, by the code on the opportunity: " + "; ".join(bits) + ".",
        "Why. The counts are small, and an event with two codes counts under each.", "Discussion, Classroom planning", "4",
        [heat_table("Difficulty code", ["Completed", "Partly", "Not completed", "Not observed"], rows, "Support events")])

    # ---- E. change (amount)
    if multi:
        keys = [("diff", "Difficulty events", "diff_events"), ("teacher", "Teacher support events", "t_count"), ("peer", "Peer support events", "p_count")]
        figs, verdicts = [], []
        for key, name, field in keys:
            obs = [sess_s[x][field] for x in sessions]
            lo = [possible_ranges(sess_s[x])[key][0] for x in sessions]
            hi = [possible_ranges(sess_s[x])[key][1] for x in sessions]
            figs.append(svg_range_bars(f"{name} by session, with the range each could have had", sessions, obs, lo, hi, name))
            seen = []
            for a, b in zip(sessions[:-1], sessions[1:]):
                txt = change_text(possible_ranges(sess_s[a])[key], possible_ranges(sess_s[b])[key], a, b)
                if not txt.startswith("Cannot tell"):
                    first = txt.split(",")[0]
                    seen.append(f"{a} to {b} ({first[0].lower() + first[1:]})")
            verdicts.append(f"{name}: " + (and_join(seen) if seen else "no change can be seen"))
        add("E. Did anything change across sessions?",
            "Can the change between sessions be seen?",
            "Some opportunities could not be observed, so a count can hide a range. A change counts only when the ranges of two sessions do not overlap.",
            "Each bar is what was observed. The line is the most it could have been if every unobserved opportunity had counted. Compare the lines of neighbouring sessions.",
            "Can the change be seen? " + ". ".join(verdicts) + ".",
            "Learning or fading of support. The question differs by session.", "Results", "5", figs)

        add("E. Did anything change across sessions?",
            "Did who helped change from session to session?",
            "Shows whether teacher help or peer help rose or fell.",
            "Blue and orange bars by session.",
            f"Teacher support events: {by_session_phrase(sessions, [(sess_s[x]['t_count'], sess_s[x]['n']) for x in sessions], 'opportunities')}. "
            f"Peer support events: {by_session_phrase(sessions, [(sess_s[x]['p_count'], sess_s[x]['n']) for x in sessions])}.",
            "Why. Coverage also differs by session, so read this next to the previous question.", "Results", "5",
            [svg_grouped_bars("Support events by session (all components)", sessions, ["Teacher support events", "Peer support events"],
                              [[sess_s[x]["t_count"] for x in sessions], [sess_s[x]["p_count"] for x in sessions]], "Support events")])

    # ---- F. spread
    sp = spread_info(opps, all_s, n_students)
    by_student = Counter(o["student"] for o in opps if o["diff_codes"])
    students = sorted({o["student"] for o in opps if o["student"]}, key=natural_key)
    ranked = sorted((by_student.get(s_, 0) for s_ in students), reverse=True)
    ordinals = ["1st", "2nd", "3rd"] + [f"{i}th" for i in range(4, len(ranked) + 1)]
    add("F. How widely was it spread?",
        "Is the difficulty a few students or many?",
        "Tells you whether to look at the routine or at particular students or pairings.",
        "Students are ranked by how many difficulty events they had, and are not named. A steep drop means a few students carry most events. A flat set of bars means it is widespread.",
        f"Difficulty events were recorded for {sp['k']} of {n_students} focal students. The {sp['r']} with the most accounted for {sp['top_diff']} of {sp['d']}{pct(sp['top_diff'], sp['d'])} events.",
        "Who the students are. Use the Data Sheet for that.", "Results, Classroom planning", "6",
        [svg_grouped_bars("Difficulty events per student, ranked", ordinals, ["Difficulty events"], [ranked], "Difficulty events")])

    classes = sorted({o["class"] for o in opps if o["class"]})
    if len(classes) >= 2:
        rows = []
        for cl in classes:
            sub = [o for o in opps if o["class"] == cl]
            row = []
            for c in comps:
                g = [o for o in sub if o["component"] == c]
                row.append(sum(1 for o in g if o["diff_codes"]))
            rows.append((cl, row, f"{sum(1 for o in sub if o['diff_codes'])} of {len(sub)} opportunities"))
        add("F. How widely was it spread?",
            "Do both classes show the same patterns?",
            "Checks whether a pattern belongs to one class.",
            "Compare the rows. Classes differ in size, so read each cell against that class's opportunities (shown in the last column).",
            "; ".join(f"{cl}: {extra}" for cl, _, extra in rows) + ".",
            "Why. Classes differ in size and conditions.", "Discussion", "6",
            [heat_table("Class", [f"{c} (difficulty events)" for c in comps], rows, "All components")])

    # ---- G. notes
    rows = []
    for c in comps:
        g = [o for o in opps if o["component"] == c and o["note"]]
        rows.append((c, [sum(1 for o in g if o["diff_codes"]), sum(1 for o in g if not o["diff_codes"])], f"{len(g)} notes"))
    nd = sum(1 for o in opps if o["note"] and o["diff_codes"]); nn = sum(1 for o in opps if o["note"] and not o["diff_codes"])
    add("G. What do the notes add?",
        "What do the observer notes add?",
        "Notes hold context the codes cannot: pace, seating, mood, helping others.",
        "How many notes sit on difficulty events and how many on opportunities with none. Then read them in section 8 of the Teacher Report.",
        f"{nd + nn} notes were recorded: {nd} on difficulty events and {nn} on opportunities with no difficulty coded.",
        "Notes are not coded or analyzed here.", "Discussion", "8",
        [heat_table("Component", ["Notes on difficulty events", "Notes on opportunities with no difficulty"], rows, "All notes")])

    Q.sort(key=lambda q: q["angle"][0])   # keep each angle together, in order A to G

    # ---- assemble the page
    out = ['<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>QOD Question Explorer</title>'
           f"<style>{EXPLORER_CSS}</style></head><body>",
           f"<h1>QOD Question Explorer</h1>",
           f'<p class="sub">Generated from {_xml(csv_name)}. Script version {SCRIPT_VERSION}. {all_s["n"]} opportunities, {len(sessions)} sessions, {n_students} focal students.</p>',
           _inline_html(f"> **Purpose:** gives you {len(Q)} questions you can ask of your QOD data, each next to the picture or table that answers it. "
                        "**How it helps:** you pick the questions that fit the angle you want to take, and the picture shows you the answer without hunting through the report. "
                        "**Where it serves:** analysis and write-ups, and any time you ask 'what does my data say about ...?'"),
           "<h2>How to use this page</h2>",
           "<p>You do not need every question. Read the menu, pick the angle you want to lean into, and go to those questions. "
           "Each question has four short parts: why ask it, what to look at, what your data show, and what it cannot tell you. "
           "The <b>Good for</b> line says where the answer fits (Results, Discussion, Methods, or Classroom planning). "
           "Every picture comes from your CSV, and the counts match the Teacher Report.</p>"]
    menu = ['<table class="menu"><tr><th>#</th><th>Angle</th><th>Question</th><th>Good for</th><th>Teacher Report section</th></tr>']
    for i, q in enumerate(Q, start=1):
        menu.append(f"<tr><td>{i}</td><td>{_xml(q['angle'])}</td><td>{_xml(q['question'])}</td><td>{_xml(q['good'])}</td><td>{_xml(q['section'])}</td></tr>")
    menu.append("</table>")
    out.append("<h2>Pick your angle</h2>" + "".join(menu))
    last = None
    for i, q in enumerate(Q, start=1):
        if q["angle"] != last:
            out.append(f"<h2>{_xml(q['angle'])}</h2>")
            last = q["angle"]
        txt = (f"<h3>Q{i}. {_xml(q['question'])}</h3>"
               f"<p><b>Why ask it.</b> {_xml(q['why'])}</p>"
               f"<p><b>What to look at.</b> {_xml(q['look'])}</p>"
               f"<p class=\"ans\"><b>What your data show.</b> {_xml(q['answer'])}</p>"
               f"<p><b>What it cannot tell you.</b> {_xml(q['cannot'])}</p>"
               f"<p class=\"tag\">Good for: {_xml(q['good'])}. More detail: Teacher Report section {_xml(q['section'])}.</p>")
        vis = "".join(f'<div class="fig">{v}</div>' for v in q["visuals"])
        out.append(f'<table class="q"><tr><td class="txt">{txt}</td><td class="vis">{vis}</td></tr></table>')
    out.append('<div class="foot">Counts only. QOD has no norms, so nothing here is normal or abnormal. These pictures describe recorded patterns. '
               "They do not diagnose causes or prescribe action. Observations were recorded live by one teacher-observer and were not independently checked. "
               "Student codes do not appear on this page.</div></body></html>")
    return "".join(out)


def _inline_html(md_line):
    """One markdown line starting with '> ' as a small subtitle paragraph."""
    return f'<p class="sub">{_inline(md_line[2:])}</p>'


# ----------------------------------------------------------------------
# Which sections to print, and the main routine
# ----------------------------------------------------------------------
def selected_sections():
    if REPORT_MODE == "short":
        chosen = set(SHORT_SECTIONS)
    elif REPORT_MODE == "custom":
        chosen = set(CUSTOM_SECTIONS)
    else:
        chosen = set(SECTION_INFO)
    chosen.add(1)  # coverage always prints
    return sorted(chosen & set(SECTION_INFO))


# ----------------------------------------------------------------------
# WEBSITE NAVIGATION (links on the Start Here page, and the Previous / Main Menu / Next bar)
# ----------------------------------------------------------------------
SITE_NAV_SCRIPT = "site-files/nav.js"   # in the top folder of the workspace


def add_site_navigation(pkg: Path) -> None:
    """Make file names on the Start Here page clickable, and load the site's navigation bar on every page."""
    start = pkg / START_HERE_NAME
    page = start.read_text(encoding="utf-8")

    def link_code(m):
        path, extra = m.group(1), m.group(2) or ""
        out = f'<a href="{path}"><code>{path}</code></a>'
        if extra:   # "(and .md)": link the text version too
            md_path = path[: -len(".html")] + ".md"
            out += f' (and <a href="{md_path}"><code>.md</code></a>)'
        return out
    page = re.sub(r"<code>((?:%s|%s|%s)/[^<\s]+\.(?:html|md))( \(and \.md\))?</code>"
                  % (RESULTS_DIR, GUIDES_DIR, BACKEND_DIR), link_code, page)

    # The names in "Read in this order" link to their files too.
    for name, rel in [("QOD_Data_Checks", f"{BACKEND_DIR}/{CHECKS_NAME}"),
                      ("QOD_OnePage_Class_Sheet", f"{RESULTS_DIR}/{ONEPAGE_NAME}"),
                      ("QOD_Teacher_Report", f"{RESULTS_DIR}/{HTML_NAME}"),
                      ("QOD_Question_Explorer", f"{RESULTS_DIR}/{EXPLORER_NAME}"),
                      ("QOD_Analysis_Guide", f"{GUIDES_DIR}/{ANALYSIS_GUIDE_NAME}"),
                      ("QOD_Classroom_Use_Guide", f"{GUIDES_DIR}/{CLASSROOM_GUIDE_NAME}"),
                      ("QOD_Data_Sheet", f"{BACKEND_DIR}/{DATASHEET_NAME}")]:
        page = page.replace(f"<strong>{name}</strong>", f'<strong><a href="{rel}">{name}</a></strong>', 1)
    start.write_text(page, encoding="utf-8")

    for f in sorted(pkg.rglob("*.html")):
        depth = len(f.relative_to(pkg).parts)          # 1 for Start Here, 2 for pages in a group folder
        src = "../" * (depth + 1) + SITE_NAV_SCRIPT
        text = f.read_text(encoding="utf-8")
        if SITE_NAV_SCRIPT not in text:
            text = text.replace("</head>", f'<script src="{src}" defer></script></head>', 1)
            f.write_text(text, encoding="utf-8")


def generate_report(csv_path: Path, out_dir: Path) -> None:
    opps, excluded, _cols = read_opportunities(csv_path)
    if not opps:
        raise ValueError("No opportunities were found after reading the CSV.")

    sessions = sorted({o["session"] for o in opps if o["session"]}, key=natural_key)
    students = sorted({o["student"] for o in opps if o["student"]}, key=natural_key)
    seen = []
    for o in opps:
        if o["component"] not in seen:
            seen.append(o["component"])
    comps = [c for c in COMPONENT_ORDER if c in seen] + [c for c in seen if c not in COMPONENT_ORDER]

    all_s = summarize(opps)
    comp_s = {c: summarize([o for o in opps if o["component"] == c]) for c in comps}
    sess_s = {x: summarize([o for o in opps if o["session"] == x]) for x in sessions}
    comp_sess_s = {(c, x): summarize([o for o in opps if o["component"] == c and o["session"] == x])
                   for c in comps for x in sessions}
    n_students = len(students)

    pkg = out_dir / f"{PACKAGE_NAME}_{csv_path.stem}"
    d_results, d_guides, d_back = pkg / RESULTS_DIR, pkg / GUIDES_DIR, pkg / BACKEND_DIR
    for d in (d_results, d_guides, d_back):
        d.mkdir(parents=True, exist_ok=True)

    selected = selected_sections()
    builders = {
        1: lambda: section_coverage(all_s, sess_s, comp_s, comp_sess_s, comps, sessions),
        2: lambda: section_difficulty(comp_s, comps, n_students),
        3: lambda: section_support(all_s, comp_s, comps),
        4: lambda: section_response(all_s, comp_s, comps),
        5: lambda: section_sessions(sess_s, comp_sess_s, comps, sessions),
        6: lambda: section_spread(opps, all_s, n_students),
        7: lambda: section_questions(opps, all_s, comp_s, comps, n_students),
        8: lambda: section_notes(opps, comps),
    }
    figures = build_figures(all_s, comp_s, sess_s, comp_sess_s, comps, sessions)

    lines = []
    lines.extend(section_header(opps, sessions, students, csv_path.name, excluded, all_s))
    lines.extend(section_how_to_read(selected))
    for num in selected:
        sec = builders[num]()
        purpose, weight, risk = SECTION_META[num]
        subtitle = [f"> **Purpose:** {purpose} **Weight:** {weight}. **Risk:** {risk}", ""]
        sec = sec[:2] + subtitle + figures.get(num, []) + sec[2:]   # purpose line, then charts, right under the heading
        lines.extend(sec)
    lines.append("---")
    lines.append(FOOTER)

    (d_results / OUTPUT_NAME).write_text("\n".join(l for l in lines if not l.startswith(FIG_PREFIX)), encoding="utf-8")
    if MAKE_HTML:
        (d_results / HTML_NAME).write_text(md_to_html(lines, REPORT_TITLE), encoding="utf-8")
        (d_results / ONEPAGE_NAME).write_text(build_onepage(all_s, comp_s, sess_s, comps, sessions, n_students), encoding="utf-8")
        (d_results / EXPLORER_NAME).write_text(
            build_explorer(opps, all_s, comp_s, sess_s, comp_sess_s, comps, sessions, n_students, csv_path.name), encoding="utf-8")
        (d_back / DATASHEET_NAME).write_text(build_datasheet(opps, sessions, csv_path.name), encoding="utf-8")
        (d_guides / ANALYSIS_GUIDE_NAME).write_text(md_to_html(
            build_analysis_guide(opps, all_s, comp_s, sess_s, comp_sess_s, comps, sessions, n_students),
            "QOD Analysis Guide"), encoding="utf-8")
        (d_guides / CLASSROOM_GUIDE_NAME).write_text(md_to_html(
            build_classroom_guide(opps, all_s, comp_s, sess_s, comp_sess_s, comps, sessions, n_students),
            "QOD Classroom Use Guide"), encoding="utf-8")
        R, G, B = "Results and visuals", "How-to guide", "Backend and checks"
        files = [
            (f"{RESULTS_DIR}/{HTML_NAME} (and .md)", R, "Teacher and researcher",
             "The full report in eight sections: coverage, struggles, help, what followed, sessions, spread, questions, notes.",
             "Shows where in the routine students struggle and what help happened, with a reading key on every section so no count is misread.",
             "Planning your teaching, and the source of tables and charts for a write-up."),
            (f"{RESULTS_DIR}/{ONEPAGE_NAME}", R, "Teacher",
             "The whole class on one page, with no student codes.",
             "Lets you skim coverage, difficulty, help, and sessions in one view.",
             "A quick look before planning, or a handout for colleagues."),
            (f"{RESULTS_DIR}/{EXPLORER_NAME}", R, "Researcher",
             "Analysis questions, each next to the chart or table that answers it.",
             "You pick the questions that fit the angle you want to take, and the picture answers them without hunting through the report.",
             "Analysis and write-ups. No student codes."),
            (f"{GUIDES_DIR}/{ANALYSIS_GUIDE_NAME}", G, "Researcher",
             "Eight steps for turning the report into sentences about your research question.",
             "Each step gives a direction, an example written from your own data, and a sentence frame.",
             "Writing up results and analysis."),
            (f"{GUIDES_DIR}/{CLASSROOM_GUIDE_NAME}", G, "Teacher",
             "Ideas to consider for your class, tied to the patterns in your data.",
             "Each idea says what to look for the next time you run QOD.",
             "Your own planning, as proposals and not findings."),
            (f"{BACKEND_DIR}/{DATASHEET_NAME}", B, "Researcher only (has student codes)",
             "The raw data from your CSV, organized into one table per session.",
             "Lets you check any number against the original entries and the paper sheets.",
             "Verification, and a possible appendix after codes are handled under your ethics plan."),
            (f"{BACKEND_DIR}/{CHECKS_NAME}", B, "Researcher only",
             "Observation gaps and entries that may need a second look.",
             "Tells you what to compare with the paper sheets before you trust the counts.",
             "Your methods and limitations. The first file to read."),
        ]
        (pkg / START_HERE_NAME).write_text(md_to_html(
            build_start_here(csv_path.name, all_s["n"], len(sessions), n_students, files), "QOD Output Package: start here"),
            encoding="utf-8")
        add_site_navigation(pkg)

    flags = run_data_checks(opps)
    write_checks(flags, coverage_gaps(comp_sess_s, comps, sessions), d_back / CHECKS_NAME)

    print(f"Using data file: {csv_path.name}")
    print(f"Output package written to: {pkg}")
    print(f"Open {START_HERE_NAME} first. Open the .html files in a browser, then Print or Save as PDF.")
    print(f"Researcher checks: {len(flags)} entries flagged (see {CHECKS_NAME}).")


if __name__ == "__main__":
    script_dir = Path(__file__).resolve().parent
    generate_report(find_csv_file(script_dir), script_dir)
