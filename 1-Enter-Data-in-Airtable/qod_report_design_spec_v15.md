# QOD Report Design Spec (v15)

Replaces v14. Matches the instrument v4 sheet, the report script [`generate_qod_report_v9.py`](https://github.com/VernonMui/claude-workspace/blob/main/2-Export-Data-and-Run/generate_qod_report_v9.py), and the Airtable build guide v8. Where this spec and the script ever disagree, fix whichever one is wrong and note it in the decisions log ([`README_QOD_File_Map_v7.md`](../0-Start-Here/README_QOD_File_Map_v7.md)). What changed from v14: only file names (the README is v7 and the build guide is v8). What changed from v13 to v14: what 0 and NO mean and the rule that function letters belong only where help was given (section 3), and the reading note on 0, NO, and Not Recorded that every report carries (section 4).

**The sheet.** One sheet per class and session. Each focal student has three component blocks. Each block has: **Initial performance** (0-2), **Observable difficulty** (one box: U, P, E, O), **Support level** (a Teacher row 0-2 and a Peer row 0-3, or NO), **Support function** (letters T, M, P, L, E, one set for the Teacher row and one for the Peer row), **Response after support**, and a **Factual note**. Under the Struggle / Help / Result bands. Difficulty can be coded even when no one helped.

## 1. Units: name one in every sentence

* **Session:** one run of the routine (for example, Session 1).
* **Opportunity:** one focal student, in one component, in one session.
* **Support row:** the Teacher row or the Peer row within an opportunity.
* **Support event:** a Teacher row at level 1-2, or a Peer row at level 1-3.
* **Difficulty event:** an opportunity with at least one difficulty code, whether or not help followed. There is one difficulty box per opportunity, not one per support row. A difficulty event has one of three statuses:
  * **Followed by help:** the teacher level or the peer level is 1 or higher.
  * **No help recorded:** both levels are 0.
  * **Support not judged:** no level is 1 or higher, and at least one level is NO.
* **Student:** a distinct focal code (S01, S02, ...).
* **Could not be judged (opportunity):** no support event, and at least one level is NO with the other 0 or NO.

## 2. Data structure (Opportunities table and CSV)

All records sit in one `Opportunities` table (108 rows in the current data: 4 sessions x 9 focal students x 3 components; Sessions 1 to 3 were the pilot), exported as CSV.

| Field group | Fields |
|---|---|
| Identifiers and context | `Opportunities` (record label), `Session`, `Student` (S01-S09), `Class`, `Component` |
| Initial and difficulty | `Initial Performance` (0, 1, 2, Not Recorded), `Observable Difficulty` (U, P, E, O; one or more), `Factual Notes` (the script also accepts `Observer Notes`) |
| Teacher support | `Teacher Support Level` (0, 1, 2, NO), `Teacher Support Function` (T, M, P, L, E), `Teacher Response After Support` (0, 1, 2, Loop, NO) |
| Peer support | `Peer Support Level` (0, 1, 2, 3, NO), `Peer Support Function` (T, M, P, L, E), `Peer Response After Support` (0, 1, 2, Loop, NO) |
| Computed in Airtable | `Teacher event`, `Peer event`, `Assistance status`, `Below 2, no assistance`, `Difficulty Observed`, `Unsupported Difficulty`, `Entry check` |

**Overlapping letters are deliberate.** P means procedure (a difficulty) and procedural guidance (a function). E means disengagement (a difficulty) and re-engagement (a function). Keep difficulty and function in separate fields. Never search for a bare "P" or "E" without naming the field. Spell the names out in every report and graph.

## 3. Entry rules and checks

These six rules are the single source for the Airtable Entry check, the script's data checks, and the optional Airtable automations (build guide v8, sections 1, 2, and 6).

1. **Initial Performance is Not Recorded:** both support levels are NO and both responses are NO. If the first attempt was not seen, the help cannot be judged. The reason (for example, absent) goes in the notes.
2. **Level 0:** the observer could see that source and it gave no help. The response is Loop and no function letter is marked, because a function letter records what the help was about and no help was given. A difficulty code is allowed (this is "no help recorded"). This holds when the observer saw a difficulty, did not help, and did not see how it ended: the teacher level is 0, not NO. The kind of difficulty is already in Observable Difficulty.
3. **Level 1-3:** the response is 0, 1, 2, or NO; a difficulty code is present; and one or more function letters are marked. A function may be left blank only when the helper's function could not be observed. The script lists these entries for review, and the Airtable Entry check marks them REVIEW. A blank here is a legitimate record, not an error.
4. **Level NO:** the observer could not see whether that source helped. The response is NO, no function letter is marked, and it is never Loop. If the observer saw no help, the level is 0, not NO. (v12 said the response could be NO or Loop and that the report ignored it. That was loose: it let a recording slip pass unseen.)
5. **Loop is only for support level 0.** A level of 1 or higher with Loop, or a level of NO with Loop, is an error.
6. **Function letters: mark every letter that fits what the helper said or did.** There is no limit. (v7 said "up to two." That limit was never printed on the sheet, and 7 of 41 support events in the pilot had three or four letters. See decision 1 in the decisions log.) The report counts every letter marked and prints how many support events had three or more.

* Students whose consent is not confirmed are excluded from every report (`CONSENTED_STUDENTS` in the script).
* The script runs the checks below and writes them to [`QOD_Data_Checks_v9.md`](../3-Results/QOD_Output_Package_v9_QOD_S4_Airtable/3_Backend_and_Checks/QOD_Data_Checks_v9.md). It never changes or removes data: (a) level 1 or higher with no function letter (fine if the help was seen but its function could not be told); (b) function letters at level 0 or NO; (c) a support level of NO whose response is not NO; (d) a Loop response at any level other than 0; (e) support recorded with no difficulty code; (f) initial performance Not Recorded while a support level is not NO (replaces v12's "while both levels were judged"); (g) letters that are not part of the codes.
* **Three different things can go unseen, and each has its own field.** The first attempt not seen: Initial Performance is Not Recorded. Whether a source helped not seen: the support level is NO. What followed help that was seen not observed: Response After Support is NO. A fourth thing has no field: what followed a difficulty that had **no** help (the observer may have watched it end or may have left before it ended). It is recorded as level 0 and the response Loop, with a note in Factual Notes if it matters. The report states that no field records it.
* **0 and NO are not interchangeable.** Level 0 counts as judged: it raises coverage and puts a difficulty under "no help recorded." Level NO counts as not judged: it lowers coverage and widens the possible ranges. Using one for the other changes the numbers.
* **The report counts every entry exactly as recorded,** so a recording slip changes the coverage figures and the possible ranges until it is fixed. An opportunity recorded as judged (level 0) that should have been NO counts as judged, which can make a change between sessions look visible when the corrected ranges would overlap. Fix the entry in Airtable, export again, and rerun.

## 4. Rules for the report

* **Interpretation conditions.** A difficulty code gets an interpretation only if all are true: (1) the component has at least **4** difficulty events; (2) the code is in **more than half** of them, with no tie; (3) the code appears in at least **2** sessions. Never interpret O.
* **No generated explanations of cause.** The report does not print guesses about why a difficulty occurred. The researcher writes each component's steps once (settings `COMPONENT_STEPS`), the report prints them beside the counts, and asks whether the observer notes place the difficulty at one of the steps.
* **Limits are printed once per section,** not once per component. They state that the records describe observable behavior and do not establish why.
* **Prerequisite.** The report prints the number of sessions the routine was practiced before recording (settings `SESSIONS_PRACTICED_BEFORE_RECORDING`) and states that QOD assumes a routine that has been modeled and practiced. It does not check this.
* **Reading note on 0, NO, and Not Recorded.** The Teacher Report's "How to read this report" says what each of the three means, and that "no help recorded" means no help was seen, not that none happened after the observer moved on. The same sentence appears in the reading keys for help (section 3) and what followed (section 4), the Question Explorer's "what it cannot tell you" for coverage, who helped, and what followed help, the Analysis Guide's coverage step, and the one-page sheet's closing note.
* **Coverage.** Counted three ways: opportunities with initial performance recorded, opportunities with the teacher level judged (not NO), and opportunities with the peer level judged. Labels: **High** at 90% or more, **Partial** from 75% to just under 90%, **Low** below 75%. The labels are conventions (settings `COVERAGE_HIGH`, `COVERAGE_PARTIAL`). They describe the record and never block a report.
* **Possible ranges.** For difficulty events, the range is the observed count up to the observed count plus the opportunities whose initial performance was not recorded. For teacher and peer support events, it is the observed count up to the observed count plus the opportunities with a NO level. A change between two sessions is called higher or lower only when their ranges do not overlap. Otherwise the report says the counts alone cannot show a change.
* **Help is counted out of opportunities where it could be judged,** as well as out of all opportunities, because teacher help is easier for the teacher-observer to see than peer help.
* **Percentages.** A percentage appears only in a sentence, never in a table. It appears only when the total is 20 or more, never for 0 or for all of the total, and as a whole number (settings `PERCENT_MIN_TOTAL` and `PERCENT_DECIMALS`). When a sentence lists several totals (for example, three sessions), percentages appear only if every total is 20 or more. Reason: a percentage is easier to read in a sentence, but with small totals it suggests a precision the data do not have.
* **Titles carry no instrument version.** The report version appears once in the header, and the script version is in every output file name.
* **Evidence ladder.** The Analysis Guide grades each interpreted pattern with three tests: initial performance coverage in that component is High; the code appears in at least 2 sessions; the code's events come from more than half of the focal students. All three is Well supported, two is Supported with caution, one or none is Tentative. These are conventions, not statistics. A grade says how steady a pattern is, not why it occurred.
* **Proposals are separate from findings.** The Teacher Report describes and does not prescribe. Ideas for a class appear only in the Classroom Use Guide, labeled as proposals, each tied to a pattern in the data and to what to look for the next time QOD is run. A change is called only when possible ranges do not overlap.
* Report **followed by help**, **no help recorded**, and **support not judged** separately.
* If an event carries more than one code or function, count it under each and say so.
* Never average, sum, take a median, or compute gain scores. Teacher and peer scales stay separate. NO and Loop are reported separately and never treated as zero.
* **Notes** are printed as recorded, in their own section, grouped by whether the opportunity had a difficulty event. They are not coded, counted, or interpreted, and they may include the observer's own reading.
* The report is rule-based: the same data always produce the same text.
* **Reporting conventions** (not statistical tests): the observation-gap list for the researcher at 2 or more opportunities with a NO entry in one component and session; a note on the contrast in help when two components differ by 3 or more opportunities with assistance; a follow-up question when help was followed by partial or no completion in 3 or more support events; a spread flag when the top third of focal students (rounded up) account for more than half of the difficulty events.
* Keep reports at component level. Student codes appear only in the observer notes and in the researcher's data sheet.

## 5. Outputs and report sections

**The output package.** The script writes one folder, [`QOD_Output_Package_v9_<csv name>`](https://github.com/VernonMui/claude-workspace/tree/main/3-Results/QOD_Output_Package_v9_QOD_S4_Airtable) (for example [`QOD_Output_Package_v9_QOD_S4_Airtable`](https://github.com/VernonMui/claude-workspace/tree/main/3-Results/QOD_Output_Package_v9_QOD_S4_Airtable)), next to the CSV, with the script version in every file name. The folder carries the data file's name, so a package made from a new export never overwrites an older one. Files are grouped by what the reader does with them:

* [`00_START_HERE_v9.html`](../3-Results/QOD_Output_Package_v9_QOD_S4_Airtable/00_START_HERE_v9.html): three groups (A. Results and visuals, B. How-to guides, C. Backend and checks), with each file's purpose, how it helps, where it serves, and the order to read them.
* [`1_Results_and_Visuals/`](https://github.com/VernonMui/claude-workspace/tree/main/3-Results/QOD_Output_Package_v9_QOD_S4_Airtable/1_Results_and_Visuals) (the outputs a researcher picks from): [`QOD_Teacher_Report_v9.md`](../3-Results/QOD_Output_Package_v9_QOD_S4_Airtable/1_Results_and_Visuals/QOD_Teacher_Report_v9.md) and `.html` (full report, charts in the `.html`), [`QOD_OnePage_Class_Sheet_v9.html`](../3-Results/QOD_Output_Package_v9_QOD_S4_Airtable/1_Results_and_Visuals/QOD_OnePage_Class_Sheet_v9.html) (one page, class level, no student codes), and [`QOD_Question_Explorer_v9.html`](../3-Results/QOD_Output_Package_v9_QOD_S4_Airtable/1_Results_and_Visuals/QOD_Question_Explorer_v9.html) (14 analysis questions in 7 angles, each beside its visual, with what the data show and what they cannot tell you).
* [`2_How_To_Guides/`](https://github.com/VernonMui/claude-workspace/tree/main/3-Results/QOD_Output_Package_v9_QOD_S4_Airtable/2_How_To_Guides): [`QOD_Analysis_Guide_v9.html`](../3-Results/QOD_Output_Package_v9_QOD_S4_Airtable/2_How_To_Guides/QOD_Analysis_Guide_v9.html) (eight steps for describing results, each with a direction, an example from the user's own data, and a sentence frame) and [`QOD_Classroom_Use_Guide_v9.html`](../3-Results/QOD_Output_Package_v9_QOD_S4_Airtable/2_How_To_Guides/QOD_Classroom_Use_Guide_v9.html) (ideas to consider, shown only for patterns that appear in the data).
* [`3_Backend_and_Checks/`](https://github.com/VernonMui/claude-workspace/tree/main/3-Results/QOD_Output_Package_v9_QOD_S4_Airtable/3_Backend_and_Checks) (good to have, with student codes): [`QOD_Data_Sheet_v9.html`](../3-Results/QOD_Output_Package_v9_QOD_S4_Airtable/3_Backend_and_Checks/QOD_Data_Sheet_v9.html) (the raw data, organized) and [`QOD_Data_Checks_v9.md`](../3-Results/QOD_Output_Package_v9_QOD_S4_Airtable/3_Backend_and_Checks/QOD_Data_Checks_v9.md) (observation gaps and entries to look at again).
* If the folder holds more than one CSV, the script uses the most recently saved one and prints its name.

**The Question Explorer.** Each question has a fixed shape: why you would ask it, what to look at, what your data show, what the data cannot tell you, and what it is good for. The "what your data show" text is built from the counts by the same rules as the report (no cause, no averages, ranges before any "higher" or "lower"). It contains no student codes. The 14 questions are grouped by angle: A trust, B struggle, C help, D what followed, E change, F spread, G notes.

**Which output is for what.** The Teacher Report is written for anyone who runs QOD (teachers, coaches, researchers), so it includes reading keys, limits, and questions. It is not a thesis chapter and does not assume you are writing one. A researcher who is writing one copies its tables and charts and writes the text from the Results draft. The one-page sheet is for skimming. The Question Explorer is for picking a question and seeing its visual. The data sheet is the appendix-style copy of the raw data.

Each report section starts with a **Purpose, Weight, and Risk** line under its heading, and carries a three-line key: what it shows, how to read it, what it cannot tell you. The "How to read this report" table lists the purpose and weight of every section. Weights are the researcher's judgment and are set in `SECTION_META` in the script.

| # | Question | Data used |
|---|---|---|
| 1 | Can I trust this record? | Coverage three ways, by session and by component, with labels. Always printed. |
| 2 | Where do students struggle? | The component's steps (written by the researcher), difficulty codes, interpretation only when section 4 conditions are met, a prompt to check the notes against the steps, limits once. |
| 3 | What help happened, and from whom? | Teacher only, peer only, both; counts out of opportunities judged; functions by source; initial performance at help. |
| 4 | What followed the help? | Response after support by source and component. |
| 5 | Did it change across sessions? | The same measures split by session, with possible ranges, a "can the change be seen" table, and a reading guide. |
| 6 | Is it a few students or many? | Counts only, no student codes. |
| 7 | Questions to consider | At most three questions, in a fixed order: the recurring difficulty with the most events; a concentration in a few students; then the next recurring difficulty, then what remained unfinished after help. Each difficulty question names the code and the component, lists the component's steps, and prints the observer notes on those events so they can be read without turning pages. |
| 8 | Observer notes | Every note as recorded, grouped into notes on difficulty events and notes on opportunities with no difficulty coded. |

Section chooser: `REPORT_MODE` is "full", "short" (sections 1, 2, 3, 7), or "custom". Section 1 always prints.

**Footer (always printed).** This report presents descriptive observations from a small focal sample. Observations were recorded live by the teacher-researcher, as the only observer, and were not independently checked for inter-rater agreement. Recorded events do not necessarily represent different students. Performance, support, and response ratings are reported as separate ordinal categories and are not combined into averages or composite scores. Thresholds are reporting conventions, not statistical tests. Observed patterns do not establish the causes of student actions or difficulties.

**Where to find these files here.** The script writes the package next to the CSV. In this workspace it has been moved to [3-Results](https://github.com/VernonMui/claude-workspace/tree/main/3-Results/QOD_Output_Package_v9_QOD_S4_Airtable). Open: [00_START_HERE_v9.html](../3-Results/QOD_Output_Package_v9_QOD_S4_Airtable/00_START_HERE_v9.html), [QOD_OnePage_Class_Sheet_v9.html](../3-Results/QOD_Output_Package_v9_QOD_S4_Airtable/1_Results_and_Visuals/QOD_OnePage_Class_Sheet_v9.html), [QOD_Question_Explorer_v9.html](../3-Results/QOD_Output_Package_v9_QOD_S4_Airtable/1_Results_and_Visuals/QOD_Question_Explorer_v9.html), [QOD_Teacher_Report_v9.html](../3-Results/QOD_Output_Package_v9_QOD_S4_Airtable/1_Results_and_Visuals/QOD_Teacher_Report_v9.html), [QOD_Teacher_Report_v9.md](../3-Results/QOD_Output_Package_v9_QOD_S4_Airtable/1_Results_and_Visuals/QOD_Teacher_Report_v9.md), [QOD_Analysis_Guide_v9.html](../3-Results/QOD_Output_Package_v9_QOD_S4_Airtable/2_How_To_Guides/QOD_Analysis_Guide_v9.html), [QOD_Classroom_Use_Guide_v9.html](../3-Results/QOD_Output_Package_v9_QOD_S4_Airtable/2_How_To_Guides/QOD_Classroom_Use_Guide_v9.html), [QOD_Data_Checks_v9.md](../3-Results/QOD_Output_Package_v9_QOD_S4_Airtable/3_Backend_and_Checks/QOD_Data_Checks_v9.md), [QOD_Data_Sheet_v9.html](../3-Results/QOD_Output_Package_v9_QOD_S4_Airtable/3_Backend_and_Checks/QOD_Data_Sheet_v9.html).

## 6. Sample output

The hypothetical sample is removed. The real sample is the output package made from the four-session CSV ([`QOD_Output_Package_v9_QOD_S4_Airtable`](https://github.com/VernonMui/claude-workspace/tree/main/3-Results/QOD_Output_Package_v9_QOD_S4_Airtable)). The Airtable build guide v6 holds a small hypothetical test set with expected counts for checking a new build.

## 7. Delivery

Do the counting and thresholds in the Python script. Until consent and approval questions are settled, keep reports at component level, send them only to yourself, and do not include names. I have not verified FormMule's current features; if it is used later, use it only to deliver the finished file.

## 8. Version crosswalk (for pooling earlier data)

* **D (v2/v3) = E (v4):** disengagement. State the mapping in your methods. **P** is unchanged.
* **W exists only in v2/v3.** Report W-coded events separately; do not read their absence in v4 as improvement.
* **Support function codes exist only in v4.**
* **v2/v3 recorded event codes once per component, not per source row** (check your sheets); treat them as opportunity-level when pooling, and do not pool difficulty counts across versions without saying so.
* **v2 used N/O in Response After Support for both "no support occurred" and "couldn't be judged."** Split it using the row's support level: level 0 means Loop; level 1 or higher means NO; a level of NO means NO. Disclose this rule.
* **Initial Performance anchors are unchanged** across versions. State in your methods that "correct" means the expected action was completed as specified, and say how you applied it in earlier sessions.

## 9. Coding rubric

**Difficulty codes:** record what you can see in the student before help. Codes mean "possible" and describe behavior, not inner states. Difficulty can be coded without help.

| Code | Mark when you see | Not this |
|---|---|---|
| **U** possible misunderstanding of the instruction | The action does not match what was asked, or the student signals not knowing what to do ("What do I do?") | A wrong answer to the right question (content is not judged) |
| **P** following the procedure or sequence | The student is out of step with the routine: wrong turn, direction, role, or a missed transition | A content problem |
| **E** disengagement | No task-related behavior (not writing, reading, speaking, or looking at materials) while peers have begun, with no sign of an attempt | A pause with task-related signs, like looking at the word bank |
| **O** other or unclear | You cannot tell | Never guess; add a note |

Thinking and not working cannot be separated from outside in the first seconds. Code **E** only when there is no task-related behavior after peers have started. If you cannot tell, use **O** with a note.

**Support functions:** code what the helper said or did, not what you think the student needed. **Mark every letter that fits.** Leave blank at level 0.

| Code | Mark when the helper |
|---|---|
| **T** task directions | tells or shows what to do next ("Write your answer," points to the question) |
| **M** monitoring task requirements | prompts checking against a requirement ("Does it answer the question?"). Often a question, but defined by what it targets, not the grammar |
| **P** procedural guidance | directs the routine's procedure (whose turn, which direction, when to move) |
| **L** language/wording support | gives or points to language (word bank, sentence frame, a word, rephrasing, Korean clarification) |
| **E** re-engagement | invites the student to begin, resume, or continue, adding no task, procedure, or language information ("Come on," a name call, moving closer) |

**Example:** "Say what you want, use the word bank" = **T** (what to do) + **L** (language resource). Not M, since nothing is checked against a requirement. Not E, since the help adds content.

**How the support function groups relate to difficulty.** The difficulty codes (U, P, E, O) describe what the observer sees before anyone helps. They are general. When a teacher or peer helps, the help becomes specific, and the support function letters record what it was about. **Support Function Codes (U)** are supports for understanding what to do: **T** (clarifies the task), **M** (prompts the student to check the response against a requirement), and **P** (guides the procedure or order). **Support Function (E)** are supports for expressing a response and taking part: **L** (helps formulate and express an answer) and **E** (invites the student to begin, resume, or continue). The (U) and (E) in the sheet headings are group labels, not difficulty codes. A difficulty does not have to be met by a function in its own group. Letters are marked for what the helper said or did, not for what the student was thought to need.

## 10. Not built yet

A private per-student page (codes only, for the teacher's own use; the Question Explorer is class-level and has no student codes); detectors D4 (source contrast), D6 (peer completed the task), and D7 (difficulty without help) in [`qod_report_questions_scenarios_v5.md`](../Project-Knowledge/qod_report_questions_scenarios_v5.md); a Templates table in Airtable so question wording can be edited without code; a second-observer agreement report.
