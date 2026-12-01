"""Unit tests for Thambi Bot (rule_based_chatbot/chatbot.py)."""

from datetime import datetime
import os
import tempfile
import unittest
from unittest.mock import patch

import chatbot


def make_state(name=None):
    """Create a fresh session state dictionary for tests."""
    return {
        "name": name,
        "messages": 0,
        "unknown": 0,
        "start": datetime.now(),
        "history": [],
    }


class TestSanitize(unittest.TestCase):
    """Tests for sanitize()."""

    def test_lowercase_trim_and_punctuation(self):
        self.assertEqual(chatbot.sanitize("HELLO!!"), "hello")
        self.assertEqual(chatbot.sanitize("  Hello  "), "hello")
        self.assertEqual(chatbot.sanitize("hello"), "hello")
        self.assertEqual(chatbot.sanitize("  How   are   you ?!."), "how are you")

    def test_preserves_internal_operators_and_decimals(self):
        self.assertEqual(chatbot.sanitize("Calculate  12.5 * 4!"), "calculate 12.5 * 4")

    def test_empty_and_punctuation_only(self):
        self.assertEqual(chatbot.sanitize(""), "")
        self.assertEqual(chatbot.sanitize("   ?!.  "), "")


class TestExitAndMoodAndFuzzy(unittest.TestCase):
    """Tests for is_exit(), detect_mood(), and fuzzy_match()."""

    def test_exit_commands(self):
        for cmd in ("exit", "quit", "bye", "goodbye", "poitu varen"):
            self.assertTrue(chatbot.is_exit(cmd))
        self.assertFalse(chatbot.is_exit("hello"))

    def test_mood_detection(self):
        self.assertEqual(chatbot.detect_mood("i am very happy today"), "happy")
        self.assertEqual(chatbot.detect_mood("nalla irukku"), "happy")
        self.assertEqual(chatbot.detect_mood("super"), "happy")
        self.assertEqual(chatbot.detect_mood("i am sad"), "sad")
        self.assertEqual(chatbot.detect_mood("romba kashtam and stress"), "sad")
        self.assertIsNone(chatbot.detect_mood("what is the time"))

    def test_fuzzy_match(self):
        keys = chatbot.RESPONSES.keys()
        self.assertEqual(chatbot.fuzzy_match("helo", keys), "hello")
        self.assertEqual(chatbot.fuzzy_match("how r u", keys), "how are you")
        self.assertEqual(chatbot.fuzzy_match("whats ur name", keys), "what is your name")
        self.assertIsNone(chatbot.fuzzy_match("random xyz", keys))


class TestSafeCalculate(unittest.TestCase):
    """Tests for safe_calculate()."""

    def test_basic_operations(self):
        self.assertIn("= 8", chatbot.safe_calculate("calculate 5 + 3"))
        self.assertIn("= 6", chatbot.safe_calculate("calculate 10 - 4"))
        self.assertIn("= 48", chatbot.safe_calculate("calculate 12 * 4"))
        self.assertIn("= 2.5", chatbot.safe_calculate("calculate 5 / 2"))
        self.assertIn("= -2", chatbot.safe_calculate("calculate -5 + 3"))

    def test_division_by_zero_and_invalid_syntax(self):
        self.assertIn("Zero", chatbot.safe_calculate("calculate 10 / 0"))
        self.assertIn("Format", chatbot.safe_calculate("calculate __import__('os')"))
        self.assertIn("Format", chatbot.safe_calculate("calculate 5 ^ 2"))


class TestGetResponseAndLog(unittest.TestCase):
    """Tests for get_response() pipeline, state updates, and save_log()."""

    def test_mandatory_knowledge_base_intents(self):
        required_intents = [
            "hello",
            "hi",
            "vanakkam",
            "how are you",
            "what is your name",
            "what can you do",
            "who made you",
            "thanks",
            "help",
            "joke",
            "motivate me",
            "tell me a fact",
        ]
        for intent in required_intents:
            self.assertIn(intent, chatbot.RESPONSES)
            reply = chatbot.get_response(intent, make_state())
            self.assertTrue(len(reply) > 0)

    def test_empty_input_and_exit_order(self):
        state = make_state("Arun")
        empty_reply = chatbot.get_response("", state)
        self.assertIn("onnume type pannala", empty_reply)

        bye_reply = chatbot.get_response("bye", state)
        self.assertIn("Poitu varen Arun", bye_reply)

    def test_name_memory_and_greeting_personalization(self):
        state = make_state()
        reply = chatbot.get_response("my name is priya", state)
        self.assertEqual(state["name"], "Priya")
        self.assertIn("Priya", reply)

        greet = chatbot.get_response("hello", state)
        self.assertIn("Vanakkam Priya!", greet)

        reply2 = chatbot.get_response("en peru karthik", state)
        self.assertEqual(state["name"], "Karthik")
        self.assertIn("Karthik", reply2)

    def test_fuzzy_match_response_note(self):
        state = make_state("Arun")
        reply = chatbot.get_response("helo", state)
        self.assertIn("(Did you mean 'hello'?)", reply)
        self.assertIn("Vanakkam Arun!", reply)

    def test_special_commands_and_easter_eggs(self):
        state = make_state("Arun")
        state["messages"] = 4
        state["unknown"] = 1
        self.assertIn("time", chatbot.get_response("time", state).lower())
        self.assertIn("date", chatbot.get_response("date", state).lower())
        stats_reply = chatbot.get_response("stats", state)
        self.assertIn("Messages sent: 4", stats_reply)
        self.assertIn("Unknown questions: 1", stats_reply)
        self.assertIn("48", chatbot.get_response("calculate 12 * 4", state))
        self.assertEqual(chatbot.get_response("play game", state), chatbot.ACTION_GUESS_GAME)
        self.assertEqual(
            chatbot.get_response("rock paper scissors", state), chatbot.ACTION_RPS_GAME
        )
        self.assertIn("HAL 9000", chatbot.get_response("open the pod bay doors", state))

    def test_fallback_increments_unknown(self):
        state = make_state()
        reply = chatbot.get_response("random xyz", state)
        self.assertEqual(reply, chatbot.DEFAULT_FALLBACK)
        self.assertEqual(state["unknown"], 1)

    def test_keyword_match_and_mood_responses(self):
        state = make_state("Arun")
        self.assertIn("santhosham", chatbot.get_response("feeling great today", state))
        self.assertIn("kavalai padadhinga", chatbot.get_response("i am sad", state))
        self.assertIn("time", chatbot.get_response("please tell me the time", state).lower())
        self.assertEqual(
            chatbot.get_response("can you share a joke with me", state) in chatbot.JOKES,
            True,
        )

    def test_mini_games_with_mocked_io(self):
        with patch("chatbot.random.randint", return_value=7), patch(
            "builtins.input", side_effect=["3", "9", "7"]
        ):
            summary = chatbot.play_guessing_game()
            self.assertIn("Won guessing game in 3 attempts", summary)

        with patch("chatbot.random.choice", return_value="scissors"), patch(
            "builtins.input", side_effect=["rock", "quit"]
        ):
            summary = chatbot.play_rps()
            self.assertIn("W:1 L:0 D:0", summary)

    def test_save_log(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            log_path = os.path.join(tmpdir, "chat_log.txt")
            chatbot.save_log(["[2026-12-01 19:50:00] Arun: hello"], filepath=log_path)
            self.assertTrue(os.path.exists(log_path))
            with open(log_path, "r", encoding="utf-8") as f:
                content = f.read()
            self.assertIn("Thambi Bot Chat Log", content)
            self.assertIn("Arun: hello", content)


if __name__ == "__main__":
    unittest.main()
