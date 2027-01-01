import os
import subprocess
import sys
import unittest

import hid

CLOSE_IN_FORKED_CHILD = """
import os, signal, sys, hid

device = hid.device()
device.open_path(os.fsencode(sys.argv[1]))
if os.fork() == 0:
    signal.alarm(10)  # close() can also hang
    device.close()
    os._exit(0)
sys.exit(os.wait()[1] != 0)
"""


def find_device():
    """Return the path of a built-in device that can be opened, or None."""
    infos = hid.enumerate()
    # hidapi opens a device exclusively, which would interrupt a security key in use
    external = (hid.HID_API_BUS_USB, hid.HID_API_BUS_BLUETOOTH)
    # macOS asks the user for permission to open a keyboard, a mouse or a touchpad
    guarded = {info["path"] for info in infos if info["usage_page"] in (0x01, 0x0D)}
    for info in infos:
        if info["path"] not in guarded and info["bus_type"] not in external:
            device = hid.device()
            try:
                device.open_path(info["path"])
            except OSError:
                continue
            device.close()
            return os.fsdecode(info["path"])


class HIDTests(unittest.TestCase):
    @unittest.skipUnless(sys.platform == "darwin", "requires macOS")
    def test_close_in_forked_child(self):
        path = find_device()
        if path is None:
            self.skipTest("requires a built-in HID device")
        subprocess.run([sys.executable, "-c", CLOSE_IN_FORKED_CHILD, path], check=True)

    def test_enumerate(self):
        self.assertTrue(len(hid.enumerate()) >= 0)


if __name__ == "__main__":
    unittest.main()
