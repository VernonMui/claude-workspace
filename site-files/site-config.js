/* Site settings: the folders, the order of files in each, and a short note for each file.
   New .html and .md files you upload show up on the Main Menu by themselves
   (the menu asks GitHub for the current file list). The list at the bottom is only
   a back-up, used if GitHub cannot be reached. */

window.SITE = {
  owner: "VernonMui",
  repo: "claude-workspace",
  branch: "main",

  folders: [
    { dir: "0-Start-Here", step: "0", title: "Start Here",
      blurb: "Read these first: the step-by-step walk-through and the map of every file." },
    { dir: "1-Enter-Data-in-Airtable", step: "1", title: "Enter Data in Airtable",
      blurb: "Build the Airtable table and learn the rules for filling it in." },
    { dir: "2-Export-Data-and-Run", step: "2", title: "Export Data and Run",
      blurb: "Save your Airtable export here and run the results program." },
    { dir: "3-Results", step: "3", title: "Results",
      blurb: "The finished results, in the recommended reading order." },
    { dir: "Project-Knowledge", step: "", title: "Project Knowledge",
      blurb: "Researcher only: the rules, decisions, and background every piece of work follows." },
    { dir: "Thesis", step: "", title: "Thesis",
      blurb: "Researcher only: the chapter drafts." }
  ],

  /* Files are matched by the start of their name, so a new version number still fits.
     Files not listed here come after these, in alphabetical order. */
  order: {
    "0-Start-Here": ["QOD_Step_By_Step", "README_QOD_File_Map"],
    "1-Enter-Data-in-Airtable": ["qod_airtable_build_guide", "qod_report_design_spec"],
    "2-Export-Data-and-Run": ["QOD_S4_Airtable", "generate_qod_report", "QOD_Entry_Change_Log"],
    "Project-Knowledge": ["qod_working_reference_guide", "QOD_Project_Instructions", "Literature Review",
                          "qod_report_questions_scenarios", "qod_paper_reporting_process"],
    "Thesis": ["Results/", "Analysis/", "Discussion/"]
  },

  /* The recommended reading order inside each results package (from its Start Here page):
     the group folder, the start of the file name, and its type. */
  readingOrder: [
    ["", "00_START_HERE", ".html"],
    ["3_Backend_and_Checks/", "QOD_Data_Checks", ".md"],
    ["1_Results_and_Visuals/", "QOD_OnePage_Class_Sheet", ".html"],
    ["1_Results_and_Visuals/", "QOD_Teacher_Report", ".html"],
    ["1_Results_and_Visuals/", "QOD_Question_Explorer", ".html"],
    ["2_How_To_Guides/", "QOD_Analysis_Guide", ".html"],
    ["2_How_To_Guides/", "QOD_Classroom_Use_Guide", ".html"],
    ["3_Backend_and_Checks/", "QOD_Data_Sheet", ".html"]
  ],

  notes: {
    "README": "The welcome page for this workspace.",
    "QOD_S4_Airtable": "Your latest Airtable export, the data the results are made from. Opens on GitHub.",
    "generate_qod_report": "The program that makes the results from the data file. Opens on GitHub.",
    "QOD_Step_By_Step": "A beginner walk-through from entering data to getting results.",
    "README_QOD_File_Map": "A map of every file, plus the log of decisions made along the way.",
    "qod_airtable_build_guide": "How to build the Airtable table so its export works with the results program.",
    "qod_report_design_spec": "The rules for filling in each box (what 0, NO, and Loop mean).",
    "QOD_Entry_Change_Log": "The 13 entries that differ from what was first recorded, and why.",
    "00_START_HERE": "The front page of the results: what each file is for and the order to read them.",
    "QOD_Data_Checks": "Observation gaps and entries worth checking again against the paper sheets.",
    "QOD_OnePage_Class_Sheet": "The whole class on one page, with no student codes.",
    "QOD_Teacher_Report": "The full report in eight sections, with a reading key on each.",
    "QOD_Question_Explorer": "14 questions about your data, each next to its chart.",
    "QOD_Analysis_Guide": "Eight steps for turning the report into sentences about your research question.",
    "QOD_Classroom_Use_Guide": "Ideas to consider for your class, tied to the patterns in your data.",
    "QOD_Data_Sheet": "The full data table with student codes. Researcher only.",
    "qod_working_reference_guide": "All the rules, decisions, and writing principles in one place.",
    "QOD_Project_Instructions": "The short version of the rules, to paste into a Claude Project.",
    "Literature Review": "The literature review.",
    "qod_report_questions_scenarios": "The standards for the questions the report asks.",
    "qod_paper_reporting_process": "How to make the same report by hand from the paper sheets.",
    "qod_results_chapter_draft": "Results chapter draft: what was found.",
    "qod_analysis_chapter_draft": "Analysis chapter draft: reading the one-page class sheet.",
    "qod_discussion_draft": "Discussion chapter draft: what the findings may mean."
  },

  /* Back-up file list (used only if GitHub cannot be reached). */
  fallbackFiles: [
    "README.md",
    "0-Start-Here/QOD_Step_By_Step_v5.md",
    "0-Start-Here/README_QOD_File_Map_v7.md",
    "1-Enter-Data-in-Airtable/qod_airtable_build_guide_v8.md",
    "1-Enter-Data-in-Airtable/qod_report_design_spec_v15.md",
    "2-Export-Data-and-Run/QOD_Entry_Change_Log_v1.md",
    "2-Export-Data-and-Run/QOD_S4_Airtable.csv",
    "2-Export-Data-and-Run/generate_qod_report_v9.py",
    "3-Results/QOD_Output_Package_v9_QOD_S4_Airtable/00_START_HERE_v9.html",
    "3-Results/QOD_Output_Package_v9_QOD_S4_Airtable/1_Results_and_Visuals/QOD_OnePage_Class_Sheet_v9.html",
    "3-Results/QOD_Output_Package_v9_QOD_S4_Airtable/1_Results_and_Visuals/QOD_Question_Explorer_v9.html",
    "3-Results/QOD_Output_Package_v9_QOD_S4_Airtable/1_Results_and_Visuals/QOD_Teacher_Report_v9.html",
    "3-Results/QOD_Output_Package_v9_QOD_S4_Airtable/1_Results_and_Visuals/QOD_Teacher_Report_v9.md",
    "3-Results/QOD_Output_Package_v9_QOD_S4_Airtable/2_How_To_Guides/QOD_Analysis_Guide_v9.html",
    "3-Results/QOD_Output_Package_v9_QOD_S4_Airtable/2_How_To_Guides/QOD_Classroom_Use_Guide_v9.html",
    "3-Results/QOD_Output_Package_v9_QOD_S4_Airtable/3_Backend_and_Checks/QOD_Data_Checks_v9.md",
    "3-Results/QOD_Output_Package_v9_QOD_S4_Airtable/3_Backend_and_Checks/QOD_Data_Sheet_v9.html",
    "Project-Knowledge/Literature Review.md",
    "Project-Knowledge/QOD_Project_Instructions_v3.md",
    "Project-Knowledge/qod_paper_reporting_process_v3.md",
    "Project-Knowledge/qod_report_questions_scenarios_v5.md",
    "Project-Knowledge/qod_working_reference_guide_v13.md",
    "Thesis/Analysis/qod_analysis_chapter_draft_v3.md",
    "Thesis/Discussion/qod_discussion_draft_v5.md",
    "Thesis/Results/qod_results_chapter_draft_v6.md"
  ]
};
