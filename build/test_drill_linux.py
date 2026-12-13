"""
TEST · LINUX DRILL GUARDS
Unit tests for drill_linux.code_faults, the A8 host-directory guard.

  · shell     the argument after -s or --shell of useradd and usermod is only
              written into /etc/passwd, so a path under /usr there passes
  · refused   every other argument under /usr still fails, so a card can never
              print or link the host's /usr
  · ansi      the box's output loses colour codes and pacman's cursor hide and
              show codes, so a pty run can match a lesson's output

Run: python3 build/test_drill_linux.py (stdlib unittest; no box needed).
"""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import drill_linux  # noqa: E402


class ShellArgument(unittest.TestCase):
    def assertPasses(self, code: str) -> None:
        self.assertEqual(drill_linux.code_faults(code), [], code)

    def assertRefused(self, code: str) -> None:
        self.assertTrue(any("(A8)" in m for m in drill_linux.code_faults(code)), code)

    def test_useradd_shell_passes(self):
        self.assertPasses("useradd -M -s /usr/bin/nologin smb1")
        self.assertPasses("useradd --shell /usr/bin/nologin smb1")
        self.assertPasses("useradd --shell=/usr/bin/nologin smb1")
        self.assertPasses("sudo useradd -r -s /usr/bin/nologin svc")

    def test_usermod_shell_passes(self):
        self.assertPasses("usermod -s /usr/bin/nologin lin")
        self.assertPasses("usermod --shell /usr/bin/bash lin")

    def test_host_paths_still_refused(self):
        self.assertRefused("ls /usr")
        self.assertRefused("cat /usr/lib/os-release")
        self.assertRefused("ln -s /usr/lib/os-release x")

    def test_exemption_is_only_for_the_shell_argument(self):
        # -s means something else to other commands, and only the one argument
        # after it is exempt.
        self.assertRefused("ls -s /usr")
        self.assertRefused("useradd -s /usr/bin/nologin -d /usr/x smb1")
        self.assertRefused("useradd -M -s /usr/bin/nologin smb1; cat /usr/lib/os-release")
        self.assertRefused("chsh -s /usr/bin/nologin lin")


class AnsiStrip(unittest.TestCase):
    def test_pacman_cursor_codes_stripped(self):
        # pacman -Q on the pty, as W5 recorded it for r10.
        raw = "\x1b[?25lhello 1.0-1\nlibdemo 2.1-3\n\x1b[?25h"
        self.assertEqual(drill_linux.ANSI.sub("", raw), "hello 1.0-1\nlibdemo 2.1-3\n")

    def test_colour_still_stripped_and_text_kept(self):
        self.assertEqual(drill_linux.ANSI.sub("", "\x1b[01;34mdir\x1b[0m [?25l"), "dir [?25l")


if __name__ == "__main__":
    unittest.main(verbosity=2)
