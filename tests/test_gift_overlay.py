import unittest
from types import SimpleNamespace

try:
    from app.src.main.python import gift_overlay
except ImportError:
    import gift_overlay


class GiftOverlayConfigTests(unittest.TestCase):
    def test_amount_and_sender_are_one_setting(self):
        cfg = gift_overlay.normalise_config({
            "rules": {"rose": {
                "gift_name": "Rose", "show_gift_information": True,
                "sender_field": "display_name", "custom_text": "PUNCH II!"
            }}
        })
        rule = cfg["rules"]["rose"]
        self.assertTrue(rule["show_gift_information"])
        self.assertEqual(rule["sender_field"], "display_name")
        self.assertEqual(rule["custom_text"], "PUNCH II!")
        self.assertNotIn("show_gift_amount", rule)
        self.assertNotIn("show_sender", rule)

    def test_private_or_non_https_worker_url_is_rejected(self):
        with self.assertRaises(ValueError):
            gift_overlay.normalise_config({"worker_url": "http://localhost:8787"})

    def test_rule_matches_gift_id_before_name(self):
        rules = {
            "7": {"gift_id": "7", "gift_name": "Rose"},
            "name:rose": {"gift_name": "Rose", "custom_text": "by name"},
        }
        # Match the numeric TikTok Gift ID before falling back to the name.
        found = gift_overlay.GiftOverlayManager._rule_for({"rules": rules}, "7", "Rose")
        self.assertEqual(found["gift_id"], "7")

    def test_event_extraction_uses_repeat_count_and_sender_fields(self):
        event = SimpleNamespace(
            gift=SimpleNamespace(id=7, name="Rose", streakable=False),
            repeat_count=79,
            user=SimpleNamespace(unique_id="vxelkyyy", nickname="Vxelzz"),
        )
        manager = gift_overlay.GiftOverlayManager()
        gid, name, gift = manager._gift_identity(event)
        handle, display = manager._sender(event)
        self.assertEqual((gid, name), ("7", "Rose"))
        self.assertEqual(manager._amount(event), 79)
        self.assertEqual((handle, display), ("vxelkyyy", "Vxelzz"))


if __name__ == "__main__":
    unittest.main()
