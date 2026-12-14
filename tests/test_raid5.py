
"""Tests for RAID 5 and RAID comparison charts."""

import unittest

from RAID.drive import Drive
from RAID.raid5 import create_array, create_raid5, recover_disk
from RAID.plots import plot_comparison
from RAID.raid0 import create_array as create_raid0
from RAID.raid1 import create_array as create_raid1


class Raid5Tests(unittest.TestCase):

    def make_array(self, count=3, capacity=3):
        return create_array([Drive(capacity) for _ in range(count)])

    def test_write_read_and_parity(self):
        raid = self.make_array()
        raid.write([10, 20, 30, 40, 50, 60])

        self.assertEqual(
            [raid.read(i) for i in range(6)],
            [10, 20, 30, 40, 50, 60]
        )

        self.assertEqual(
            [disk.blocks for disk in raid.drives],
            [[10, 30, 14], [20, 54, 50], [30, 40, 60]]
        )

        self.assertEqual(
            raid.status()["parity_locations"],
            [2, 1, 0]
        )

    def test_append_and_partial_stripe(self):
        raid = self.make_array()
        raid.write([10])
        raid.write([20, 30])

        self.assertEqual(
            [raid.read(i) for i in range(3)],
            [10, 20, 30]
        )
        self.assertIsNone(raid.read(3))
        self.assertEqual(raid.drives[2].blocks[0], 30)
        self.assertEqual(raid.drives[1].blocks[1], 30)

    def test_degraded_read_from_failed_data_disk(self):
        raid = self.make_array()
        raid.write([10, 20, 30, 40, 50, 60])
        raid.fail(1)

        self.assertEqual(
            [raid.read(i) for i in range(6)],
            [10, 20, 30, 40, 50, 60]
        )
        self.assertTrue(raid.available)
        self.assertEqual(
            raid.status()["recovery_state"],
            "degraded"
        )

    def test_degraded_read_with_failed_parity_disk(self):
        raid = self.make_array()
        raid.write([10, 20, 30, 40, 50, 60])
        raid.fail(2)

        self.assertEqual(
            [raid.read(i) for i in range(6)],
            [10, 20, 30, 40, 50, 60]
        )

    def test_replace_and_rebuild_data_disk(self):
        raid = self.make_array()
        raid.write([10, 20, 30, 40, 50, 60])
        raid.fail(1)

        replacement = Drive(3)
        raid.replace(1, replacement)

        self.assertEqual(
            raid.status()["recovery_state"],
            "degraded"
        )
        self.assertTrue(
            raid.status()["drives"][1]["needs_rebuild"]
        )
        self.assertEqual(raid.read(1), 20)

        raid.rebuild(1)

        self.assertEqual(
            replacement.blocks,
            [20, 54, 50]
        )
        self.assertEqual(
            raid.status()["recovery_state"],
            "healthy"
        )
        self.assertEqual(
            [raid.read(i) for i in range(6)],
            [10, 20, 30, 40, 50, 60]
        )

    def test_replace_and_rebuild_parity_disk(self):
        raid = self.make_array()
        raid.write([10, 20, 30, 40, 50, 60])
        raid.fail(2)

        replacement = Drive(3)
        raid.replace(2, replacement)
        raid.rebuild(2)

        self.assertEqual(
            replacement.blocks,
            [30, 40, 60]
        )
        self.assertEqual(
            raid.status()["recovery_state"],
            "healthy"
        )

    def test_rebuild_partial_stripe_keeps_none(self):
        raid = self.make_array()
        raid.write([10])
        raid.fail(1)

        replacement = Drive(3)
        raid.replace(1, replacement)
        raid.rebuild(1)

        self.assertIsNone(replacement.blocks[0])
        self.assertEqual(raid.read(0), 10)

    def test_two_drive_failures_are_unrecoverable(self):
        raid = self.make_array()
        raid.write([10, 20])
        raid.fail(0)
        raid.fail(1)

        self.assertFalse(raid.available)
        self.assertEqual(
            raid.status()["recovery_state"],
            "unavailable"
        )

        with self.assertRaises(RuntimeError):
            raid.read(0)

    def test_capacity_and_input_validation(self):
        raid = self.make_array()

        self.assertEqual(raid.capacity, 6)

        with self.assertRaises(ValueError):
            raid.write([1] * 7)

        with self.assertRaises(ValueError):
            raid.write([-1])

        with self.assertRaises(IndexError):
            raid.read(6)

        with self.assertRaises(ValueError):
            self.make_array(count=2)

        self.assertEqual(raid.blocks_written, 0)

    def test_replacement_validation(self):
        raid = self.make_array()
        raid.write([10])

        with self.assertRaises(ValueError):
            raid.replace(1, Drive(3))

        raid.fail(1)

        with self.assertRaises(ValueError):
            raid.replace(1, Drive(2))

        full = Drive(3)
        full.write(0, 123)

        with self.assertRaises(ValueError):
            raid.replace(1, full)

    def test_four_disks(self):
        raid = self.make_array(count=4, capacity=3)
        raid.write([10, 20, 30, 40, 50, 60, 70])
        raid.fail(2)

        self.assertEqual(
            [raid.read(i) for i in range(7)],
            [10, 20, 30, 40, 50, 60, 70]
        )

        replacement = Drive(3)
        raid.replace(2, replacement)
        raid.rebuild(2)

        self.assertEqual(
            [raid.read(i) for i in range(7)],
            [10, 20, 30, 40, 50, 60, 70]
        )

    def test_old_demo_functions_still_work(self):
        rows = create_raid5([10, 20, 30, 40, 50, 60])
        self.assertEqual(
            recover_disk(rows, 1),
            [20, 54, 50]
        )

    def test_comparison_plot(self):
        raid0 = create_raid0([Drive(3), Drive(3)])
        raid1 = create_raid1([Drive(3), Drive(3)])
        raid5 = self.make_array()

        raid0.fail(0)

        fig = plot_comparison({
            "RAID 0": raid0,
            "RAID 1": raid1,
            "RAID 5": raid5
        })

        self.assertEqual(len(fig.axes), 2)
        self.assertEqual(len(fig.axes[0].patches), 3)

        from matplotlib import pyplot as plt
        plt.close(fig)


if __name__ == "__main__":
    unittest.main()
