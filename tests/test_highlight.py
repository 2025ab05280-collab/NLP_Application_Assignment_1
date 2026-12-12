import unittest
from highlight import highlight_changes

class HighlightTests(unittest.TestCase):
    def test_replace_insert_delete_and_escape(self):
        old, new = highlight_changes('She go <home> now.', 'She goes home today.')
        self.assertIn('class="modified"', old)
        self.assertIn('class="modified"', new)
        self.assertIn('&lt;', old)
        self.assertNotIn('<home>', old)

    def test_insertion_and_deletion(self):
        old, new = highlight_changes('A cat sleeps.', 'A small cat.')
        self.assertIn('class="inserted"', new)
        self.assertIn('class="removed"', old)

if __name__ == '__main__':
    unittest.main()
