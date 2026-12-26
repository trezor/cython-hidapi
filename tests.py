import os
import subprocess
import sys
import unittest

import hid


class HIDTests(unittest.TestCase):
    def test_enumerate(self):
        self.assertTrue(len(hid.enumerate()) >= 0)

    @unittest.skipUnless(hasattr(os, "fork"), "requires os.fork()")
    def test_exit_in_forked_child(self):
        # The parent fails if the child does not exit with 0
        code = "import os, sys, hid; hid.enumerate(); sys.exit(os.fork() and os.wait()[1] != 0)"
        subprocess.run([sys.executable, "-c", code], check=True)


if __name__ == "__main__":
    unittest.main()
