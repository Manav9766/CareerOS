"""Regression tests for the local static server.

Run from the repository root: python -m unittest test_serve
"""
import io
import tempfile
import unittest
from pathlib import Path

from serve import AppHandler


class AppHandlerTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        (self.root / "index.html").write_text("CareerOS", encoding="utf-8")
        (self.root / ".git").mkdir()
        (self.root / ".git" / "config").write_text("private", encoding="utf-8")
        (self.root / "assets").mkdir()

    def request(self, path):
        # Exercise the real request handler without opening a network socket.
        class Request:
            def makefile(self, *args):
                return io.BytesIO(f"GET {path} HTTP/1.0\r\n\r\n".encode("ascii"))

            def sendall(self, data):
                response.write(data)

        response = io.BytesIO()

        class QuietHandler(AppHandler):
            def log_message(self, *args):
                pass

        QuietHandler(Request(), ("127.0.0.1", 0), None, directory=str(self.root))
        return response.getvalue()

    def test_index_is_served(self):
        response = self.request("/")
        self.assertIn(b" 200 ", response.splitlines()[0])
        self.assertTrue(response.endswith(b"CareerOS"))

    def test_missing_file_is_rejected(self):
        response = self.request("/missing.txt")
        self.assertIn(b" 404 ", response.splitlines()[0])

    def test_nested_index_is_served(self):
        (self.root / "assets" / "index.htm").write_text(
            "Nested index", encoding="utf-8"
        )
        response = self.request("/assets/")
        self.assertIn(b" 200 ", response.splitlines()[0])
        self.assertTrue(response.endswith(b"Nested index"))

    def test_hidden_paths_are_rejected(self):
        for path in (
            "/.git/config",
            "/%2egit/config",
            "/%252egit/config",
            "/%5c.git%5cconfig",
        ):
            with self.subTest(path=path):
                response = self.request(path)
                self.assertIn(b" 404 ", response.splitlines()[0])
                self.assertNotIn(b"private", response)

    def test_symlink_to_hidden_file_is_rejected(self):
        link = self.root / "visible.txt"
        try:
            link.symlink_to(self.root / ".git" / "config")
        except (OSError, NotImplementedError) as error:
            self.skipTest(f"Symlinks unavailable: {error}")
        response = self.request("/visible.txt")
        self.assertIn(b" 404 ", response.splitlines()[0])
        self.assertNotIn(b"private", response)

    def test_symlink_outside_root_is_rejected(self):
        with tempfile.TemporaryDirectory() as outside:
            secret = Path(outside) / "secret.txt"
            secret.write_text("outside-secret", encoding="utf-8")
            try:
                (self.root / "external.txt").symlink_to(secret)
            except (OSError, NotImplementedError) as error:
                self.skipTest(f"Symlinks unavailable: {error}")
            response = self.request("/external.txt")
            self.assertIn(b" 404 ", response.splitlines()[0])
            self.assertNotIn(b"outside-secret", response)

    def test_implicit_index_symlink_to_hidden_file_is_rejected(self):
        try:
            (self.root / "assets" / "index.html").symlink_to(
                self.root / ".git" / "config"
            )
        except (OSError, NotImplementedError) as error:
            self.skipTest(f"Symlinks unavailable: {error}")
        response = self.request("/assets/")
        self.assertIn(b" 404 ", response.splitlines()[0])
        self.assertNotIn(b"private", response)

    def test_directory_listing_is_disabled(self):
        response = self.request("/assets/")
        self.assertIn(b" 404 ", response.splitlines()[0])


if __name__ == "__main__":
    unittest.main()
