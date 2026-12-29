"""The optional Symposium Chat block names the seat and carries the run id."""
import importlib.util
from pathlib import Path
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("wake_engine_chat", ROOT / "channels" / "wake_engine.py")
engine = importlib.util.module_from_spec(spec)
spec.loader.exec_module(engine)


class SymposiumChatBlock(unittest.TestCase):
    def test_block_names_seat_and_source_and_posts_via_helper(self):
        with tempfile.TemporaryDirectory() as td:
            helper = Path(td) / "post_to_chat.py"
            helper.write_text("# helper fixture\n")
            block = engine.symposium_chat_block(amigo="desi", helper=helper, run_id="20261229T150000Z-abcd1234")
        self.assertIn("--seat desi", block)
        self.assertIn("--source goose-wake:20261229T150000Z-abcd1234", block)
        self.assertIn(str(helper), block)
        self.assertIn("Never include secrets", block)
        self.assertIn("optional", block.lower())
        self.assertNotIn("--seat tarik", block)

    def test_absent_helper_is_silent(self):
        self.assertEqual(engine.symposium_chat_block(helper="/nonexistent/post_to_chat.py"), "")

    def test_orientation_calls_block_with_run_id(self):
        source = (ROOT / "channels" / "wake_engine.py").read_text(encoding="utf-8")
        self.assertIn("chat = symposium_chat_block(run_id=run_id)", source)
        self.assertIn("orient = orientation(repo, state_dir, run_id=run_id)", source)


if __name__ == "__main__":
    unittest.main()
