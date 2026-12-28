"""Synthetic requests and the scenario data shared with the later RAID stages."""
from dataclasses import dataclass, field
import random

from .runner import Result

SIZES = {"Low": 6, "Medium": 12, "High": 24}
MAXIMUM = 199
FILES = {
    "Upload": ("Assignment.pdf", "OS_Report.docx", "Lab_Exercise.py", "Project.zip"),
    "Download": ("Lecture_05.pdf", "Lab_Guide.pdf", "Project_Template.zip"),
    "Open file": ("Notes.docx", "Research_Paper.pdf", "Presentation.pptx"),
}


@dataclass(frozen=True)
class Request:
    id: str
    student: str
    file: str
    operation: str
    cylinder: int
    status: str = "Pending"


@dataclass
class Scenario:
    stage: int = 1
    head: int = 53
    level: str = "Medium"
    requests: tuple[Request, ...] = ()
    queue: tuple[int, ...] = ()
    visible: int = 0
    results: dict[tuple[str, str], Result] = field(default_factory=dict)
    selected: Result | None = None  # Scheduling result passed to Disk Failure

    def generate(self, level, head):
        self.level, self.head = level, head
        rows = []
        for student in random.sample(range(1000, 10000), SIZES[level]):
            operation = random.choice(list(FILES))
            rows.append(Request(f"R{len(rows)+1:02}", f"S{student}", random.choice(FILES[operation]),
                                operation, random.randint(0, MAXIMUM)))
        self.requests = tuple(rows)
        self.queue = tuple(row.cylinder for row in rows)
        self.visible = 0
        self.results.clear()
        self.selected = None
