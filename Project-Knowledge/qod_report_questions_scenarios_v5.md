# QOD Report Questions: Standards, Detectors, and Scenarios (v5)

v5 only updates the script version (v9) and file names. v4 changes: section 5 now says which script version the status describes (v9) and lists the Question Explorer, which asks 14 questions of the data and shows each beside its visual. v3 changes: the generic "explanations that fit" (D1) are no longer printed; the report asks whether the observer notes place the difficulty at one of the component's steps; D8 moved to the researcher file; D5 points to the component steps. Earlier v2 changes: D2 flag rule matches the script (top third of focal students), D7 uses "no help recorded", D8 compares coverage across sessions and no longer says "fix," and section 5 says which detectors are built. Scenarios are hypothetical.

## 1\. Why a generic inquiry report fails

"The available observations do not establish why. Consider whether additional information about understanding, accessibility, or other learning needs is necessary" is honest but weak:

* It fits any pattern, so it tells the teacher nothing about *this* record.
* It names no specific thing to look at.
* It ends in "more information" without saying which information, or how it would change the reading.

## 2\. Standard for every question the report asks

1. **Anchored:** cites the recorded pattern with counts and units.
2. **Contrastive:** names at least two explanations that could produce the pattern.
3. **Checkable:** says what the teacher could look at to tell them apart, either in the existing record (notes, spread across sessions, source, function codes) or at the next session ("note where in the rotation this happens").
4. **Honest:** states what the data cannot say.
5. **Non-prescriptive:** asks; never recommends an action.
6. **Short:** at most two questions per pattern and three patterns per report. In the script these three places are the "Questions to consider" section, filled in a fixed order.

## 3\. Pattern detectors (all computable)

Thresholds are reporting conventions; store them in a Settings table and print them.

|Detector|Trigger|Question frame|
|-|-|-|
|**D1 Dominant code**|Spec rule: 4+ difficulty events, code in more than half, 2+ sessions|"Two explanations fit. (A) \_\_\_ would show as \_\_\_. (B) \_\_\_ would show as \_\_\_. In this record: \_\_\_."|
|**D2 Spread**|Events from k of m students (flag when the top third of focal students, rounded up, account for more than half of the difficulty events)|"Is this a feature of the routine (spread across students) or of particular students or pairings? Check the notes for who and with whom."|
|**D3 Help followed by partial or no completion**|3+ events with response 0 or 1|"What remained unfinished after help? Does the note name the same step each time? Did the function marked address that step?"|
|**D4 Source contrast**|Each source has 3+ events and the most common code differs|"Teacher help went mostly to \_\_\_, peer help to \_\_\_. Do students ask peers and teachers about different things, or does help follow who is nearby? Check who initiated, in the notes."|
|**D5 Component contrast**|Assistance count differs by 3+ opportunities between components|"More help was recorded in \_\_\_ than in \_\_\_. What does \_\_\_ ask that \_\_\_ does not? Which codes point to that part?"|
|**D6 Peer completed the task**|Any peer level 3|"Did the student complete the same step independently in a later session?"|
|**D7 Difficulty without help**|2+ difficulty events with no help recorded (both levels 0), or 2+ opportunities with initial below 2 and no assistance|"Was help not needed, not noticed, or not requested? Check notes and where the student was seated."|
|**D8 Observation gaps**|2+ opportunities with a NO entry in one component and session|"What prevented observation in ___? These gaps are worth understanding before the rest of this report is read."|

**Status (v3):** the code-specific alternatives below are design history. The script does not print them, because they described causes the instrument cannot test and did not fit a routine whose language is deliberately simple. Use them only if a researcher wants to write their own explanations in notes.

**Code-specific alternatives for D1:**

* **U:** instruction unclear or unmodeled (shows as T function and U across students) versus language of the instruction (L marked alongside).
* **P:** sequence not visible or rehearsed (P-guidance function, spread across students) versus partner or turn dynamics (clustered by pairing or position) versus response language (L marked alongside).
* **E:** trouble starting (clusters at the first step) versus trouble sustaining (appears late) versus partner or arrangement (clusters by pairing).
* **O:** never interpreted; print the notes.

## 4\. Scenarios (HYPOTHETICAL)

**Scenario 1: students lose the rotation (peer interaction, 3 sessions, 5 focal students).**
*Observed:* 9 difficulty events: P in 6, U in 2, E in 1. P was recorded in all 3 sessions and in 4 of 5 students. Among the 6 P-coded events, procedural guidance (P) was marked in 5 and language/response (L) in 1. After support, the expected action was completed in 5 of 7 events with an observed response.
*Reading (D1):* Procedural difficulty may have been a recurring source of difficulty in this component.
*Questions:* "Two explanations fit. (A) The sequence is not clear to students: you would expect procedural guidance and difficulty spread across students, as recorded here. (B) The difficulty is about the language of responding: you would expect L marked alongside, recorded in 1 of 6. This record points more toward (A) but cannot confirm it. At the next session, note where in the rotation each P-coded event occurs: is it the first turn, the switch, or the last?"
*Limits:* These records do not establish why the sequence was difficult.

**Scenario 2: help, then partial progress (synthesis, 4 sessions, 5 students).**
*Observed:* 8 support events (teacher 7, peer 1). U in 5 of 8, in 3 sessions. After support: completed in 2, partial progress (1) in 4, not completed (0) in 1, not observed in 1. Functions marked: monitoring requirements (M) in 4, task-direction (T) in 3.
*Reading (D1, D3):* Misunderstanding may have been a recurring source of difficulty. Help was followed by partial progress in 4 of 7 observed events.
*Questions:* "What remained unfinished after help? The notes name the step in 3 of the 4 partial events (selecting a response in 2, rewriting in 1). Was that the step the marked function addressed? And was it the same step each session?"
*Limits:* These records do not establish whether the instruction wording, language, or prior knowledge contributed.

**Scenario 3: little data, still useful (individual response, 2 sessions, 5 students).**
*Observed:* 10 opportunities; 3 difficulty events (U 2, P 1), below the minimum of 4. Initial performance was below 2 with no recorded assistance in 3 opportunities, all in session 2. 1 NO.
*Reading:* No interpretation generated. Counts only.
*Questions (D7, D8):* "Was help not needed, not noticed, or not requested in the 3 unsupported opportunities? All fell in session 2: did something differ that day, such as the question or the word bank? What prevented observation in the 1 NO entry?"

## 5\. What is built (script v9) and what is not

**Built:** D1 as the recurring difficulty with a prompt to check the notes against the component's steps (sections 2 and 7), D2 (section 6 and section 7), D3 (sections 4 and 7), and D5 as a plain note on the contrast in help (section 3). D8 is a list of observation gaps in the researcher file ([`3_Backend_and_Checks`](https://github.com/VernonMui/claude-workspace/tree/main/3-Results/QOD_Output_Package_v9_QOD_S4_Airtable/3_Backend_and_Checks)), not a teacher question. Section 7, "Questions to consider," gathers at most three in a fixed order: the recurring difficulty with the most events, a concentration in a few students, then the next recurring difficulty, then what remained unfinished after help.

**Also built (v9):** the Question Explorer ([`1_Results_and_Visuals/QOD_Question_Explorer_v9.html`](../3-Results/QOD_Output_Package_v9_QOD_S4_Airtable/1_Results_and_Visuals/QOD_Question_Explorer_v9.html)): 14 questions in 7 angles (trust, struggle, help, what followed, change, spread, notes). Each has why it is asked, what to look at, what the data show, what they cannot tell you, and what it is good for, beside the chart or table that answers it. It states findings and limits only. It does not ask the teacher to change anything.

**Not built yet:** D4 (source contrast), D6 (peer completed the task), D7 (difficulty without help), a Templates table in Airtable, and a private per-student page.

**Rules that stay:** keep every report component-level; student-level detail stays in your own view; questions ask and never recommend an action; they do not ask the teacher to change how QOD is run.
