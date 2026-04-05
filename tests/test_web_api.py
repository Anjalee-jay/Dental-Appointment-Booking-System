import os
import unittest
from unittest.mock import patch

# Ensure settings validation passes during imports in test environment.
os.environ.setdefault("GROQ_API_KEY", "test-key")

import web_app


class WebApiTests(unittest.TestCase):
    def setUp(self):
        web_app.app.config["TESTING"] = True
        self.client = web_app.app.test_client()
        web_app._HISTORIES.clear()

    def test_index_page_loads(self):
        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Dental Assistant", response.data)

    def test_chat_requires_message(self):
        response = self.client.post("/api/chat", json={})

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.get_json()["error"], "Message is required.")

    @patch("web_app.run_turn")
    def test_chat_returns_answer(self, run_turn_mock):
        run_turn_mock.return_value = (
            "Sample dental response",
            ["updated-history"],
        )

        response = self.client.post("/api/chat", json={"message": "hello"})

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["answer"], "Sample dental response")
        run_turn_mock.assert_called_once()

        with self.client.session_transaction() as sess:
            chat_id = sess["chat_id"]
        self.assertEqual(web_app._HISTORIES[chat_id], ["updated-history"])

    @patch("web_app.run_turn")
    def test_chat_handles_backend_exception(self, run_turn_mock):
        run_turn_mock.side_effect = RuntimeError("backend failed")

        response = self.client.post("/api/chat", json={"message": "hello"})

        self.assertEqual(response.status_code, 500)
        self.assertEqual(response.get_json()["error"], "backend failed")

    def test_reset_clears_history(self):
        with self.client.session_transaction() as sess:
            sess["chat_id"] = "session-1"

        web_app._HISTORIES["session-1"] = ["anything"]

        response = self.client.post("/api/reset")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["ok"], True)
        self.assertNotIn("session-1", web_app._HISTORIES)

    def test_chat_with_whitespace_only_message(self):
        response = self.client.post("/api/chat", json={"message": "   "})

        self.assertEqual(response.status_code, 400)
        self.assertIn("required", response.get_json()["error"].lower())

    @patch("web_app.run_turn")
    def test_chat_with_long_message(self, run_turn_mock):
        run_turn_mock.return_value = ("Response", [])
        long_message = "a" * 1000

        response = self.client.post("/api/chat", json={"message": long_message})

        self.assertEqual(response.status_code, 200)
        self.assertIn("Response", response.get_json()["answer"])

    @patch("web_app.run_turn")
    def test_chat_with_empty_response(self, run_turn_mock):
        run_turn_mock.return_value = ("", [])

        response = self.client.post("/api/chat", json={"message": "hello"})

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.get_json()["answer"], "I could not generate a response."
        )

    @patch("web_app.run_turn")
    def test_chat_with_none_response(self, run_turn_mock):
        run_turn_mock.return_value = (None, [])

        response = self.client.post("/api/chat", json={"message": "hello"})

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.get_json()["answer"], "I could not generate a response."
        )

    @patch("web_app.run_turn")
    def test_multiple_sequential_messages(self, run_turn_mock):
        run_turn_mock.side_effect = [
            ("First response", ["history-1"]),
            ("Second response", ["history-1", "history-2"]),
            ("Third response", ["history-1", "history-2", "history-3"]),
        ]

        # First message
        response1 = self.client.post("/api/chat", json={"message": "first"})
        self.assertEqual(response1.status_code, 200)
        self.assertIn("First", response1.get_json()["answer"])

        # Second message should use updated history
        response2 = self.client.post("/api/chat", json={"message": "second"})
        self.assertEqual(response2.status_code, 200)
        self.assertIn("Second", response2.get_json()["answer"])

        # Third message
        response3 = self.client.post("/api/chat", json={"message": "third"})
        self.assertEqual(response3.status_code, 200)
        self.assertIn("Third", response3.get_json()["answer"])

        # Verify all calls were made with accumulated history
        self.assertEqual(run_turn_mock.call_count, 3)

    def test_reset_clears_history_but_keeps_session(self):
        with self.client.session_transaction() as sess:
            sess["chat_id"] = "test-session-123"

        web_app._HISTORIES["test-session-123"] = ["history1", "history2"]

        # Reset
        response = self.client.post("/api/reset")
        self.assertEqual(response.status_code, 200)

        # Verify history was cleared
        self.assertNotIn("test-session-123", web_app._HISTORIES)

        # Verify session ID persists (same client)
        with self.client.session_transaction() as sess:
            self.assertEqual(sess["chat_id"], "test-session-123")

    @patch("web_app.run_turn")
    def test_chat_with_special_characters(self, run_turn_mock):
        run_turn_mock.return_value = ("Response with special chars: é, ñ, 中文", [])
        special_message = "Book appointment with Dr. O'Brien @ 5:30 PM?"

        response = self.client.post("/api/chat", json={"message": special_message})

        self.assertEqual(response.status_code, 200)
        self.assertIn("special", response.get_json()["answer"])

    def test_chat_without_json_content_type(self):
        response = self.client.post("/api/chat", data="message=hello")

        # Should handle gracefully (return 400 since no JSON message key)
        self.assertIn(response.status_code, [400, 415])

    @patch("web_app.run_turn")
    def test_chat_preserves_history_across_requests(self, run_turn_mock):
        run_turn_mock.side_effect = [
            ("Response 1", ["msg1", "resp1"]),
            ("Response 2", ["msg1", "resp1", "msg2", "resp2"]),
        ]

        # First request
        self.client.post("/api/chat", json={"message": "First message"})

        # Get the session ID
        with self.client.session_transaction() as sess:
            chat_id = sess["chat_id"]

        history_after_first = web_app._HISTORIES[chat_id]

        # Second request
        self.client.post("/api/chat", json={"message": "Second message"})

        history_after_second = web_app._HISTORIES[chat_id]

        # History should grow
        self.assertLess(len(history_after_first), len(history_after_second))

    def test_reset_with_nonexistent_session(self):
        # Reset without an existing session should still work
        response = self.client.post("/api/reset")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["ok"], True)


if __name__ == "__main__":
    unittest.main()
