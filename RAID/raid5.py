
"""Educational RAID 5 simulator using integer data blocks and XOR parity."""

if __package__:
    from .drive import Drive
else:
    # Also support running: python RAID/raid5.py
    from drive import Drive


# Keep these original functions for the standalone Streamlit demo.
def create_raid5(data, disk_count=3):
    if disk_count < 3:
        raise ValueError("RAID 5 requires at least 3 disks.")

    rows = []
    blocks_per_stripe = disk_count - 1

    for start in range(0, len(data), blocks_per_stripe):
        stripe_index = len(rows)
        blocks = list(data[start:start + blocks_per_stripe])
        while len(blocks) < blocks_per_stripe:
            blocks.append(0)

        parity = 0
        for block in blocks:
            parity ^= block

        parity_disk = disk_count - 1 - (stripe_index % disk_count)
        row = []
        data_index = 0

        for disk in range(disk_count):
            if disk == parity_disk:
                row.append(("Parity", parity))
            else:
                row.append(("Data", blocks[data_index]))
                data_index += 1
        rows.append(row)

    return rows


def recover_disk(rows, failed_disk):
    if rows and not 0 <= failed_disk < len(rows[0]):
        raise IndexError("Drive index is out of range.")

    recovered = []
    for row in rows:
        value = 0
        for disk, block in enumerate(row):
            if disk != failed_disk:
                value ^= block[1]
        recovered.append(value)
    return recovered


class Raid5:
    """RAID 5 using the same Drive interface as Raid0 and Raid1."""

    def __init__(self, drives: list[Drive]):
        if len(drives) < 3:
            raise ValueError("RAID 5 requires at least 3 drives.")
        if len({id(drive) for drive in drives}) != len(drives):
            raise ValueError("Use a different Drive object for each disk.")

        self.drives = list(drives)
        self.stripe_capacity = min(drive.capacity for drive in drives)
        self.capacity = self.stripe_capacity * (len(drives) - 1)
        self.blocks_written = 0
        self.pending_rebuild: set[int] = set()

    def _check_drive_index(self, index: int) -> None:
        if not 0 <= index < len(self.drives):
            raise IndexError("Drive index is out of range.")

    def _missing_disks(self) -> list[int]:
        # A new replacement is not usable until rebuild finishes.
        return [
            index for index, drive in enumerate(self.drives)
            if drive.failed or index in self.pending_rebuild
        ]

    @property
    def available(self) -> bool:
        # RAID 5 survives one missing drive, but not two.
        return len(self._missing_disks()) <= 1

    def _layout(self, block: int) -> tuple[int, int, list[int], int]:
        disk_count = len(self.drives)
        stripe, position = divmod(block, disk_count - 1)
        parity_disk = disk_count - 1 - (stripe % disk_count)
        data_disks = [i for i in range(disk_count) if i != parity_disk]
        return stripe, parity_disk, data_disks, data_disks[position]

    def _recover_block(self, stripe: int, missing_disk: int) -> int:
        # XOR all surviving blocks, treating empty slots as zero.
        if self._missing_disks() != [missing_disk]:
            raise RuntimeError("RAID 5 can recover only one missing drive.")

        value = 0
        for index, drive in enumerate(self.drives):
            if index != missing_disk:
                block = drive.read(stripe)
                if block is not None:
                    value ^= block
        return value

    def write(self, data: list[int]) -> None:
        if any(type(value) is not int or value < 0 for value in data):
            raise ValueError("Data must contain non-negative integers.")
        if self._missing_disks():
            raise RuntimeError("Writing requires all RAID 5 drives to be healthy.")
        if self.blocks_written + len(data) > self.capacity:
            raise ValueError("Not enough RAID 5 capacity.")

        for block_index, value in enumerate(data, start=self.blocks_written):
            stripe, parity_disk, data_disks, disk_index = self._layout(block_index)
            self.drives[disk_index].write(stripe, value)

            parity = 0
            for index in data_disks:
                stored = self.drives[index].read(stripe)
                if stored is not None:
                    parity ^= stored
            self.drives[parity_disk].write(stripe, parity)

        self.blocks_written += len(data)

    def read(self, block: int) -> int | None:
        if not 0 <= block < self.capacity:
            raise IndexError("Array block index is out of range.")
        if not self.available:
            raise RuntimeError("RAID 5 is unavailable after two drive failures.")
        if block >= self.blocks_written:
            return None

        stripe, _, _, disk_index = self._layout(block)
        if disk_index in self._missing_disks():
            # Degraded read: reconstruct missing data without restoring the disk.
            return self._recover_block(stripe, disk_index)
        return self.drives[disk_index].read(stripe)

    def fail(self, index: int) -> None:
        self._check_drive_index(index)
        self.drives[index].fail()

    def replace(self, index: int, drive: Drive) -> None:
        self._check_drive_index(index)
        if not self.drives[index].failed:
            raise ValueError("Only a failed drive can be replaced.")
        if any(drive is existing for existing in self.drives):
            raise ValueError("Use a new replacement Drive.")
        if drive.failed or drive.capacity < self.stripe_capacity:
            raise ValueError("Replacement must be healthy and large enough.")
        if any(block is not None for block in drive.blocks):
            raise ValueError("Replacement drive must be empty.")

        self.drives[index] = drive
        self.pending_rebuild.add(index)

    def rebuild(self, index: int) -> None:
        self._check_drive_index(index)
        if index not in self.pending_rebuild or self.drives[index].failed:
            raise ValueError("Replace a failed disk before rebuilding it.")
        if not self.available:
            raise RuntimeError("Cannot rebuild when two drives are missing.")

        # Only stripes containing written data need to be rebuilt.
        data_per_stripe = len(self.drives) - 1
        stripe_count = (self.blocks_written + data_per_stripe - 1) // data_per_stripe
        for stripe in range(stripe_count):
            parity_disk = len(self.drives) - 1 - (stripe % len(self.drives))
            if index != parity_disk:
                data_disks = [i for i in range(len(self.drives)) if i != parity_disk]
                position = data_disks.index(index)
                logical_block = stripe * data_per_stripe + position
                if logical_block >= self.blocks_written:
                    # An unwritten data slot stays None (not zero).
                    continue

            recovered = self._recover_block(stripe, index)
            self.drives[index].write(stripe, recovered)

        self.pending_rebuild.remove(index)

    def status(self) -> dict:
        missing = self._missing_disks()
        if not missing:
            state = "healthy"
        elif len(missing) == 1:
            state = "degraded"
        else:
            state = "unavailable"

        data_per_stripe = len(self.drives) - 1
        stripe_count = (self.blocks_written + data_per_stripe - 1) // data_per_stripe
        return {
            "usable_capacity": self.capacity,
            "available": self.available,
            "recovery_state": state,
            "blocks_written": self.blocks_written,
            "parity_locations": [
                len(self.drives) - 1 - (stripe % len(self.drives))
                for stripe in range(stripe_count)
            ],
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


def create_array(drives: list[Drive]) -> Raid5:
    return Raid5(drives)


if __name__ == "__main__":
    data = [10, 20, 30, 40, 50, 60]
    rows = create_raid5(data)
    print("RAID 5 Disk Layout:")
    for number, row in enumerate(rows, start=1):
        print(f"Stripe {number}: {row}")
    failed_disk = 1
    print("\nDisk 2 failed!")
    recovered = recover_disk(rows, failed_disk)
    print("Recovered blocks:", recovered)
    print("Recovery successful:", recovered == [row[failed_disk][1] for row in rows])
