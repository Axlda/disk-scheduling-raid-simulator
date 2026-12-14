class Drive:
    """A simulated disk that stores one integer per block."""
    """Hey Elif, I added the shared Drive class in RAID/drive.py for RAID 0, 1, and 5. Drive(capacity) 
        creates that many block slots, starting at index 0. Empty slots are None, so 0 is valid data for RAID 5.
        You can use drive.write(index, value) and drive.read(index) to access blocks. drive.fail() sets drive.failed to True,
        and reads and writes on that drive will raise a RuntimeError. For a RAID 5 degraded
        read, you can check drive.failed and reconstruct the missing block from the surviving drives."""

    def __init__(self, capacity: int):
        if capacity < 1:
            raise ValueError("Drive capacity must be at least one block.")

        self.capacity = capacity
        self.blocks: list[int | None] = [None] * capacity
        self.failed = False

    def read(self, index: int) -> int | None:
        self._check_access(index)
        return self.blocks[index]

    def write(self, index: int, value: int) -> None:
        self._check_access(index)
        self.blocks[index] = value

    def fail(self) -> None:
        self.failed = True

    def _check_access(self, index: int) -> None:
        if self.failed:
            raise RuntimeError("Cannot access a failed drive.")

        if index < 0 or index >= self.capacity:
            raise IndexError("Block index is out of range.")