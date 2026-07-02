"""
checklist.py
-------------
Defines the accessibility checklist data and the ChecklistManager class,
which tracks checked/unchecked state, calculates scores, and produces
recommendations for any failed checks.

Accessibility concepts referenced (for interview context):
    - WCAG 2.1/2.2 (Web Content Accessibility Guidelines)
    - Section 508 (U.S. federal accessibility law)
    - PDF/UA (ISO 14289 - Universal Accessibility for PDF)
"""

from dataclasses import dataclass, field
from typing import List, Dict


@dataclass
class ChecklistItem:
    """
    Represents a single accessibility checklist item.

    Attributes:
        key: A short, unique identifier for the item (used internally).
        label: The human-readable checklist description shown in the GUI.
        recommendation: Guidance shown to the user if this item is NOT checked.
        standard_reference: The relevant accessibility standard(s) this item
            maps to (WCAG success criterion, Section 508, or PDF/UA clause).
        checked: Whether the user has marked this item as compliant.
    """
    key: str
    label: str
    recommendation: str
    standard_reference: str
    checked: bool = False


class ChecklistManager:
    """
    Manages the full set of accessibility checklist items.

    Responsibilities:
        - Hold the master list of checklist items.
        - Track pass/fail state for each item.
        - Calculate the accessibility score and percentage.
        - Determine the overall status label (Excellent/Good/etc.)
        - Generate a list of recommendations for failed items.
    """

    def __init__(self):
        # The master checklist. Each entry maps to real-world document
        # accessibility remediation concerns (PDF, Word, Excel, PowerPoint).
        self.items: List[ChecklistItem] = [
            ChecklistItem(
                key="doc_title",
                label="Document Title Added",
                recommendation="Add a clear, descriptive document title in the "
                                "file properties/metadata so screen readers and "
                                "browser tabs display meaningful information.",
                standard_reference="WCAG 2.4.2 | Section 508",
            ),
            ChecklistItem(
                key="heading_structure",
                label="Heading Structure Correct",
                recommendation="Use a logical, sequential heading structure "
                                "(H1 -> H2 -> H3) so assistive technology users "
                                "can navigate the document efficiently.",
                standard_reference="WCAG 1.3.1, 2.4.6 | PDF/UA",
            ),
            ChecklistItem(
                key="alt_text",
                label="Alt Text Added for Images",
                recommendation="Add descriptive alt text for all meaningful "
                                "images, charts, and graphics. Decorative images "
                                "should be marked as artifacts.",
                standard_reference="WCAG 1.1.1 | Section 508 | PDF/UA",
            ),
            ChecklistItem(
                key="reading_order",
                label="Reading Order Correct",
                recommendation="Ensure content is read in the correct logical "
                                "sequence by screen readers, matching the "
                                "intended visual flow of the document.",
                standard_reference="WCAG 1.3.2 | PDF/UA",
            ),
            ChecklistItem(
                key="tables_tagged",
                label="Tables Properly Tagged",
                recommendation="Tag tables with proper header rows/columns "
                                "(TH elements) so data relationships are "
                                "announced correctly by screen readers.",
                standard_reference="WCAG 1.3.1 | Section 508 | PDF/UA",
            ),
            ChecklistItem(
                key="hyperlinks",
                label="Hyperlinks are Descriptive",
                recommendation="Replace generic link text such as 'click here' "
                                "with descriptive text that explains the "
                                "destination or purpose of the link.",
                standard_reference="WCAG 2.4.4",
            ),
            ChecklistItem(
                key="doc_language",
                label="Document Language Set",
                recommendation="Set the primary document language in the file "
                                "metadata so screen readers use the correct "
                                "pronunciation and voice profile.",
                standard_reference="WCAG 3.1.1 | PDF/UA",
            ),
            ChecklistItem(
                key="bookmarks",
                label="Bookmarks Added",
                recommendation="Add bookmarks for long documents to allow "
                                "easier navigation, mirroring the heading "
                                "structure.",
                standard_reference="PDF/UA | Best Practice",
            ),
            ChecklistItem(
                key="color_contrast",
                label="Color Contrast Verified",
                recommendation="Verify text and background color contrast "
                                "meets at least a 4.5:1 ratio for normal text "
                                "(3:1 for large text).",
                standard_reference="WCAG 1.4.3",
            ),
            ChecklistItem(
                key="lists_structured",
                label="Lists Properly Structured",
                recommendation="Use proper list formatting (bulleted/numbered "
                                "list elements) rather than manually typed "
                                "dashes or numbers, so structure is conveyed "
                                "programmatically.",
                standard_reference="WCAG 1.3.1",
            ),
        ]

    # ------------------------------------------------------------------
    # State management
    # ------------------------------------------------------------------
    def set_checked(self, key: str, value: bool) -> None:
        """Update the checked state of a single item by its key."""
        for item in self.items:
            if item.key == key:
                item.checked = value
                return
        raise KeyError(f"No checklist item found with key '{key}'")

    def reset_all(self) -> None:
        """Reset all checklist items to unchecked."""
        for item in self.items:
            item.checked = False

    # ------------------------------------------------------------------
    # Scoring
    # ------------------------------------------------------------------
    def total_count(self) -> int:
        return len(self.items)

    def passed_count(self) -> int:
        return sum(1 for item in self.items if item.checked)

    def failed_count(self) -> int:
        return self.total_count() - self.passed_count()

    def percentage(self) -> float:
        """Return the accessibility score as a percentage (0-100)."""
        if self.total_count() == 0:
            return 0.0
        return round((self.passed_count() / self.total_count()) * 100, 1)

    def status_label(self) -> str:
        """
        Return the qualitative status based on percentage:
            100%      -> Excellent
            80-99%    -> Good
            60-79%    -> Needs Improvement
            <60%      -> Poor
        """
        pct = self.percentage()
        if pct == 100:
            return "Excellent"
        elif pct >= 80:
            return "Good"
        elif pct >= 60:
            return "Needs Improvement"
        else:
            return "Poor"

    # ------------------------------------------------------------------
    # Recommendations
    # ------------------------------------------------------------------
    def get_recommendations(self) -> List[Dict[str, str]]:
        """
        Return a list of recommendations for every unchecked item.
        Each recommendation is a dict with 'label' and 'recommendation'.
        """
        return [
            {
                "label": item.label,
                "recommendation": item.recommendation,
                "standard_reference": item.standard_reference,
            }
            for item in self.items
            if not item.checked
        ]

    def get_summary(self) -> Dict:
        """Return a full summary dictionary used by the report generator."""
        return {
            "items": self.items,
            "total": self.total_count(),
            "passed": self.passed_count(),
            "failed": self.failed_count(),
            "percentage": self.percentage(),
            "status": self.status_label(),
            "recommendations": self.get_recommendations(),
        }
