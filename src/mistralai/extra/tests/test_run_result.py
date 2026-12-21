"""Tests for rebuilding a message from the streamed events in ``extra.run.result``."""

import unittest

from mistralai.client.models import TextChunk, ToolReferenceChunk
from mistralai.extra.run.result import reconstitute_message_content


class TestReconstituteMessageContent(unittest.TestCase):
    def test_merges_consecutive_text_chunks(self):
        content = reconstitute_message_content(
            [TextChunk(text="Hello "), TextChunk(text="world")]
        )
        assert isinstance(content, list)
        self.assertEqual(
            [c.text for c in content if isinstance(c, TextChunk)], ["Hello world"]
        )

    def test_leaves_streamed_chunks_unchanged(self):
        # client-python#666: the events already given to the caller must not
        # change when the message is rebuilt from them.
        first, second = TextChunk(text="Hello "), TextChunk(text="world")
        reference = ToolReferenceChunk(tool="web_search", title="doc")
        third, fourth = TextChunk(text="See "), TextChunk(text="above")

        content = reconstitute_message_content(
            [first, second, reference, third, fourth]
        )

        self.assertEqual(
            [first.text, second.text, third.text, fourth.text],
            ["Hello ", "world", "See ", "above"],
        )
        assert isinstance(content, list)
        self.assertEqual(
            [c.text for c in content if isinstance(c, TextChunk)],
            ["Hello world", "See above"],
        )
        self.assertIsNot(content[0], first)

    def test_joins_plain_strings(self):
        self.assertEqual(
            reconstitute_message_content(["Hello ", "world"]), "Hello world"
        )


if __name__ == "__main__":
    unittest.main()
