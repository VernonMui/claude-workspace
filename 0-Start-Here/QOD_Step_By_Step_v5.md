# QOD Step by Step (v5): from Airtable to your results and visuals

**Purpose:** one place that walks you from entering your observations to a finished set of results, charts, and guides. It assumes you have never done this before.
**How it helps:** every step says what to do, what you should see, and what to do if you do not. The files you pick from are separated from the files that are only good to have.
**Where it serves:** every time you have new data. Nothing here depends on writing a thesis.

## Words used in this document

* **QOD:** a classroom routine with three parts (Individual response, Synthesis, Structured peer interaction) and a sheet for recording what you see.
* **Opportunity:** one focal student, in one part of the routine, in one session. It is one row in Airtable.
* **Difficulty event:** an opportunity where you marked at least one difficulty code.
* **Support event:** an opportunity where a teacher (level 1 or 2) or a peer (level 1 to 3) helped.
* **NO:** "I could not see or judge this." It does not mean nothing happened.
* **Loop:** "no individual help on this row." It is used only when the support level is 0.
* **CSV:** a plain table file that Airtable can export and the script can read.
* **Script:** a short Python program that turns the CSV into the results. You click Run. You do not need to change it, except the settings once.
* **Output package:** the folder the script writes each time you run it.

## Part A. One-time setup

1. **Python.** Open VS Code, open the Terminal (View menu), and type `python --version` (on a Mac, `python3 --version`). If you get an error, install Python from python.org and tick "Add Python to PATH." The script uses only built-in Python, so nothing else needs installing.
2. **VS Code** with the Python extension.
3. **Folder [`2-Export-Data-and-Run`](https://github.com/VernonMui/claude-workspace/tree/main/2-Export-Data-and-Run).** Put [`generate_qod_report_v9.py`](https://github.com/VernonMui/claude-workspace/blob/main/2-Export-Data-and-Run/generate_qod_report_v9.py) in it. This is the folder where you will save your CSV and where the output package first appears.
4. **Settings, once.** Open the script and edit the block near the top: `COMPONENT_STEPS` (what each part of the routine asks of students), `SESSIONS_PRACTICED_BEFORE_RECORDING`, and, if you need them, the coverage thresholds, `REPORT_MODE`, `PERCENT_MIN_TOTAL`, and `CONSENTED_STUDENTS` (leave as `None` to include everyone).
5. **Airtable.** If you have not built it yet, follow [`qod_airtable_build_guide_v8.md`](../1-Enter-Data-in-Airtable/qod_airtable_build_guide_v8.md). It gives every field, option, and formula, and a test set with known answers.

## Part B. Record in Airtable (the entry rules)

Enter one row per student, per part of the routine, per session. For each source of help (teacher, then peer), ask one question first:

**"Was I able to see whether this source helped?"** Yes, and it did not help: level **0**. Yes, and it helped: level 1 or higher. No, I could not tell: level **NO**.

If you are both the teacher and the observer, you always know whether you helped. If you saw a difficulty, did not help, and did not see how it ended, the teacher level is **0**, not NO. Six rules keep the data clean. The Entry check column in Airtable tells you which rule is broken.

| # | Rule |
|---|---|
| 1 | **Initial Performance is Not Recorded:** set both support levels to NO and both responses to NO. Write why in Factual Notes (for example, "absent"). |
| 2 | **Support level 0:** you saw that source and it gave no help. The response is Loop, and **no function letter is marked** (a function letter says what the help was about, and there was none). Put the difficulty in Observable Difficulty. |
| 3 | **Support level 1 or higher:** the response is 0, 1, 2, or NO. Mark a difficulty code (use O if unsure). Mark every function letter that fits. |
| 4 | **Support level NO:** you could not see whether that source helped. The response is NO and the function is blank. If you saw no help, use 0. |
| 5 | **Loop is only for support level 0.** |
| 6 | **Function letters:** mark every one that fits what the helper said or did, but only on a row where help was given. Leave it blank if you saw the help but could not tell what it was about. |

**Four different things can go unseen.** The first three each have their own field, and the fourth has none. Do not use one field for another.

| What was not seen | Where you record it |
|---|---|
| The first attempt | Initial Performance = Not Recorded (and both support levels NO) |
| Whether a source helped | Support level = NO (and the response NO) |
| What followed help you did see | Response After Support = NO |
| What followed a difficulty that had no help | No field. Record level 0 and the response Loop. If it matters, write "left before it ended" (or similar) in Factual Notes. |

"No help recorded" in the report means no help was **seen**. It does not show that none happened after you moved on. The report says this in "How to read this report."

**Examples** (each one passes the Entry check). Notice that a function letter appears only on rows where help was given:

| What happened | Initial | Difficulty | Teacher level / function / response | Peer level / function / response |
|---|---|---|---|---|
| Teacher told the student what to do, and the student then did it right | 1 | U | 1 / T / 2 | 0 / blank / Loop |
| Student worked alone with no problem | 2 | blank | 0 / blank / Loop | 0 / blank / Loop |
| Student was disengaged and nobody helped | 0 | E | 0 / blank / Loop | 0 / blank / Loop |
| Teacher helped, but you did not see what happened next | 1 | P | 1 / P / NO | 0 / blank / Loop |
| A peer did most of the work for the student | 0 | U | 0 / blank / Loop | 3 / T,L / 1 |
| You saw the difficulty, did not help, and moved on before it ended | 1 | U | 0 / blank / Loop | 0 / blank / Loop (notes: "left before it ended") |
| You could not tell whether the teacher helped | 1 | blank | NO / blank / NO | 0 / blank / Loop |
| Student absent, or you could not watch | Not Recorded | blank | NO / blank / NO | NO / blank / NO |

**Optional: let Airtable fill in the NO entries.** Build guide v8, section 6, shows how to set up three automations (Not Recorded makes the four support fields NO; a NO level makes its response NO). They do not replace the Entry check. They only work on rows that change after you turn them on, and the Free plan allows 100 automation runs a month.

## Part C. Export the CSV

**Step 1. Check the Entry check column.** In the All records view, filter Entry check to "is not OK." Fix every CHECK (the message names the rule that was broken). For every REVIEW, compare with the paper sheet; it may be fine. *You should see:* an empty list, or only REVIEW rows you have decided to keep.

**Step 2. Use the Export for analysis view** (build guide, section 3). It shows every field and includes only students whose consent is confirmed. *You should see:* every row for those students, with Class and Factual Notes.

**Step 3. Download.** Click the name of the view and choose **Download CSV**. If you do not see that option, tell me what the menu shows.

**Step 4. Save it in [`2-Export-Data-and-Run`](https://github.com/VernonMui/claude-workspace/tree/main/2-Export-Data-and-Run).** Give it a name with "QOD" or "Airtable" in it, such as [`QOD_S4_Airtable.csv`](https://github.com/VernonMui/claude-workspace/blob/main/2-Export-Data-and-Run/QOD_S4_Airtable.csv). Move older CSVs into a folder named `Archive` inside it (make the folder if it is not there). If two CSVs are in the folder, the script uses the most recently saved one and prints its name.

## Part D. Run the script

**Step 5.** In VS Code, open the [`2-Export-Data-and-Run`](https://github.com/VernonMui/claude-workspace/tree/main/2-Export-Data-and-Run) folder, click [`generate_qod_report_v9.py`](https://github.com/VernonMui/claude-workspace/blob/main/2-Export-Data-and-Run/generate_qod_report_v9.py), and click the Run button (the triangle, top right). *You should see* in the terminal: "Using data file: ...", "Output package written to: ...", and "Researcher checks: N entries flagged."

**Step 6.** Move the new [`QOD_Output_Package_v9_<csv name>`](https://github.com/VernonMui/claude-workspace/tree/main/3-Results/QOD_Output_Package_v9_QOD_S4_Airtable) folder from [`2-Export-Data-and-Run`](https://github.com/VernonMui/claude-workspace/tree/main/2-Export-Data-and-Run) into [`3-Results`](https://github.com/VernonMui/claude-workspace/tree/main/3-Results). Then open its [`00_START_HERE_v9.html`](../3-Results/QOD_Output_Package_v9_QOD_S4_Airtable/00_START_HERE_v9.html) in a browser. It lists every file and gives the reading order. The package folder is named after your CSV, so a new export never overwrites an older package.

## Part E. Use the package: pick what you need, and know what is good to have

The package has three groups. **Group A is what you pick from. Group B teaches you how to use it. Group C is good to have, to check your numbers.**

### Group A. Results and visuals ([`1_Results_and_Visuals`](https://github.com/VernonMui/claude-workspace/tree/main/3-Results/QOD_Output_Package_v9_QOD_S4_Airtable/1_Results_and_Visuals))

| If you want to... | Open | What you get |
|---|---|---|
| Skim the whole class in one page | [`QOD_OnePage_Class_Sheet_v9.html`](../3-Results/QOD_Output_Package_v9_QOD_S4_Airtable/1_Results_and_Visuals/QOD_OnePage_Class_Sheet_v9.html) | Coverage, difficulty, help, and sessions on one page, with no student codes |
| See every result with a reading key | [`QOD_Teacher_Report_v9.html`](../3-Results/QOD_Output_Package_v9_QOD_S4_Airtable/1_Results_and_Visuals/QOD_Teacher_Report_v9.html) (and `.md`) | Eight sections, each with a purpose, a weight, a risk, and what it cannot tell you |
| Pick one question and see its picture | [`QOD_Question_Explorer_v9.html`](../3-Results/QOD_Output_Package_v9_QOD_S4_Airtable/1_Results_and_Visuals/QOD_Question_Explorer_v9.html) | 14 questions in 7 angles, each beside the chart or table that answers it |

**The 7 angles in the Question Explorer:** A. Can I trust the record? B. Where do students struggle? C. Who helped, and with what? D. What followed help? E. Did anything change across sessions? F. How widely was it spread? G. What do the notes add?

### Group B. How-to guides ([`2_How_To_Guides`](https://github.com/VernonMui/claude-workspace/tree/main/3-Results/QOD_Output_Package_v9_QOD_S4_Airtable/2_How_To_Guides))

| If you want to... | Open |
|---|---|
| Learn to describe your results in sentences, with examples from your own data | [`QOD_Analysis_Guide_v9.html`](../3-Results/QOD_Output_Package_v9_QOD_S4_Airtable/2_How_To_Guides/QOD_Analysis_Guide_v9.html) (eight steps, each with a direction, an example, and a sentence frame) |
| Get ideas for your class, tied to patterns in your data | [`QOD_Classroom_Use_Guide_v9.html`](../3-Results/QOD_Output_Package_v9_QOD_S4_Airtable/2_How_To_Guides/QOD_Classroom_Use_Guide_v9.html) (proposals, not findings) |

### Group C. Backend and checks, good to have ([`3_Backend_and_Checks`](https://github.com/VernonMui/claude-workspace/tree/main/3-Results/QOD_Output_Package_v9_QOD_S4_Airtable/3_Backend_and_Checks))

| Open | What it is for |
|---|---|
| [`QOD_Data_Checks_v9.md`](../3-Results/QOD_Output_Package_v9_QOD_S4_Airtable/3_Backend_and_Checks/QOD_Data_Checks_v9.md) | Observation gaps and entries to look at again. Read it before you trust any count. |
| [`QOD_Data_Sheet_v9.html`](../3-Results/QOD_Output_Package_v9_QOD_S4_Airtable/3_Backend_and_Checks/QOD_Data_Sheet_v9.html) | The raw data, organized, with student codes. Use it to check a number against the paper sheet. Do not share it. |

## Part F. In what order to read

**Step 7. Check first.** Open [`QOD_Data_Checks_v9.md`](../3-Results/QOD_Output_Package_v9_QOD_S4_Airtable/3_Backend_and_Checks/QOD_Data_Checks_v9.md). Compare each flagged entry and each observation gap with the paper sheets. Change Airtable only if the paper sheet disagrees. If you change anything, write it down in [`QOD_Entry_Change_Log_v1.md`](../2-Export-Data-and-Run/QOD_Entry_Change_Log_v1.md) (date, row, old value, new value, and why, taken from the paper sheet and not from memory), then go back to Part C, Step 3. A write-up can then say how many entries were corrected and why.

**Step 8. Skim.** Open [`QOD_OnePage_Class_Sheet_v9.html`](../3-Results/QOD_Output_Package_v9_QOD_S4_Airtable/1_Results_and_Visuals/QOD_OnePage_Class_Sheet_v9.html).

**Step 9. Read.** Open [`QOD_Teacher_Report_v9.html`](../3-Results/QOD_Output_Package_v9_QOD_S4_Airtable/1_Results_and_Visuals/QOD_Teacher_Report_v9.html), sections 1 to 8, in order. Section 1 (coverage) always comes first, because every count depends on how much could be observed. Read the box "What 0, NO, and Not Recorded mean" at the top once. Use **Print or Save as PDF** from the browser if you want paper.

**Step 10. Ask.** Open [`QOD_Question_Explorer_v9.html`](../3-Results/QOD_Output_Package_v9_QOD_S4_Airtable/1_Results_and_Visuals/QOD_Question_Explorer_v9.html). Pick the angles you care about and read only those questions.

**Step 11. Describe.** Open [`QOD_Analysis_Guide_v9.html`](../3-Results/QOD_Output_Package_v9_QOD_S4_Airtable/2_How_To_Guides/QOD_Analysis_Guide_v9.html) and follow its eight steps. Copy tables and charts from the Teacher Report. Keep "what it may mean" for a discussion section, not a results section.

**Step 12. Plan for class.** Open [`QOD_Classroom_Use_Guide_v9.html`](../3-Results/QOD_Output_Package_v9_QOD_S4_Airtable/2_How_To_Guides/QOD_Classroom_Use_Guide_v9.html). Read only the blocks that appear. Pick one idea, change one thing, and run QOD again with the same kind of question. Compare using coverage and possible ranges.

**Step 13. Archive.** Copy the whole package folder into `Archive` with the session number in its name. Do not overwrite older packages.

## Part G. Every time you add a session: what to check

* The row count should grow by one session (27 rows for 9 students and 3 components). Session 4 gave 108 rows.
* [`00_START_HERE`](../3-Results/QOD_Output_Package_v9_QOD_S4_Airtable/00_START_HERE_v9.html) should show the new total of opportunities and sessions.
* The coverage table has a row for the new session, the charts show every session, and "Can the change between sessions be seen?" gains one column.
* **Earlier sessions must not change.** Compare Sessions 1 to 3 in the new package with the old package. A difference means something was edited in Airtable.
* Read [`QOD_Data_Checks`](../3-Results/QOD_Output_Package_v9_QOD_S4_Airtable/3_Backend_and_Checks/QOD_Data_Checks_v9.md) for the new session.
* **New data can change statements, not only numbers.** If you write chapters from the results, rewrite them after every new session.
* If the script stops with a red error, copy the last two lines of the message.

## Part H. If something goes wrong

| What you see | What it usually means | What to do |
|---|---|---|
| `python` is not recognized | Python is not installed or not on the PATH | Install Python and tick "Add Python to PATH" |
| "No .csv file found" | The CSV is not in the same folder as the script | Move it next to the script |
| "These columns were not found in the CSV" | A column name changed in Airtable | Restore the name, or tell me the new name |
| Numbers from an old session appear | An old CSV was used | Read the "Using data file" line in the terminal |
| A flagged entry you cannot explain | One of the six entry rules was broken | Match it to the rule in Part B, then compare with the paper sheet |
| Entry check says OK but the checks file flags a row | The Airtable formula was not updated | Replace the formula with the one in build guide v8, section 2 |

## Part I. The whole kit, and where files live

The **QOD System Package** is everything: the routine and sheet, the Airtable, the script and its output package, and the rules and writing files. The **Output Package** is only the folder the script writes for one run. [`README_QOD_File_Map_v7.md`](README_QOD_File_Map_v7.md) has the folder map, the purpose of every file, the decisions log, and the list of files to give a new AI chat.

The folders follow the order of the work:

| Folder | What you do there |
|---|---|
| [`0-Start-Here`](https://github.com/VernonMui/claude-workspace/tree/main/0-Start-Here) | Read the README and this guide. |
| [`1-Enter-Data-in-Airtable`](https://github.com/VernonMui/claude-workspace/tree/main/1-Enter-Data-in-Airtable) | Build the Airtable and learn the entry rules (build guide and design spec). |
| [`2-Export-Data-and-Run`](https://github.com/VernonMui/claude-workspace/tree/main/2-Export-Data-and-Run) | Save the exported CSV and run the script. |
| [`3-Results`](https://github.com/VernonMui/claude-workspace/tree/main/3-Results) | Move the package the script made here, then open it. |
| [`Project-Knowledge`](https://github.com/VernonMui/claude-workspace/tree/main/Project-Knowledge) | Researcher only: the rules, decisions, and by-hand checks. |
| [`Thesis`](https://github.com/VernonMui/claude-workspace/tree/main/Thesis) | Researcher only: the Analysis, Results, and Discussion drafts. |
