import unittest

from RAID.drive import Drive
from RAID.raid0 import create_array as create_raid0
from RAID.raid1 import create_array as create_raid1


class DriveTests(unittest.TestCase):

    def test_read_write(self):
        # check that the drive stores and returns data correctly
        drive = Drive(4)
        drive.write(0, 25)

        self.assertEqual(drive.read(0), 25)

    def test_failed_drive(self):
        # check that a failed drive rejects reads and writes
        drive = Drive(4)
        drive.fail()

        with self.assertRaises(RuntimeError):
            drive.read(0)

        with self.assertRaises(RuntimeError):
            drive.write(0, 25)

    def test_invalid_index(self):
        # check that invalid block indexes are rejected
        drive = Drive(4)

        with self.assertRaises(IndexError):
            drive.read(4)

        with self.assertRaises(IndexError):
            drive.write(-1, 10)


class Raid0Tests(unittest.TestCase):

    def test_striping(self):
        # check that data is distributed across drives
        drives = [Drive(2), Drive(2)]
        array = create_raid0(drives)

        array.write([10, 20, 30, 40])

        self.assertEqual(drives[0].blocks, [10, 30])
        self.assertEqual(drives[1].blocks, [20, 40])

    def test_read_order(self):
        # check that reading returns the original data order
        array = create_raid0([Drive(2), Drive(2)])

        array.write([10, 20, 30, 40])

        result = [array.read(i) for i in range(4)]

        self.assertEqual(result, [10, 20, 30, 40])

    def test_disk_failure(self):
        # check that one failed disk makes raid 0 unavailable
        array = create_raid0([Drive(2), Drive(2)])
        array.write([10, 20])

        array.fail(0)

        self.assertFalse(array.status()["available"])

        with self.assertRaises(RuntimeError):
            array.read(0)

        with self.assertRaises(RuntimeError):
            array.write([30])

    def test_capacity_exceeded(self):
        # check that writing beyond capacity is rejected
        array = create_raid0([Drive(2), Drive(2)])

        with self.assertRaises(ValueError):
            array.write([10, 20, 30, 40, 50])

    def test_invalid_disk_index(self):
        # check that an invalid disk cannot be failed
        array = create_raid0([Drive(2), Drive(2)])

        with self.assertRaises(IndexError):
            array.fail(5)


class Raid1Tests(unittest.TestCase):

    def test_mirroring(self):
        # check that both drives contain identical data
        drives = [Drive(3), Drive(3)]
        array = create_raid1(drives)

        array.write([10, 20, 30])

        self.assertEqual(drives[0].blocks, [10, 20, 30])
        self.assertEqual(drives[1].blocks, [10, 20, 30])

    def test_degraded_read(self):
        # check that data remains readable after one failure
        array = create_raid1([Drive(3), Drive(3)])
        array.write([10, 20, 30])

        array.fail(0)

        self.assertTrue(array.status()["available"])
        self.assertEqual(array.status()["recovery_state"], "degraded")
        self.assertEqual(array.read(1), 20)

    def test_replacement(self):
        # check that the replacement waits for rebuilding
        array = create_raid1([Drive(3), Drive(3)])
        array.write([10, 20])

        array.fail(0)
        replacement = Drive(3)
        array.replace(0, replacement)

        self.assertTrue(array.status()["drives"][0]["needs_rebuild"])
        self.assertEqual(replacement.blocks, [None, None, None])

    def test_rebuild(self):
        # check that rebuilding restores all data
        array = create_raid1([Drive(4), Drive(4)])
        array.write([10, 20, 30])

        array.fail(0)
        replacement = Drive(4)
        array.replace(0, replacement)

        array.write([40])
        array.rebuild(0)

        self.assertEqual(replacement.blocks, [10, 20, 30, 40])
        self.assertEqual(array.status()["recovery_state"], "healthy")

        # check that the rebuilt drive works independently
        array.fail(1)
        self.assertEqual(array.read(3), 40)

    def test_all_disks_failed(self):
        # check that losing all mirrors makes data unavailable
        array = create_raid1([Drive(3), Drive(3)])
        array.write([10, 20])

        array.fail(0)
        array.fail(1)

        self.assertFalse(array.status()["available"])

        with self.assertRaises(RuntimeError):
            array.read(0)

    def test_capacity_exceeded(self):
        # check that mirrored data respects drive capacity
        array = create_raid1([Drive(2), Drive(2)])

        with self.assertRaises(ValueError):
            array.write([10, 20, 30])


if __name__ == "__main__":
    unittest.main()