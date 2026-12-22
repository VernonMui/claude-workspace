# QOD Airtable Build Guide (v8)

**Purpose:** lets someone build the QOD Airtable from scratch, so that its export works with the Python report script.
**How it helps:** every field name, option, and formula below matches the real export, and the test data has known expected counts.
**Where it serves:** the folder [`1-Enter-Data-in-Airtable`](https://github.com/VernonMui/claude-workspace/tree/main/1-Enter-Data-in-Airtable). Share it with [`qod_report_design_spec_v15.md`](qod_report_design_spec_v15.md) and ask an AI to walk the builder through it step by step.

**What was checked, and what was not.** I cannot build inside an Airtable account. I checked this guide four ways: the field names match the headers of a real 108-row export; the old Entry check formula, rewritten in Python, reproduced Airtable's own "OK" on all 108 rows; the new Entry check formula (section 2), rewritten in Python, flags 12 of the 108 rows (15 entries in the script's checks file, because some rows have more than one problem), and those are the rows that break the rules in section 1; and the test data in section 5 gives every expected count when run through the Python report script. The formulas and the automations in section 6 still need a test inside Airtable (section 5 shows how).

## 0. Design choices

* **One wide Opportunities table.** One record is one student, one component, one session. It mirrors the paper sheet and needs no rollups. With 9 focal students and 3 components, each session adds 27 records.
* **Difficulty is observer-side.** Observable Difficulty is recorded once per opportunity, whether or not anyone helped. Support Level, Support Function, and Response After Support are recorded separately for Teacher and Peer.
* **Units:** *opportunity* (student, component, session); *support event* (a teacher or peer entry with level 1 or higher); *difficulty event* (an opportunity with at least one difficulty code); *student*. Name the unit in every sentence.
* **The report engine is the Python script.** You export a CSV from Airtable and run [`generate_qod_report_v9.py`](https://github.com/VernonMui/claude-workspace/blob/main/2-Export-Data-and-Run/generate_qod_report_v9.py). Airtable holds the data and the entry checks. It does not write the report.

## 1. Tables and fields

Use option names exactly as shown. The formulas and the script depend on them.

**Sessions:** Session (primary: "Session 1"), Date, Instrument version (single select: v2, v3, v4).

**Students:** Code (primary: S01), Class (single select, for example G3 OakA, G3 OakB), Consent status (single select: Pending, Confirmed, Declined), Include in analysis (checkbox, off until consent is confirmed). No names. Keep the code key outside Airtable.

**Opportunities:**

| Field | Type and options |
|---|---|
| Opportunities (primary) | Formula: `{Session} & " - " & {Student} & " - " & {Component}` |
| Session | Link to Sessions |
| Student | Link to Students |
| Class | Lookup of Students, field Class |
| Consent confirmed | Lookup of Students, field Include in analysis (used to filter the export view) |
| Component | Single select: Individual response, Synthesis, Structured peer interaction |
| Initial Performance | Single select: 0, 1, 2, Not Recorded |
| Observable Difficulty | Multiple select: U, P, E, O (what the observer sees; also allowed when nobody helped) |
| Teacher Support Level | Single select: 0, 1, 2, NO |
| Teacher Support Function | Multiple select: T, M, P, L, E |
| Teacher Response After Support | Single select: 0, 1, 2, Loop, NO |
| Peer Support Level | Single select: 0, 1, 2, 3, NO |
| Peer Support Function | Multiple select: T, M, P, L, E |
| Peer Response After Support | Single select: 0, 1, 2, Loop, NO |
| Factual Notes | Long text. Free-form: write what you saw and, if you want, your own reading. Nothing reads or rewrites it. The script also accepts the name Observer Notes |

**Rules for the support fields (the entry rules).** These are the same rules the Entry check, the script's checks file, and the automations in section 6 use.

**First, for each source (teacher, then peer), ask one question: "Was I able to see whether this source helped?"**

* **Yes, and it did not help:** level 0.
* **Yes, and it helped:** level 1 or 2 (teacher), or 1, 2, or 3 (peer).
* **No, I could not tell:** level NO.

If you are both the teacher and the observer, you always know whether you helped. When you saw a difficulty, did not help, and did not see how it ended, the teacher level is **0**, not NO. The ending is a different thing that was not seen (see the table after the rules).

1. **Initial Performance is Not Recorded:** both support levels are NO, and both responses are NO. If the first attempt was not seen, the help cannot be judged either. Say why in Factual Notes (for example, "absent").
2. **Support level 0:** you could see that source and it gave no help. The response is Loop and **no function letter is marked**, because a function letter records what the help was about and no help was given. A difficulty code is allowed and belongs in Observable Difficulty (this is "no help recorded"). A function letter such as T on a level 0 row is not needed: the difficulty code already says what kind of difficulty it was (for example U, a possible misunderstanding of the instruction).
3. **Support level 1 or higher:** the response is 0, 1, 2, or NO, and a difficulty code is in Observable Difficulty (use O if unsure).
4. **Support level NO:** you could not see whether that source helped. The response is NO and **no function letter is marked**. If you saw no help, the level is 0, not NO.
5. **Loop is only for support level 0.** Any other level with Loop is an error.
6. **Function letters: mark every letter that fits what the helper said or did.** There is no limit. Leave the function blank only if you saw the help but could not tell what it was about. The Entry check marks that as REVIEW, which is a prompt to compare with the paper sheet and not an error.

**Three different things can go unseen, and each has its own field.** Do not use one to stand for another.

| What was not seen | Where you record it | What the report does with it |
|---|---|---|
| The first attempt | Initial Performance = Not Recorded, and both support levels NO | Counted in section 1. It widens the possible range of difficulty events. |
| Whether a source helped | Support level = NO, and the response NO | Counted in section 1. It widens the possible range of support events. |
| What followed help that you saw | Response After Support = NO (support level 1 or higher) | Counted as "not observed" in section 4. |
| What followed a difficulty that had **no** help | No field. Record level 0 and the response Loop. If it matters, write it in Factual Notes (for example, "left before it ended"). | Not counted. The report says that no field records it, and that "no help recorded" means no help was seen. |

Level 0 and level NO are not the same. Level 0 counts as judged (it raises coverage and puts the difficulty under "no help recorded"). Level NO counts as not judged (it lowers coverage and widens the possible ranges). Using one for the other changes the numbers, so the report cannot treat them as interchangeable.

P and E appear in both Observable Difficulty and the Support Function fields on purpose (procedure and procedural guidance, disengagement and re-engagement). They are separate fields, so always name the field in a formula, and spell names out in reports.

**Headers the script reads from the export** (the names must match): Session, Student, Component, Initial Performance, Observable Difficulty, Teacher Support Level, Teacher Support Function, Teacher Response After Support, Peer Support Level, Peer Support Function, Peer Response After Support. Optional: Class, Factual Notes (or Observer Notes).

## 2. Formula fields (add to Opportunities)

Field names are exactly as they appear in the export.

* **Teacher event:** `IF(OR({Teacher Support Level}="1",{Teacher Support Level}="2"),1,0)`
* **Peer event:** `IF(OR({Peer Support Level}="1",{Peer Support Level}="2",{Peer Support Level}="3"),1,0)`
* **Assistance status:** `IF(OR({Teacher event}=1,{Peer event}=1),"Assistance",IF(OR({Teacher Support Level}="NO",{Peer Support Level}="NO"),"Unable to judge","No assistance"))`
* **Difficulty Observed:** `IF(LEN(ARRAYJOIN({Observable Difficulty}))>0,1,0)`
* **Unsupported Difficulty** (this means no help recorded: both levels are 0): `IF(AND({Difficulty Observed}=1,{Teacher Support Level}="0",{Peer Support Level}="0"),1,0)`
* **Below 2, no assistance:** `IF(AND({Assistance status}="No assistance",OR({Initial Performance}="0",{Initial Performance}="1")),1,0)`
* **Entry check:** replace the whole formula with the one below. It shows one message at a time (the first rule that fails), and each CHECK message names the rule, so you can see what to fix. Fix that entry and look again.

```
IF(AND({Teacher Support Level}="0",OR({Teacher Response After Support}!="Loop",LEN(ARRAYJOIN({Teacher Support Function}))>0)),"CHECK TEACHER: level 0 means no help was given, so the response must be Loop and the function blank (put the difficulty in Observable Difficulty)",
IF(AND(OR({Teacher Support Level}="1",{Teacher Support Level}="2"),OR({Teacher Response After Support}="Loop",{Teacher Response After Support}="")),"CHECK TEACHER: level 1 or 2 needs a response of 0, 1, 2, or NO (not Loop, not blank)",
IF(AND({Teacher Support Level}="NO",OR({Teacher Response After Support}!="NO",LEN(ARRAYJOIN({Teacher Support Function}))>0)),"CHECK TEACHER: level NO means help could not be judged, so the response must be NO and the function blank (if you saw no help, use level 0)",
IF(AND({Peer Support Level}="0",OR({Peer Response After Support}!="Loop",LEN(ARRAYJOIN({Peer Support Function}))>0)),"CHECK PEER: level 0 means no help was given, so the response must be Loop and the function blank (put the difficulty in Observable Difficulty)",
IF(AND(OR({Peer Support Level}="1",{Peer Support Level}="2",{Peer Support Level}="3"),OR({Peer Response After Support}="Loop",{Peer Response After Support}="")),"CHECK PEER: level 1, 2, or 3 needs a response of 0, 1, 2, or NO (not Loop, not blank)",
IF(AND({Peer Support Level}="NO",OR({Peer Response After Support}!="NO",LEN(ARRAYJOIN({Peer Support Function}))>0)),"CHECK PEER: level NO means help could not be judged, so the response must be NO and the function blank (if you saw no help, use level 0)",
IF(AND(OR({Teacher event}=1,{Peer event}=1),{Difficulty Observed}=0),"CHECK: help recorded but no Observable Difficulty",
IF(AND({Initial Performance}="Not Recorded",OR({Teacher Support Level}!="NO",{Peer Support Level}!="NO")),"CHECK: initial performance is Not Recorded, so both support levels should be NO",
IF(AND({Teacher event}=1,LEN(ARRAYJOIN({Teacher Support Function}))=0),"REVIEW: teacher function blank (fine if it could not be observed)",
IF(AND({Peer event}=1,LEN(ARRAYJOIN({Peer Support Function}))=0),"REVIEW: peer function blank (fine if it could not be observed)",
"OK"))))))))))
```

**What is new in this formula (compared with v6).** Two changes:

* **The messages say what is wrong.** v6 showed "CHECK TEACHER ROW" for every teacher problem, so it was not clear whether the formula or the entry was wrong. Now each message states the rule, for example: "CHECK TEACHER: level 0 means no help was given, so the response must be Loop and the function blank."
* **A function letter on a level NO row is flagged**, the same as on a level 0 row. A letter records what help was about, so it belongs only where help was given.

**What the messages mean.** CHECK means a rule in section 1 was broken, so fix the entry. The message tells you which rule. If it says the function must be blank, the Teacher or Peer Support Function field has a letter that does not belong on that row. REVIEW means compare with the paper sheet. It may be fine, and if so, a short note in Factual Notes explains it. OK means nothing was flagged. The Python script lists the same entries in its researcher checks file.

## 3. Views

* **All records:** no filters. Use it for entry and for counting.
* **Export for analysis:** the view you download. Filter it to records where **Consent confirmed** is checked, so only students with confirmed consent are exported. Show every other field.
* **Counting views:** a grid filtered to one component, grouped by Session, with footer summaries. Add filtered copies (for example, Observable Difficulty has any of P, or Unsupported Difficulty = 1). Count opportunities and support events separately.

The Python script does not read the consent checkbox. It relies on the export view. As a second safeguard, you can list confirmed codes in `CONSENTED_STUDENTS` in the script.

## 4. Export

Open the Export for analysis view, click the view name, and choose Download CSV. Save it next to the script, with "QOD" or "Airtable" in the file name (for example [`QOD_S4_Airtable.csv`](https://github.com/VernonMui/claude-workspace/blob/main/2-Export-Data-and-Run/QOD_S4_Airtable.csv)). See [`QOD_Step_By_Step_v5.md`](../0-Start-Here/QOD_Step_By_Step_v5.md).

## 5. Test the whole chain (HYPOTHETICAL data)

Create a test base with Sessions "Session 1" to "Session 3" and Students S01 to S05. Paste these 15 rows into Opportunities with Component set to "Structured peer interaction". Columns: Session, Student, Initial Performance, Observable Difficulty, Teacher Support Level, Teacher Support Function, Teacher Response After Support, Peer Support Level, Peer Support Function, Peer Response After Support. (Session 2, S05 is the no-help-recorded example. Session 3, S05 is the level NO example: its response is NO, as rule 4 requires.)

```
Session 1,S01,0,P,1,P,2,1,P,2
Session 1,S02,1,U,1,T,2,0,,Loop
Session 1,S03,2,,0,,Loop,0,,Loop
Session 1,S04,1,E,1,E,0,0,,Loop
Session 1,S05,2,,0,,Loop,0,,Loop
Session 2,S01,1,U,2,T,1,0,,Loop
Session 2,S02,1,P,0,,Loop,1,L,NO
Session 2,S03,0,P,2,P,2,2,P,1
Session 2,S04,1,P,0,,Loop,3,T,NO
Session 2,S05,1,E,0,,Loop,0,,Loop
Session 3,S01,2,,0,,Loop,0,,Loop
Session 3,S02,2,,0,,Loop,0,,Loop
Session 3,S03,2,,0,,Loop,0,,Loop
Session 3,S04,2,P,1,P,2,0,,Loop
Session 3,S05,2,,NO,,NO,0,,Loop
```

**Check inside Airtable.** Every row's Entry check should read OK. Below 2, no assistance should total 1, and Unsupported Difficulty should total 1.

**Check the export and script.** Export the CSV, run the script, and open the Teacher Report. These counts were verified with the script:

* 15 opportunities; assistance 8, no assistance 6, unable to judge 1.
* Initial performance: 0 in 2, 1 in 6, 2 in 7.
* Teacher level: 0 in 8, 1 in 4, 2 in 2, NO in 1. Peer level: 0 in 11, 1 in 2, 2 in 1, 3 in 1.
* 9 difficulty events (8 followed by help, 1 with no help recorded): P 5, U 2, E 2, O 0, from 5 of 5 students, with P in 3 sessions.
* Teacher functions among 6 teacher support events: P 3, T 2, E 1. Peer functions among 4 peer support events: P 2, L 1, T 1.
* After support, 5 completed of 8 observed responses, 2 NO. Peer level 3 in 1 opportunity.

If these match, the build works.

**Check that the Entry check catches mistakes.** Add these six rows one at a time (Session 3, Component "Structured peer interaction"), read the Entry check, then delete them. Columns are the same as above.

```
Session 3,S01,Not Recorded,,0,,Loop,0,,Loop      -> CHECK: initial performance is Not Recorded, so both support levels should be NO
Session 3,S02,1,P,NO,,Loop,0,,Loop               -> CHECK TEACHER: level NO means help could not be judged, so the response must be NO and the function blank (if you saw no help, use level 0)
Session 3,S03,1,P,0,,Loop,NO,,Loop               -> CHECK PEER: level NO means help could not be judged, so the response must be NO and the function blank (if you saw no help, use level 0)
Session 3,S04,1,P,1,T,Loop,0,,Loop               -> CHECK TEACHER: level 1 or 2 needs a response of 0, 1, 2, or NO (not Loop, not blank)
Session 3,S06,1,U,0,T,Loop,0,,Loop               -> CHECK TEACHER: level 0 means no help was given, so the response must be Loop and the function blank (put the difficulty in Observable Difficulty)
Session 3,S05,Not Recorded,,NO,,NO,NO,,NO        -> OK
```

The fifth row is the case of a difficulty you saw, did not help with, and did not see end. The function letter T does not belong there; the difficulty code U already says what kind of difficulty it was. With the T removed, the row shows OK. These rows were run through the Python version of the formula and gave the messages shown. If Airtable shows something different, copy the formula again.

## 6. Automations (optional): let Airtable fill in the NO entries

**What this does.** Two of the entry rules are mechanical, so Airtable can apply them for you:

* **Rule 1:** when Initial Performance becomes Not Recorded, Airtable sets Teacher Support Level, Teacher Response After Support, Peer Support Level, and Peer Response After Support to NO.
* **Rule 4:** when a support level is NO and its response is not NO, Airtable sets that response to NO.

**What it cannot do.** It cannot decide anything. It only copies a rule you already chose. In particular, it cannot tell whether a NO level should have been a 0: if you saw no help from that source, change the level to 0 yourself, with the response Loop and the function blank. The automations treat the level you typed as correct. It acts a few seconds after you enter the value, so you will see the response change. It does not replace the Entry check, which stays as the safety net (it also catches older rows, and any day automations are off or out of runs).

**How to build them.** In Airtable, open the Automations tab and click Create automation. Make three, one at a time.

| Name | Trigger: "When record matches conditions" (table Opportunities) | Action: "Update record" (the record from the trigger) |
|---|---|---|
| NO from Not Recorded | Initial Performance **is** Not Recorded | Set Teacher Support Level = NO, Teacher Response After Support = NO, Peer Support Level = NO, Peer Response After Support = NO |
| Teacher NO means response NO | Teacher Support Level **is** NO, and Teacher Response After Support **is not** NO | Set Teacher Response After Support = NO |
| Peer NO means response NO | Peer Support Level **is** NO, and Peer Response After Support **is not** NO | Set Peer Response After Support = NO |

Turn each one on after you test it (below).

**What Airtable's own help page says that matters here** (support.airtable.com, "Airtable automation trigger: When record matches conditions," read on 2026-12-19):

* The automation runs when a record **changes into** matching the conditions. A record that already matches when you turn the automation on does not run it. So **the automations do not fix rows you already entered.** Fix those by hand (the script's checks file lists them).
* A record that stays matching does not run it again. If you correct a row by hand after the automation ran, it will not undo your correction.
* With several conditions, it runs as soon as the last one is satisfied.
* Conditions compare a field with a value you enter, not with another field.
* Each run counts toward a monthly limit. The Airtable plans page (support.airtable.com/docs/airtable-plans, read on 2026-12-19) lists 100 automation runs per workspace per month on the Free plan and 25,000 on Team. Only rows that match a rule use a run: one for each Not Recorded row and each NO level. In your four sessions that would have been at most 27, 19, 1, and 3 runs. The Free limit is enough for a few sessions a month, but the allowance is shared by every automation in the workspace. Plans change, so check the page before you rely on it.

**What I could not verify.** I cannot open your Airtable, so none of this was tested in a real base. The help page does not say whether an edit made by one automation can start another one. The three automations above were written so that it does not matter: the first one sets all four fields in one step. Also check whether "is not NO" matches an empty response. If a blank response does not start the automation, add the condition "Teacher Response After Support is empty" as a second way to match (or the Peer one).

**Test them before trusting them.** In the test base from section 5: (1) add a row with Initial Performance Not Recorded and leave the four support fields empty, and watch them become NO; (2) add a row with Teacher Support Level NO and Teacher Response After Support Loop, and watch the response become NO; (3) do the same for peer; (4) change a different row's Initial Performance from 1 to Not Recorded after you typed its support levels, and see whether you accept that it overwrites them. That last case is the rule working as designed: if you did not see the first attempt, the help counts as not judged.

**One question for you.** The rule assumes that if you did not record the initial performance, you also could not judge the help. If that is sometimes not true (you missed the first attempt but did see someone help), say so. The default is that Not Recorded forces NO. If you want the exception, I will change the first automation so it is only a CHECK message and does not overwrite anything.

## 7. Migrating an older base

1. For any real rows, copy difficulty codes from the old Teacher and Peer difficulty fields into Observable Difficulty.
2. Delete the old Teacher difficulty, Peer difficulty, Teacher note, and Peer note fields, and any formula fields built on them.
3. Fields that referenced a deleted field show an error. Replace those formulas with the ones in section 2.
4. Merge the old notes into Factual Notes.
5. Rename fields to match section 1 (for example, Not recorded becomes Not Recorded).

## 8. Notes

* **Free plan:** 1,000 records per base. At 27 records per session (9 students x 3 components), that lasts about 37 sessions.
* **Privacy:** codes only. Keep the key outside Airtable. Export only students with confirmed consent.
* **Versions:** record the instrument version in Sessions, and do not pool v2 or v3 rows without the crosswalk in the design spec.

## 9. What changed

**From v7 to v8**

* Only file names changed: the Step by Step is v5, the design spec is v15, and the folder is `1_Airtable_Setup_and_Entry`. The formulas, rules, and test data are the same as v7.

**From v6 to v7**

* Rule 2 and rule 4 now say what 0 and NO mean in the observer's terms, with one question to ask for each source: "Was I able to see whether this source helped?" A level of 0 is also correct when you saw a difficulty, did not help, and did not see how it ended.
* New in section 1: a table of the three things that can go unseen (first attempt, whether a source helped, what followed help), plus the one thing no field records (what followed a difficulty that had no help).
* **A function letter on a level 0 or level NO row is an error.** The letter records what help was about. The difficulty goes in Observable Difficulty.
* The Entry check formula has specific messages (section 2), and a function letter on a level NO row is flagged. Test rows were updated and a sixth row added (section 5).
* Section 6: the automations cannot decide between 0 and NO.
* The script is now [`generate_qod_report_v9.py`](https://github.com/VernonMui/claude-workspace/blob/main/2-Export-Data-and-Run/generate_qod_report_v9.py), and the Step by Step is v4.

**From v5 to v6**

* The entry rules are now written as six numbered rules (section 1), and the Entry check, the script, and the automations all follow them.
* **Level NO now needs the response NO.** Loop is only for support level 0. Before, the response on a NO row could be NO or Loop.
* **Initial Performance Not Recorded now needs both levels NO.** The Entry check flags it when either level is not NO (before, only when both were judged), and the message is CHECK, not REVIEW.
* The Entry check formula was replaced (section 2). It gained one rule (level NO needs response NO) and changed one (Not Recorded).
* The test data row "Session 3, S05" now has the response NO. Expected counts are unchanged.
* New: five rows that should trigger the Entry check (section 5), and optional automations (section 6).
* The script is now [`generate_qod_report_v9.py`](https://github.com/VernonMui/claude-workspace/blob/main/2-Export-Data-and-Run/generate_qod_report_v9.py), and the Step by Step is v3.

**From v4 to v5**

* Added the Class field, the Consent confirmed lookup, and the Export for analysis view.
* Matched field and option names to the real export (Difficulty Observed, Unsupported Difficulty, Not Recorded) and gave the exact primary-field formula.
* Function letters: no limit. A blank function at level 1 or higher is a REVIEW, not an error.
* Changed the numbers for 9 students (27 records per session, about 37 sessions on the free plan).
* Removed the in-Airtable JavaScript report script. It was untested, its code had been corrupted by formatting, and the Python script replaces it. Section 5 tests the whole chain instead.
