"""Committed-range intake uses real Git objects and preserves dirty originals."""

import os
import shutil
from pathlib import Path
import subprocess
import tempfile
import time
import unittest
from unittest.mock import patch
import sys
import zlib


class ReviewSnapshotTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve() / "repository"
        self.root.mkdir()
        self.git("init", "-q")
        (self.root / "README.md").write_bytes(b"before\n")
        (self.root / "pyproject.toml").write_text('[project]\nname="fixture"\n')
        self.git("add", ".")
        self.git("commit", "-qm", "before")
        self.base = self.git("rev-parse", "HEAD").decode().strip()
        (self.root / "README.md").write_bytes(b"after\n")
        self.git("add", ".")
        self.git("commit", "-qm", "after")
        self.head = self.git("rev-parse", "HEAD").decode().strip()

    def git(self, *args):
        return subprocess.run(
            ["git", "-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid", *args],
            cwd=self.root,
            env={
                "PATH": os.environ["PATH"],
                "GIT_CONFIG_NOSYSTEM": "1",
                "GIT_CONFIG_GLOBAL": os.devnull,
            },
            capture_output=True,
            timeout=10,
            check=True,
        ).stdout

    def capture(self, **overrides):
        from crewshal.review_snapshot import read_range

        arguments = dict(
            repository=self.root,
            base=self.base,
            head=self.head,
            allowed_paths=["README.md"],
            dirty_policy="exclude",
        )
        arguments.update(overrides)
        return read_range(**arguments)

    def test_committed_bytes_and_dirty_index_survive(self):
        (self.root / "README.md").write_bytes(b"dirty staged\n")
        self.git("add", "README.md")
        (self.root / "README.md").write_bytes(b"dirty unstaged\n")
        index = (self.root / ".git/index").read_bytes()
        data = self.capture()
        self.assertEqual(data["before"]["README.md"][0], b"before\n")
        self.assertEqual(data["after"]["README.md"][0], b"after\n")
        self.assertEqual(data["changed_paths"], ["README.md"])
        self.assertEqual(
            data["diff"],
            self.git("diff", "--binary", "--no-ext-diff", "--no-textconv", self.base, self.head),
        )
        self.assertEqual((self.root / "README.md").read_bytes(), b"dirty unstaged\n")
        self.assertEqual((self.root / ".git/index").read_bytes(), index)

    def test_explicit_dirty_policy(self):
        for policy in (None, "include", "", "EXCLUDE"):
            with self.subTest(policy=policy), self.assertRaises(ValueError):
                self.capture(dirty_policy=policy)

    def test_exact_commit_ids(self):
        for revision in ("HEAD", self.base[:12], "--help", self.base + "^", "0" * 40):
            with self.subTest(revision=revision), self.assertRaises(ValueError):
                self.capture(base=revision)

    def test_scope_and_empty_change_refused(self):
        with self.assertRaises(ValueError):
            self.capture(allowed_paths=["pyproject.toml"])
        with self.assertRaises(ValueError):
            self.capture(head=self.base)

    def test_alias_and_nested_repository_refused(self):
        alias = self.root.parent / "alias"
        alias.symlink_to(self.root, target_is_directory=True)
        with self.assertRaises(ValueError):
            self.capture(repository=alias)
        nested = self.root / "nested"
        nested.mkdir()
        with self.assertRaises(ValueError):
            self.capture(repository=nested)

    def test_symlink_committed_entry_refused(self):
        (self.root / "alias").symlink_to("README.md")
        self.git("add", "alias")
        self.git("commit", "-qm", "symlink")
        with self.assertRaises(ValueError):
            self.capture(
                head=self.git("rev-parse", "HEAD").decode().strip(),
                allowed_paths=["README.md", "alias"],
            )

    def test_secret_change_refused(self):
        (self.root / ".env").write_bytes(b"synthetic-only\n")
        self.git("add", ".env")
        self.git("commit", "-qm", "excluded")
        with self.assertRaises(ValueError):
            self.capture(
                head=self.git("rev-parse", "HEAD").decode().strip(),
                allowed_paths=["README.md", ".env"],
            )

    def test_complete_diff_over_legacy_limit(self):
        (self.root / "README.md").write_text("a" * 83000 + "\n")
        self.git("add", "README.md")
        self.git("commit", "-qm", "large bounded diff")
        head = self.git("rev-parse", "HEAD").decode().strip()
        captured = self.capture(head=head)
        self.assertGreater(len(captured["diff"]), 65536)
        self.assertEqual(
            captured["diff"],
            self.git("diff", "--binary", "--no-ext-diff", "--no-textconv", self.base, head),
        )

    def test_complete_trees_include_unchanged_files(self):
        data = self.capture()
        expected = b'[project]\nname="fixture"\n'
        self.assertEqual(data["files"]["pyproject.toml"], (expected, "100644"))
        self.assertEqual(data["base_files"]["pyproject.toml"], (expected, "100644"))
        self.assertEqual(set(data["before"]), {"README.md"})

    def test_secret_variants_in_unchanged_context_are_refused(self):
        (self.root / ".env.production").write_bytes(b"synthetic-only\n")
        self.git("add", ".env.production")
        self.git("commit", "-qm", "excluded context")
        base = self.git("rev-parse", "HEAD").decode().strip()
        (self.root / "README.md").write_bytes(b"third\n")
        self.git("add", "README.md")
        self.git("commit", "-qm", "allowed change")
        with self.assertRaisesRegex(ValueError, "excluded"):
            self.capture(base=base, head=self.git("rev-parse", "HEAD").decode().strip())

    def test_changed_generated_path_is_refused(self):
        (self.root / "build").mkdir()
        (self.root / "build" / "generated.txt").write_bytes(b"generated\n")
        self.git("add", "build/generated.txt")
        self.git("commit", "-qm", "excluded generated content")
        with self.assertRaisesRegex(ValueError, "excluded"):
            self.capture(head=self.git("rev-parse", "HEAD").decode().strip(),
                         allowed_paths=["README.md", "build/generated.txt"])

    def test_source_limits_refuse_full_tree_before_capture(self):
        with patch("crewshal.review_snapshot.MAX_SOURCE_BYTES", 10):
            with self.assertRaisesRegex(ValueError, "source byte limit"):
                self.capture()
        with patch("crewshal.review_snapshot.MAX_FILE_BYTES", 4):
            with self.assertRaisesRegex(ValueError, "source byte limit"):
                self.capture()

    def test_diff_is_independent_of_local_display_configuration(self):
        initial = self.capture()["diff"]
        for key, value in (
            ("diff.noprefix", "true"),
            ("diff.mnemonicPrefix", "true"),
            ("diff.context", "0"),
            ("color.ui", "always"),
        ):
            self.git("config", key, value)
        self.assertEqual(self.capture()["diff"], initial)

    def fake_git(self, body):
        directory = Path(tempfile.mkdtemp(dir=self.root.parent))
        executable = directory / "git"
        executable.write_text(f"#!{sys.executable}\n" + body)
        executable.chmod(0o700)
        return patch.dict(os.environ, {"PATH": str(directory) + os.pathsep + os.environ["PATH"]})

    def test_metadata_capture_overflow_is_refused(self):
        with self.fake_git("import sys\nsys.stderr.buffer.write(b'x' * 131072)\n"):
            with self.assertRaisesRegex(ValueError, "capture byte limit"):
                self.capture()

    def test_git_timeout_is_finite(self):
        start = time.monotonic()
        with self.fake_git("import time\ntime.sleep(10)\n"):
            with patch("crewshal.review_snapshot.GIT_TIMEOUT_SECONDS", 0.1):
                with self.assertRaisesRegex(ValueError, "deadline exceeded"):
                    self.capture()
        self.assertLess(time.monotonic() - start, 3)

    def test_mutated_git_object_is_refused(self):
        oid = self.git("rev-parse", self.head + ":README.md").decode().strip()
        target = self.root / ".git" / "objects" / oid[:2] / oid[2:]
        target.chmod(0o600)
        target.write_bytes(zlib.compress(b"blob 6\x00other\n"))
        with self.assertRaisesRegex(ValueError, "Git blob changed"):
            self.capture()

    def test_replaced_git_directory_invalidates_capture(self):
        from crewshal import review_snapshot

        original = review_snapshot._read_blob
        replaced = False

        def replace_after_read(*args):
            nonlocal replaced
            data = original(*args)
            if not replaced:
                replaced = True
                backup = self.root.parent / "old-git"
                (self.root / ".git").rename(backup)
                shutil.copytree(backup, self.root / ".git")
            return data

        with patch.object(review_snapshot, "_read_blob", side_effect=replace_after_read):
            with self.assertRaisesRegex(ValueError, "repository identity changed"):
                self.capture()


if __name__ == "__main__":
    unittest.main()
