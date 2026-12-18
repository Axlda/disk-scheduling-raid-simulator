import matplotlib.pyplot as plt

from RAID import raid0, raid1, raid5
from RAID.drive import Drive


class CountingDrive(Drive):
    def __init__(self, capacity):
        super().__init__(capacity)

        # count successful read and write operations
        self.reads = 0
        self.writes = 0

    def read(self, index):
        value = super().read(index)
        self.reads += 1
        return value

    def write(self, index, value):
        super().write(index, value)
        self.writes += 1


def measure(level, data):
    # give each level a fresh set of identical drives
    drives = [CountingDrive(4) for _ in range(3)]

    # create the raid array
    array = level.create_array(drives)

    # write the same data for every raid level
    array.write(data)

    # calculate the operations required to store the data
    reads = sum(d.reads for d in drives)
    writes = sum(d.writes for d in drives)

    # verify the stored data after recording the counters
    if [array.read(i) for i in range(len(data))] != data:
        raise ValueError("The stored data does not match the input.")

    return reads, writes


if __name__ == "__main__":
    # use the same workload for every raid level
    data = [10, 20, 30, 40]

    levels = {
        "RAID 0": raid0,
        "RAID 1": raid1,
        "RAID 5": raid5
    }

    reads = []
    writes = []

    # measure each raid level
    for name, level in levels.items():
        r, w = measure(level, data)

        reads.append(r)
        writes.append(w)

        print(f"{name}: {r} reads, {w} writes, {r + w} total")

    # create the comparison chart
    fig, ax = plt.subplots(figsize=(7, 4))

    names = list(levels)

    ax.bar(names, writes, label="Writes")
    ax.bar(names, reads, bottom=writes, label="Reads")

    ax.set_title("Drive operations to store four blocks on three drives")
    ax.set_ylabel("Number of drive operations")
    ax.legend()

    fig.tight_layout()

    # save the chart for the final report
    fig.savefig("raid_performance.png", dpi=200)