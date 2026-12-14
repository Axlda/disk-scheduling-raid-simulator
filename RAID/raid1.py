"""Teammate 3 will implement RAID 1. See README.md for the array interface."""


def create_array(drives):
    raise NotImplementedError("RAID 1 implementation pending")


from .drive import Drive


class Raid1:
    def __init__(self, drives: list[Drive]):
        if len(drives) < 2:
            raise ValueError("RAID 1 needs at least two drives.")

        self.drives = list(drives)
        self.capacity = min(drive.capacity for drive in self.drives)
        self.blocks_written = 0
        self.pending_rebuild: set[int] = set()

    def _active_drives(self) -> list[Drive]:
        # a replacement can serve data only after it has been rebuilt
        return [
            drive
            for index, drive in enumerate(self.drives)
            if not drive.failed and index not in self.pending_rebuild
        ]

    def _check_drive_index(self, index: int) -> None:
        if not 0 <= index < len(self.drives):
            raise IndexError("Drive index is out of range.")

    def write(self, data: list[int]) -> None:
        active_drives = self._active_drives()
        if not active_drives:
            raise RuntimeError("RAID 1 has no readable mirrors.")

        if self.blocks_written + len(data) > self.capacity:
            raise ValueError("The data exceeds the remaining array capacity.")

        # copy each new block to the same slot on every active mirror
        for block, value in enumerate(data, start=self.blocks_written):
            for drive in active_drives:
                drive.write(block, value)

        self.blocks_written += len(data)

    def read(self, block: int) -> int | None:
        if not 0 <= block < self.capacity:
            raise IndexError("Array block index is out of range.")

        active_drives = self._active_drives()
        if not active_drives:
            raise RuntimeError("RAID 1 has no readable mirrors.")

        # any active mirror has a complete copy of the data
        return active_drives[0].read(block)

    def fail(self, index: int) -> None:
        self._check_drive_index(index)
        self.drives[index].fail()

    def replace(self, index: int, drive: Drive) -> None:
        self._check_drive_index(index)
        if not self.drives[index].failed:
            raise ValueError("Only a failed drive can be replaced.")

        if drive in self.drives or drive.failed or drive.capacity < self.capacity:
            raise ValueError("Use a new working drive with enough capacity.")

        if any(block is not None for block in drive.blocks):
            raise ValueError("The replacement drive must be empty.")

        self.drives[index] = drive
        self.pending_rebuild.add(index)

    def rebuild(self, index: int) -> None:
        self._check_drive_index(index)
        replacement = self.drives[index]
        if index not in self.pending_rebuild or replacement.failed:
            raise ValueError("Install a working replacement drive before rebuilding.")

        active_drives = self._active_drives()
        if not active_drives:
            raise RuntimeError("There is no surviving mirror to rebuild from.")

        # copy all written blocks before marking the replacement ready
        source = active_drives[0]
        for block in range(self.blocks_written):
            value = source.read(block)
            if value is not None:
                replacement.write(block, value)

        self.pending_rebuild.remove(index)

    def status(self) -> dict:
        active_count = len(self._active_drives())
        if active_count == 0:
            recovery_state = "unavailable"
        elif active_count < len(self.drives):
            recovery_state = "degraded"
        else:
            recovery_state = "healthy"

        return {
            "usable_capacity": self.capacity,
            "available": active_count > 0,
            "recovery_state": recovery_state,
            "drives": [
                {
                    "index": index,
                    "failed": drive.failed,
                    "needs_rebuild": index in self.pending_rebuild,
                    "blocks": None if drive.failed else drive.blocks.copy(),
                }
                for index, drive in enumerate(self.drives)
            ],
        }


def create_array(drives: list[Drive]) -> Raid1:
    # use the same factory function name as raid 0
    return Raid1(drives)