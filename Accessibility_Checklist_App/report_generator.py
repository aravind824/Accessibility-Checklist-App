"""
report_generator.py
--------------------
Handles generation of the professional accessibility report
(accessibility_report.txt) based on the current checklist state.
"""

import os
from utils import get_current_timestamp, wrap_text


class ReportGenerator:
    """
    Builds and saves a formatted, professional accessibility report
    summarizing the checklist results, score, and recommendations.
    """

    PROJECT_NAME = "Accessibility Checklist App"
    LINE = "=" * 70
    THIN_LINE = "-" * 70

    def __init__(self, checklist_manager):
        """
        Args:
            checklist_manager: An instance of ChecklistManager providing
                the checklist state and computed score.
        """
        self.checklist_manager = checklist_manager

    def build_report_text(self) -> str:
        """Construct the full report as a single formatted string."""
        summary = self.checklist_manager.get_summary()
        lines = []

        # Header
        lines.append(self.LINE)
        lines.append(f"{self.PROJECT_NAME.upper():^70}")
        lines.append("ACCESSIBILITY REVIEW REPORT".center(70))
        lines.append(self.LINE)
        lines.append(f"Generated On : {get_current_timestamp()}")
        lines.append(self.THIN_LINE)
        lines.append("")

        # Checklist Results
        lines.append("CHECKLIST RESULTS")
        lines.append(self.THIN_LINE)
        for item in summary["items"]:
            mark = "[PASS]" if item.checked else "[FAIL]"
            lines.append(f"{mark}  {item.label}")
            lines.append(f"        Standard Reference: {item.standard_reference}")
        lines.append("")

        # Score Section
        lines.append("SCORE SUMMARY")
        lines.append(self.THIN_LINE)
        lines.append(f"Total Checks       : {summary['total']}")
        lines.append(f"Passed Checks      : {summary['passed']}")
        lines.append(f"Failed Checks      : {summary['failed']}")
        lines.append(f"Accessibility Score: {summary['passed']}/{summary['total']}")
        lines.append(f"Percentage         : {summary['percentage']}%")
        lines.append(f"Status             : {summary['status']}")
        lines.append("")

        # Recommendations
        lines.append("RECOMMENDATIONS")
        lines.append(self.THIN_LINE)
        if summary["recommendations"]:
            for i, rec in enumerate(summary["recommendations"], start=1):
                lines.append(f"{i}. Missing: {rec['label']}")
                lines.append(f"   -> {wrap_text(rec['recommendation'], 66)}")
                lines.append(f"   (Reference: {rec['standard_reference']})")
                lines.append("")
        else:
            lines.append("No issues found. Document meets all checked "
                          "accessibility criteria in this checklist.")
            lines.append("")

        # Footer
        lines.append(self.LINE)
        lines.append("This report was generated automatically by the "
                      "Accessibility Checklist App.".center(70))
        lines.append("It is intended for internal QA and training purposes.".center(70))
        lines.append(self.LINE)

        return "\n".join(lines)

    def save_report(self, filepath: str = "accessibility_report.txt") -> str:
        """
        Save the generated report to disk.

        Args:
            filepath: Destination path for the report file.

        Returns:
            The absolute path of the saved report file.

        Raises:
            IOError: If the file cannot be written.
        """
        report_text = self.build_report_text()
        try:
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(report_text)
        except IOError as e:
            raise IOError(f"Failed to save report to '{filepath}': {e}")

        return os.path.abspath(filepath)
