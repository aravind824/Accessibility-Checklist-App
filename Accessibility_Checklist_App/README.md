# Accessibility Checklist App

A desktop application built in Python (Tkinter) that simulates the document
accessibility review process used by document remediation teams. Users work
through a WCAG / Section 508 / PDF/UA-inspired checklist, receive an
automatically calculated accessibility score, and generate a professional,
saved text report — complete with targeted recommendations for any failed
criteria.

This project was built to demonstrate practical understanding of digital
document accessibility concepts relevant to PDF, Word, Excel, and PowerPoint
remediation workflows.

---

## Project Overview

Document accessibility remediation teams review files against standards such
as **WCAG 2.1/2.2**, **Section 508**, and **PDF/UA** to ensure content is
usable by people relying on assistive technology (screen readers, keyboard
navigation, etc.). This app simulates that manual QA review step: a
reviewer checks off each criterion a document meets, and the app instantly
scores the document and produces a shareable report.

The app is fully self-contained — no internet connection or database is
required.

---

## Features

- **Interactive checklist** of 10 real accessibility criteria (title, heading
  structure, alt text, reading order, tagged tables, descriptive hyperlinks,
  document language, bookmarks, color contrast, and structured lists).
- **Hover tooltips** on each checklist item showing the related accessibility
  standard (WCAG success criterion / Section 508 / PDF/UA) and remediation
  guidance.
- **Live dashboard** showing total checks, passed/failed counts, a color-coded
  progress bar, and percentage score.
- **Automatic scoring** with four status tiers: Excellent (100%), Good
  (80–99%), Needs Improvement (60–79%), Poor (<60%).
- **Auto-generated recommendations** for every unchecked item.
- **Saved report** (`accessibility_report.txt`) with full checklist results,
  score, and recommendations, professionally formatted with headers and
  timestamps.
- **Menu bar** with File and Help menus.
- **About window** and **Help Guide window**.
- **Keyboard shortcuts**: `Ctrl+G` Generate Report, `Ctrl+R` Reset,
  `Ctrl+Q` Exit, `F1` Help.
- **Status bar** showing the app's last action.
- **Confirmation dialogs** before resetting the checklist or exiting the app.
- Clean, modular, PEP 8-compliant code split across four files.

---

## Project Structure

```
Accessibility_Checklist_App/
│
├── main.py                 # GUI application (entry point)
├── checklist.py             # Checklist data model & scoring logic
├── report_generator.py      # Builds and saves the text report
├── utils.py                 # Shared helper functions
├── README.md
├── requirements.txt
├── accessibility_report.txt # Sample generated report
└── assets/
    └── icon.png              # App window icon
```

---

## Installation Steps

1. Ensure **Python 3.8+** is installed:
   ```bash
   python3 --version
   ```
2. Ensure **Tkinter** is available (it ships with most Python installs).
   On Debian/Ubuntu, if it's missing, install it with:
   ```bash
   sudo apt-get install python3-tk
   ```
3. No other dependencies are required — this project uses only the Python
   standard library (see `requirements.txt`).
4. Download or clone this project folder to your machine.

---

## How to Run

From inside the `Accessibility_Checklist_App` folder, run:

```bash
python3 main.py
```

The application window will open. Check the boxes that apply to the
document you're reviewing, then:

- Click **Submit** to update the live dashboard.
- Click **Generate Report** to save `accessibility_report.txt` in the
  project folder.
- Click **Reset** to clear all selections (with confirmation).
- Click **Exit** or close the window to quit (with confirmation).

---

## Screenshots

*(Add screenshots here after running the app)*

```
[ Screenshot: Main checklist + dashboard view ]
[ Screenshot: Generated report confirmation dialog ]
[ Screenshot: Help Guide window ]
```

---

## Sample Output

See `accessibility_report.txt` in this folder for a sample generated report,
based on a document that passed 8 of 10 checks (Alt Text and Bookmarks
missing).

---

## Skills Demonstrated

- Python object-oriented programming (dataclasses, classes, modular design)
- Tkinter GUI development (widgets, layout managers, `ttk` styling, dialogs,
  menus, tooltips, progress bars)
- Applied knowledge of **WCAG**, **Section 508**, and **PDF/UA** accessibility
  standards
- Document accessibility review / QA workflow simulation
- File I/O and formatted text report generation
- Exception handling and input validation
- Clean code practices: PEP 8, docstrings, meaningful naming, separation of
  concerns across modules

---

## Future Improvements

- Automatic Word (`.docx`) accessibility checking using `python-docx`
- Automatic PDF accessibility checking / tag tree inspection
- Export report to PDF in addition to plain text
- Dark mode toggle
- User login / multi-reviewer support
- History log of past reports with timestamps
- Integration with Adobe Acrobat's accessibility checker API
- Machine-learning–assisted remediation suggestions based on common patterns

---

## License

This project was created for educational and interview demonstration
purposes.
