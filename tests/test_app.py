import unittest
from unittest.mock import patch
import app


class CorrectionTests(unittest.TestCase):
    @patch('app.t5', return_value='She goes to college.')
    def test_api_returns_safe_highlighted_comparison(self, _):
        response = app.app.test_client().post('/correct', json={'text': 'She go to college.'})
        self.assertEqual(response.status_code, 200)
        result = response.get_json()['results'][0]
        self.assertIn('class="modified"', result['original_html'])
        self.assertIn('class="modified"', result['corrected_html'])

    def test_categories_for_model_edits(self):
        cases = [
            ('She go to college.', 'She goes to college.', 'Subject–verb agreement'),
            ('I visit yesterday.', 'I visited yesterday.', 'Verb tense'),
            ('She go yesterday.', 'She went yesterday.', 'Verb tense'),
            ('They see him.', 'They saw him.', 'Verb tense'),
            ('I saw a elephant.', 'I saw an elephant.', 'Articles'),
            ('I am interested on NLP.', 'I am interested in NLP.', 'Prepositions'),
            ('The cat is big.', 'The dog is big.', 'Unclassified'),
        ]
        for source, target, category in cases:
            with self.subTest(source=source), patch('app.t5', return_value=target):
                result = app.correct(source)
                self.assertEqual(result['errors'][0]['category'], category)
                self.assertEqual(result['error_category'], category)

    @patch('app.t5', return_value='She goes to college.')
    def test_t5_correction_has_offsets_and_suggestion(self, _):
        result = app.correct('She go to college.', 't5')
        self.assertEqual(result['corrected'], 'She goes to college.')
        self.assertEqual(result['errors'][0]['incorrect'], 'go')
        self.assertEqual(result['errors'][0]['suggestion'], 'goes')

    @patch('app.t5', return_value='This is correct.')
    def test_unchanged_sentence_has_no_errors(self, _):
        self.assertEqual(app.correct('This is correct.', 't5')['errors'], [])


if __name__ == '__main__':
    unittest.main()
