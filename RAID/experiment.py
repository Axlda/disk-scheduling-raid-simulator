"""Observe the existing array interface without changing any RAID algorithms."""
from . import raid0, raid1, raid5
from .drive import Drive

LEVELS = {"RAID 0": raid0, "RAID 1": raid1, "RAID 5": raid5}
DESCRIPTIONS = {
    "RAID 0": "Stripes blocks across drives. All capacity is usable, but there is no backup copy.",
    "RAID 1": "Mirrors each block on every active drive. One surviving copy can serve the data.",
    "RAID 5": "Rotates XOR parity across drives. One missing block per stripe can be reconstructed.",
}


class ObservedDrive(Drive):
    """Like CountingDrive, retain successful accesses in execution order."""

    def __init__(self, size, index, log):
        super().__init__(size)
        self.index = index
        self.log = log

    def read(self, index):
        value = super().read(index)
        self.log.append(("read", self.index, index, value))
        return value

    def write(self, index, value):
        super().write(index, value)
        self.log.append(("write", self.index, index, value))


class Experiment:
    def __init__(self, level, count, size):
        self.level, self.count, self.size = level, count, size
        self.log = []
        self.array = LEVELS[level].create_array(
            [ObservedDrive(size, i, self.log) for i in range(count)])
        self.original = []
        self.before_failure = {}
        self.failed_index = None
        self.retrieval = None
        self.recovery = "Unavailable" if level == "RAID 0" else "Not attempted"
        self.sources = []
        self.events = []
        self.before = []
        self.action = ""
        self.message = ""
        self.error = False

    @property
    def status(self):
        return self.array.status()

    @property
    def healthy(self):
        return sum(not d["failed"] and not d.get("needs_rebuild") for d in self.status["drives"])

    @property
    def raw(self):
        return self.count * self.size

    def begin(self, action):
        self.before = self.status["drives"]
        self.log.clear()
        self.events = []
        self.sources = []
        self.action, self.message, self.error = action, "", False

    def collect_events(self):
        # Each physical write consumes the preceding source reads, including
        # intermediate parity writes when appending to a partial stripe.
        reads = []
        for operation, drive, slot, value in self.log:
            if operation == "read":
                reads.append((drive, slot, value))
            else:
                self.events.append(dict(drive=drive, slot=slot, value=value, sources=reads))
                reads = []
        self.sources = reads
        self.log.clear()

    def write(self, values):
        if not values or any(type(v) is not int or not 0 <= v <= 255 for v in values):
            raise ValueError("Enter one or more whole numbers from 0 to 255.")
        self.begin("Write")
        self.array.write(list(values))
        self.original.extend(values)
        self.collect_events()
        self.message = f"Stored {len(values)} logical blocks."

    def fail(self, index):
        if not self.original:
            raise ValueError("Store data before simulating a failure.")
        if self.status["drives"][index]["failed"]:
            raise ValueError("This drive has already failed.")
        self.begin("Failure")
        self.before_failure[index] = self.before[index]["blocks"]
        self.array.fail(index)
        self.failed_index, self.retrieval = index, None
        self.recovery = "Not attempted" if self.status["available"] else "Unavailable"

    def read(self, block):
        if not 0 <= block < len(self.original):
            raise ValueError("Choose a written logical block.")
        self.begin("Read")
        try:
            value = self.array.read(block)
        except RuntimeError as error:
            self.message, self.error = str(error), True
        else:
            self.error = value != self.original[block]
            if self.error:
                self.message = "Read value differs from the original block."
            else:
                self.collect_events()
                if len(self.sources) > 1:
                    terms = " XOR ".join(str(v or 0) for _, _, v in self.sources)
                    self.message = f"Reconstructed B{block+1} from the surviving stripe · {terms} = {value}."
                else:
                    source = self.sources[0][0] + 1
                    kind = "mirror" if self.level == "RAID 1" else "drive"
                    self.message = f"Read B{block+1} from {kind} {source} · verified value {value}."
        self.retrieval = (block, not self.error)
        return not self.error

    def replace(self, index):
        if self.level == "RAID 0" or not self.status["available"]:
            raise RuntimeError("No surviving redundancy is available for a rebuild.")
        self.begin("Replace")
        self.array.replace(index, ObservedDrive(self.size, index, self.log))
        self.message = f"Drive {index+1} is empty and awaits a rebuild."

    def rebuild(self, index):
        self.begin("Rebuild")
        try:
            self.array.rebuild(index)
            self.collect_events()
            # Reading a healthy mirror alone could conceal a bad replacement.
            # Check its physical contents too, including parity and empty slots.
            expected = self.before_failure[index]
            if self.level == "RAID 1":
                expected = self.original + [None] * (self.size - len(self.original))
            actual = self.status["drives"][index]["blocks"]
            readback = [self.array.read(i) for i in range(len(self.original))]
            self.log.clear()
            if expected != actual or readback != self.original:
                raise RuntimeError("The replacement or logical data differs from the original.")
        except (ValueError, RuntimeError, NotImplementedError):
            self.recovery = "Failed"
            self.events = []
            raise
        self.recovery = "Verified"
        self.message = f"Recovery successful. Drive {index+1} and all {len(readback)} logical blocks verified."

    def layout(self):
        """Label physical slots using the parity positions reported by the array."""
        parity = self.status.get("parity_locations", [])
        labels = [[] for _ in range(self.count)]
        block = 0
        for slot in range(self.size):
            for disk in range(self.count):
                if slot < len(parity) and disk == parity[slot]:
                    label = f"P{slot+1}"
                elif self.level == "RAID 1":
                    label = f"B{slot+1}"
                else:
                    block += 1
                    label = f"B{block}"
                labels[disk].append(label)
        return labels

    def report(self, files):
        block, retrieved = self.retrieval
        return {
            "RAID level": self.level, "Drives": self.count,
            "Usable blocks": self.array.capacity, "Failed drive": self.failed_index + 1,
            "Assignment": files[block], "Retrieval": "Success" if retrieved else "Unavailable",
            "Recovery": self.recovery, "Final status": self.status["recovery_state"].title(),
        }
