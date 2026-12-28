"""Synthetic requests and the scenario data shared with the later RAID stages."""
from dataclasses import dataclass, field
import random

from RAID.experiment import Experiment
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

    experiment: Experiment | None = None
    history: list[dict] = field(default_factory=list)

    @property
    def uploads(self):
        return [r for r in self.requests if r.operation == "Upload"][:4]

    @property
    def files(self):
        return [f"{r.id} · {r.student} · {r.file}" for r in self.uploads]

    @property
    def payload(self):
        # One integer token per assignment, independent of disk scheduling.
        return [int(r.id[1:]) for r in self.uploads]

    def storage(self, level, *, fresh=False):
        if self.experiment is None or fresh or self.experiment.level != level:
            if self.experiment and self.experiment.retrieval:
                self.history.append(self.experiment.report(self.files))
            self.experiment = Experiment(level, 3, 4)
        return self.experiment

    def raid_results(self):
        rows = self.history.copy()
        if self.experiment and self.experiment.retrieval:
            rows.append(self.experiment.report(self.files))
        return rows

    def generate(self, level, head):
        self.level, self.head = level, head
        rows = []
        for student in random.sample(range(1000, 10000), SIZES[level]):
            operation = random.choice(list(FILES))
            rows.append(Request(f"R{len(rows)+1:02}", f"S{student}", random.choice(FILES[operation]),
                                operation, random.randint(0, MAXIMUM)))
        # Guarantee a useful stripe of real uploads even for a low workload.
        other = [i for i, row in enumerate(rows) if row.operation != "Upload"]
        upload_count = len(rows) - len(other)
        for i in random.sample(other, max(0, 3 - upload_count)):
            row = rows[i]
            rows[i] = Request(row.id, row.student, random.choice(FILES["Upload"]), "Upload", row.cylinder)
        self.requests = tuple(rows)
        self.experiment = None
        self.history.clear()
        self.queue = tuple(row.cylinder for row in rows)
        self.visible = 0
        self.results.clear()
        self.selected = None
