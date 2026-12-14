
# RAID 5 Simulator
# This is a simple educational simulation using integer data blocks.

def create_raid5(data, disk_count=3):
    if disk_count < 3:
        raise ValueError("RAID 5 requires at least 3 disks.")

    rows = []
    blocks_per_stripe = disk_count - 1

    for start in range(0, len(data), blocks_per_stripe):
        # Get data blocks for this stripe
        stripe_index = len(rows)
        blocks = data[start:start + blocks_per_stripe]

        # Pad the last stripe if needed
        while len(blocks) < blocks_per_stripe:
            blocks.append(0)

        # Calculate XOR parity
        parity = 0
        for block in blocks:
            parity ^= block

        # Rotate the parity position between disks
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
    recovered = []

    for row in rows:
        # XOR all surviving blocks
        value = 0

        for disk, block in enumerate(row):
            if disk != failed_disk:
                value ^= block[1]

        recovered.append(value)

    return recovered


# Test our RAID 5 simulator
if __name__ == "__main__":
    data = [10, 20, 30, 40, 50, 60]

    rows = create_raid5(data)

    print("RAID 5 Disk Layout:")

    for number, row in enumerate(rows, start=1):
        print(f"Stripe {number}: {row}")

    # Simulate failure of Disk 2 (index 1)
    failed_disk = 1

    print("\nDisk 2 failed!")

    recovered = recover_disk(rows, failed_disk)

    print("Recovered blocks:", recovered)
    print("Recovery successful:",
          recovered == [row[failed_disk][1] for row in rows])
