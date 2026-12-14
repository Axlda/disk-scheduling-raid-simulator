"""Teammate 3 will implement RAID 0. See README.md for the array interface."""


def create_array(drives):
    raise NotImplementedError("RAID 0 implementation pending")

from .drive import Drive


class Raid0:
    def __init__(self, drives: list[Drive]):
        if len(drives) < 2:
            raise ValueError("RAID 0 needs at least two drives.")

        self.drives = list(drives)

        # each drive contributes the same number of slots as the smallest drive
        smallest_capacity = min(drive.capacity for drive in self.drives)
        self.capacity = smallest_capacity * len(self.drives)
        self.blocks_written = 0

    @property
    def available(self) -> bool:
        # raid 0 needs every drive because there are no backup copies
        return all(not drive.failed for drive in self.drives)

    def _location(self, block: int) -> tuple[Drive, int]:
        if block < 0 or block >= self.capacity:
            raise IndexError("Array block index is out of range.")

        # the quotient gives the slot, and the remainder picks the drive
        drive_slot, drive_index = divmod(block, len(self.drives))
        return self.drives[drive_index], drive_slot

    def write(self, data: list[int]) -> None:
        if not self.available:
            raise RuntimeError("RAID 0 is unavailable after a drive failure.")

        # check that the whole write fits before changing any drive
        if self.blocks_written + len(data) > self.capacity:
            raise ValueError("The data exceeds the remaining array capacity.")

        # start at the next free logical block so each write appends data
        for block, value in enumerate(data, start=self.blocks_written):
            drive, slot = self._location(block)
            drive.write(slot, value)

        self.blocks_written += len(data)

    def read(self, block: int) -> int | None:
        if not self.available:
            raise RuntimeError("RAID 0 is unavailable after a drive failure.")

        # use the same mapping as write to find the block
        drive, slot = self._location(block)
        return drive.read(slot)

    def fail(self, index: int) -> None:
        if index < 0 or index >= len(self.drives):
            raise IndexError("Drive index is out of range.")

        self.drives[index].fail()

    def replace(self, index: int, drive: Drive) -> None:
        # an empty replacement cannot restore the data from the failed drive
        raise NotImplementedError("Create a fresh RAID 0 array after a drive fails.")

    def rebuild(self, index: int) -> None:
        raise NotImplementedError("RAID 0 cannot rebuild lost data.")

    def status(self) -> dict:
        # copy the block lists so the caller cannot change the stored data
        return {
            "usable_capacity": self.capacity,
            "available": self.available,
            "recovery_state": "healthy" if self.available else "unrecoverable",
            "drives": [
                {
                    "index": index,
                    "failed": drive.failed,
                    "blocks": None if drive.failed else drive.blocks.copy(),
                }
                for index, drive in enumerate(self.drives)
            ],
        }


def create_array(drives: list[Drive]) -> Raid0:
    # use the same factory function name for every raid level
    return Raid0(drives)