"""
main.py
-------
Entry point and GUI for the Accessibility Checklist App.

A desktop application (Tkinter) that simulates a document accessibility
review workflow. Users check off accessibility criteria (WCAG, Section 508,
PDF/UA inspired), then generate a score, dashboard, and a saved text report.

Run with:
    python main.py
"""

import os
import sys
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

from checklist import ChecklistManager
from report_generator import ReportGenerator
from utils import status_color, get_current_date


# ----------------------------------------------------------------------
# Simple reusable Tooltip helper (standard Tkinter has no built-in tooltip)
# ----------------------------------------------------------------------
class ToolTip:
    """Attaches a small hover tooltip to any Tkinter widget."""

    def __init__(self, widget, text: str):
        self.widget = widget
        self.text = text
        self.tip_window = None
        widget.bind("<Enter>", self.show_tip)
        widget.bind("<Leave>", self.hide_tip)

    def show_tip(self, _event=None):
        if self.tip_window or not self.text:
            return
        x = self.widget.winfo_rootx() + 20
        y = self.widget.winfo_rooty() + self.widget.winfo_height() + 5
        self.tip_window = tw = tk.Toplevel(self.widget)
        tw.wm_overrideredirect(True)
        tw.wm_geometry(f"+{x}+{y}")
        label = tk.Label(
            tw, text=self.text, justify="left",
            background="#FFFFE0", relief="solid", borderwidth=1,
            font=("Segoe UI", 9), padx=6, pady=3
        )
        label.pack()

    def hide_tip(self, _event=None):
        if self.tip_window:
            self.tip_window.destroy()
            self.tip_window = None


class AccessibilityCheckerApp:
    """
    Main application class. Builds and manages the entire GUI, including
    the checklist panel, dashboard, menu bar, and dialogs.
    """

    APP_TITLE = "Accessibility Checklist App"
    BG_COLOR = "#F4F6F7"
    HEADER_COLOR = "#154360"
    ACCENT_COLOR = "#2E86C1"

    def __init__(self, root: tk.Tk):
        self.root = root
        self.checklist_manager = ChecklistManager()

        # Tkinter variables bound to each checkbox
        self.check_vars = {}

        self._configure_root()
        self._build_menu_bar()
        self._build_header()
        self._build_main_layout()
        self._build_status_bar()

        # Handle window close (X button) with confirmation
        self.root.protocol("WM_DELETE_WINDOW", self.confirm_exit)

    # ------------------------------------------------------------------
    # Setup
    # ------------------------------------------------------------------
    def _configure_root(self):
        self.root.title(self.APP_TITLE)
        self.root.geometry("880x680")
        self.root.minsize(820, 640)
        self.root.configure(bg=self.BG_COLOR)

        # Try to set a window icon (won't crash if unavailable)
        icon_path = os.path.join(os.path.dirname(__file__), "assets", "icon.png")
        try:
            if os.path.exists(icon_path):
                icon_img = tk.PhotoImage(file=icon_path)
                self.root.iconphoto(True, icon_img)
                self._icon_img_ref = icon_img  # keep reference alive
        except tk.TclError:
            pass  # Icon format not supported on this platform; ignore.

        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("TCheckbutton", font=("Segoe UI", 11), background="white")
        style.configure("Header.TLabel", font=("Segoe UI", 20, "bold"),
                         background=self.HEADER_COLOR, foreground="white")
        style.configure("SubHeader.TLabel", font=("Segoe UI", 10),
                         background=self.HEADER_COLOR, foreground="#D6EAF8")
        style.configure("Section.TLabel", font=("Segoe UI", 13, "bold"),
                         background=self.BG_COLOR, foreground=self.HEADER_COLOR)
        style.configure("Stat.TLabel", font=("Segoe UI", 11),
                         background="white")
        style.configure("Accent.TButton", font=("Segoe UI", 10, "bold"))
        style.configure("Green.Horizontal.TProgressbar", troughcolor="#EAECEE",
                         background="#28B463")

    # ------------------------------------------------------------------
    # Menu Bar
    # ------------------------------------------------------------------
    def _build_menu_bar(self):
        menu_bar = tk.Menu(self.root)

        file_menu = tk.Menu(menu_bar, tearoff=0)
        file_menu.add_command(label="Generate Report\tCtrl+G",
                               command=self.generate_report)
        file_menu.add_command(label="Reset Checklist\tCtrl+R",
                               command=self.reset_checklist)
        file_menu.add_separator()
        file_menu.add_command(label="Exit\tCtrl+Q", command=self.confirm_exit)
        menu_bar.add_cascade(label="File", menu=file_menu)

        help_menu = tk.Menu(menu_bar, tearoff=0)
        help_menu.add_command(label="Help Guide\tF1", command=self.show_help_window)
        help_menu.add_command(label="About", command=self.show_about_window)
        menu_bar.add_cascade(label="Help", menu=help_menu)

        self.root.config(menu=menu_bar)

        # Keyboard shortcuts
        self.root.bind("<Control-g>", lambda e: self.generate_report())
        self.root.bind("<Control-r>", lambda e: self.reset_checklist())
        self.root.bind("<Control-q>", lambda e: self.confirm_exit())
        self.root.bind("<F1>", lambda e: self.show_help_window())

    # ------------------------------------------------------------------
    # Header
    # ------------------------------------------------------------------
    def _build_header(self):
        header = tk.Frame(self.root, bg=self.HEADER_COLOR, height=90)
        header.pack(fill="x", side="top")

        title_lbl = ttk.Label(header, text="Accessibility Checklist App",
                               style="Header.TLabel")
        title_lbl.pack(anchor="w", padx=20, pady=(14, 0))

        subtitle_lbl = ttk.Label(
            header,
            text="Document Accessibility Review  |  WCAG  \u2022  Section 508  \u2022  PDF/UA",
            style="SubHeader.TLabel"
        )
        subtitle_lbl.pack(anchor="w", padx=20, pady=(0, 12))

    # ------------------------------------------------------------------
    # Main Layout (Checklist + Dashboard)
    # ------------------------------------------------------------------
    def _build_main_layout(self):
        container = tk.Frame(self.root, bg=self.BG_COLOR)
        container.pack(fill="both", expand=True, padx=16, pady=12)

        # Left: Checklist panel
        left_panel = tk.Frame(container, bg="white", bd=1, relief="solid")
        left_panel.pack(side="left", fill="both", expand=True, padx=(0, 8))

        ttk.Label(left_panel, text="Accessibility Checklist",
                  style="Section.TLabel", background="white").pack(
            anchor="w", padx=14, pady=(12, 6))

        checklist_frame = tk.Frame(left_panel, bg="white")
        checklist_frame.pack(fill="both", expand=True, padx=14, pady=4)

        for item in self.checklist_manager.items:
            var = tk.BooleanVar(value=False)
            self.check_vars[item.key] = var

            row = tk.Frame(checklist_frame, bg="white")
            row.pack(fill="x", pady=4)

            cb = ttk.Checkbutton(row, text=item.label, variable=var)
            cb.pack(side="left", anchor="w")
            ToolTip(cb, f"{item.standard_reference}\n{item.recommendation}")

        # Buttons row
        btn_frame = tk.Frame(left_panel, bg="white")
        btn_frame.pack(fill="x", padx=14, pady=(6, 14))

        submit_btn = ttk.Button(btn_frame, text="Submit", style="Accent.TButton",
                                 command=self.submit_checklist)
        submit_btn.grid(row=0, column=0, padx=4, pady=4, sticky="ew")

        report_btn = ttk.Button(btn_frame, text="Generate Report",
                                 style="Accent.TButton", command=self.generate_report)
        report_btn.grid(row=0, column=1, padx=4, pady=4, sticky="ew")

        reset_btn = ttk.Button(btn_frame, text="Reset", style="Accent.TButton",
                                command=self.reset_checklist)
        reset_btn.grid(row=0, column=2, padx=4, pady=4, sticky="ew")

        exit_btn = ttk.Button(btn_frame, text="Exit", style="Accent.TButton",
                               command=self.confirm_exit)
        exit_btn.grid(row=0, column=3, padx=4, pady=4, sticky="ew")

        for col in range(4):
            btn_frame.columnconfigure(col, weight=1)

        # Right: Dashboard panel
        right_panel = tk.Frame(container, bg="white", bd=1, relief="solid", width=280)
        right_panel.pack(side="right", fill="y", padx=(8, 0))
        right_panel.pack_propagate(False)

        ttk.Label(right_panel, text="Dashboard", style="Section.TLabel",
                  background="white").pack(anchor="w", padx=14, pady=(12, 10))

        self.total_lbl = ttk.Label(right_panel, text="Total Checks: 10", style="Stat.TLabel")
        self.total_lbl.pack(anchor="w", padx=14, pady=3)

        self.passed_lbl = ttk.Label(right_panel, text="Passed: 0", style="Stat.TLabel")
        self.passed_lbl.pack(anchor="w", padx=14, pady=3)

        self.failed_lbl = ttk.Label(right_panel, text="Failed: 10", style="Stat.TLabel")
        self.failed_lbl.pack(anchor="w", padx=14, pady=3)

        ttk.Label(right_panel, text="Accessibility Percentage:",
                  style="Stat.TLabel", background="white").pack(
            anchor="w", padx=14, pady=(14, 2))

        self.progress = ttk.Progressbar(
            right_panel, orient="horizontal", length=220, mode="determinate",
            style="Green.Horizontal.TProgressbar"
        )
        self.progress.pack(padx=14, pady=(0, 6))

        self.percentage_lbl = ttk.Label(right_panel, text="0%",
                                         font=("Segoe UI", 16, "bold"),
                                         background="white")
        self.percentage_lbl.pack(padx=14, pady=(0, 10))

        self.status_lbl = ttk.Label(right_panel, text="Status: Not Submitted",
                                     font=("Segoe UI", 11, "bold"), background="white")
        self.status_lbl.pack(anchor="w", padx=14, pady=(4, 12))

        ttk.Separator(right_panel, orient="horizontal").pack(fill="x", padx=14, pady=6)

        ttk.Label(right_panel, text="Recommendations appear here after\n"
                                     "you click Submit or Generate Report.",
                  style="Stat.TLabel", background="white", justify="left",
                  wraplength=240).pack(anchor="w", padx=14, pady=6)

        # Scrollable text area for recommendations preview
        rec_frame = tk.Frame(right_panel, bg="white")
        rec_frame.pack(fill="both", expand=True, padx=14, pady=(4, 12))

        rec_scroll = tk.Scrollbar(rec_frame)
        rec_scroll.pack(side="right", fill="y")

        self.rec_text = tk.Text(rec_frame, wrap="word", height=10, width=28,
                                 yscrollcommand=rec_scroll.set,
                                 font=("Segoe UI", 9), bd=0, bg="#FBFCFC")
        self.rec_text.pack(fill="both", expand=True)
        self.rec_text.config(state="disabled")
        rec_scroll.config(command=self.rec_text.yview)

    # ------------------------------------------------------------------
    # Status Bar
    # ------------------------------------------------------------------
    def _build_status_bar(self):
        self.status_bar = tk.Label(
            self.root, text="Ready.", bd=1, relief="sunken", anchor="w",
            font=("Segoe UI", 9), bg="#EAECEE"
        )
        self.status_bar.pack(side="bottom", fill="x")

    def set_status(self, text: str):
        self.status_bar.config(text=text)

    # ------------------------------------------------------------------
    # Core Actions
    # ------------------------------------------------------------------
    def _sync_checklist_state(self):
        """Push the current checkbox values into the ChecklistManager."""
        for key, var in self.check_vars.items():
            self.checklist_manager.set_checked(key, var.get())

    def submit_checklist(self):
        """Handle the Submit button: evaluate and update the dashboard."""
        self._sync_checklist_state()
        self._update_dashboard()
        self.set_status("Checklist submitted. Dashboard updated.")

    def _update_dashboard(self):
        summary = self.checklist_manager.get_summary()

        self.total_lbl.config(text=f"Total Checks: {summary['total']}")
        self.passed_lbl.config(text=f"Passed: {summary['passed']}")
        self.failed_lbl.config(text=f"Failed: {summary['failed']}")

        pct = summary["percentage"]
        self.progress["value"] = pct
        self.percentage_lbl.config(text=f"{pct}%")

        status = summary["status"]
        color = status_color(status)
        self.status_lbl.config(text=f"Status: {status}", foreground=color)

        # Update recommendations preview panel
        self.rec_text.config(state="normal")
        self.rec_text.delete("1.0", tk.END)
        recs = summary["recommendations"]
        if recs:
            for i, rec in enumerate(recs, start=1):
                self.rec_text.insert(tk.END, f"{i}. {rec['label']}\n")
                self.rec_text.insert(tk.END, f"   -> {rec['recommendation']}\n\n")
        else:
            self.rec_text.insert(tk.END, "All checklist items passed. "
                                          "No recommendations.")
        self.rec_text.config(state="disabled")

    def reset_checklist(self):
        """Reset all checkboxes and dashboard values to their initial state."""
        confirmed = messagebox.askyesno(
            "Confirm Reset",
            "This will clear all checklist selections. Continue?"
        )
        if not confirmed:
            return

        for var in self.check_vars.values():
            var.set(False)
        self.checklist_manager.reset_all()

        self.progress["value"] = 0
        self.percentage_lbl.config(text="0%")
        self.status_lbl.config(text="Status: Not Submitted", foreground="#333333")
        self.total_lbl.config(text=f"Total Checks: {self.checklist_manager.total_count()}")
        self.passed_lbl.config(text="Passed: 0")
        self.failed_lbl.config(text=f"Failed: {self.checklist_manager.total_count()}")

        self.rec_text.config(state="normal")
        self.rec_text.delete("1.0", tk.END)
        self.rec_text.config(state="disabled")

        self.set_status("Checklist reset.")

    def generate_report(self):
        """Sync state, update dashboard, and save the report to disk."""
        self._sync_checklist_state()
        self._update_dashboard()

        try:
            generator = ReportGenerator(self.checklist_manager)
            saved_path = generator.save_report("accessibility_report.txt")
        except IOError as e:
            messagebox.showerror("Report Generation Failed", str(e))
            self.set_status("Report generation failed.")
            return

        self.set_status(f"Report saved to: {saved_path}")
        messagebox.showinfo(
            "Report Generated",
            f"Accessibility report generated successfully!\n\nSaved to:\n{saved_path}"
        )

    # ------------------------------------------------------------------
    # Dialog Windows
    # ------------------------------------------------------------------
    def show_about_window(self):
        about = tk.Toplevel(self.root)
        about.title("About")
        about.geometry("380x260")
        about.resizable(False, False)
        about.configure(bg="white")
        about.transient(self.root)
        about.grab_set()

        tk.Label(about, text=self.APP_TITLE, font=("Segoe UI", 14, "bold"),
                 bg="white", fg=self.HEADER_COLOR).pack(pady=(20, 6))
        tk.Label(about, text="Version 1.0", font=("Segoe UI", 10), bg="white").pack()
        tk.Label(
            about,
            text=("A simulated document accessibility review tool built "
                  "with Python and Tkinter.\n\nDemonstrates knowledge of:\n"
                  "WCAG, Section 508, PDF/UA,\ndocument remediation, and QA."),
            font=("Segoe UI", 10), bg="white", justify="center", wraplength=320
        ).pack(pady=14)
        tk.Label(about, text=f"Report generated for demonstration on {get_current_date()}",
                 font=("Segoe UI", 8), bg="white", fg="#666666").pack(side="bottom", pady=10)

        ttk.Button(about, text="Close", command=about.destroy).pack(pady=6)

    def show_help_window(self):
        help_win = tk.Toplevel(self.root)
        help_win.title("Help Guide")
        help_win.geometry("460x420")
        help_win.configure(bg="white")
        help_win.transient(self.root)
        help_win.grab_set()

        tk.Label(help_win, text="How to Use This App",
                 font=("Segoe UI", 13, "bold"), bg="white",
                 fg=self.HEADER_COLOR).pack(pady=(16, 8))

        help_text = (
            "1. Review each accessibility checklist item.\n\n"
            "2. Check the box for each criterion the document meets.\n"
            "   Hover over an item to see its recommendation and the "
            "related accessibility standard.\n\n"
            "3. Click 'Submit' to calculate your score and update the "
            "dashboard on the right.\n\n"
            "4. Click 'Generate Report' to save a full report as "
            "'accessibility_report.txt' in the app folder.\n\n"
            "5. Click 'Reset' to clear the checklist and start over.\n\n"
            "Keyboard Shortcuts:\n"
            "   Ctrl+G - Generate Report\n"
            "   Ctrl+R - Reset Checklist\n"
            "   Ctrl+Q - Exit\n"
            "   F1     - Open this Help window"
        )
        text_widget = tk.Text(help_win, wrap="word", font=("Segoe UI", 10),
                               bg="white", bd=0, padx=16, pady=4)
        text_widget.insert("1.0", help_text)
        text_widget.config(state="disabled")
        text_widget.pack(fill="both", expand=True, padx=8)

        ttk.Button(help_win, text="Close", command=help_win.destroy).pack(pady=10)

    def confirm_exit(self):
        """Show a confirmation dialog before closing the application."""
        confirmed = messagebox.askyesno(
            "Exit Application",
            "Are you sure you want to exit the Accessibility Checklist App?"
        )
        if confirmed:
            self.root.destroy()


def main():
    """Application entry point."""
    root = tk.Tk()
    app = AccessibilityCheckerApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
