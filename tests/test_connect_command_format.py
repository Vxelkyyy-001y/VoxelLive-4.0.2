import pathlib
import sys
import tempfile
import unittest

PYTHON_DIR = pathlib.Path(__file__).resolve().parents[1] / "app" / "src" / "main" / "python"
if str(PYTHON_DIR) not in sys.path:
    sys.path.insert(0, str(PYTHON_DIR))

import local_launcher


class MinecraftConnectCommandFormatTests(unittest.TestCase):
    def test_updates_host_and_port_and_preserves_ws_scheme(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            web = pathlib.Path(temp_dir) / "web"
            web.mkdir()
            (web / "index.html").write_text('<code>/connect ws://localhost:6464</code>', encoding="utf-8")
            (web / "app.js").write_text('const command = "/connect ws://192.168.1.5:6464";\nconst socket = new WebSocket("ws://127.0.0.1:8766/ws");', encoding="utf-8")
            self.assertEqual(local_launcher._patch_minecraft_connect_commands(temp_dir, "192.168.1.9", 49231), 2)
            html = (web / "index.html").read_text(encoding="utf-8")
            script = (web / "app.js").read_text(encoding="utf-8")
            self.assertIn("/connect ws://192.168.1.9:49231", html)
            self.assertIn("/connect ws://192.168.1.9:49231", script)
            self.assertIn('new WebSocket("ws://127.0.0.1:8766/ws")', script)

    def test_plain_commands_remain_plain(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            web = pathlib.Path(temp_dir) / "web"
            web.mkdir()
            (web / "index.html").write_text('<code>/connect localhost:6464</code>', encoding="utf-8")
            local_launcher._patch_minecraft_connect_commands(temp_dir, "localhost", 49231)
            self.assertIn("/connect localhost:49231", (web / "index.html").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
