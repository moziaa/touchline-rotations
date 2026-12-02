import unittest
from urllib.parse import urlencode
from serve import configuration, page
from touchline import plan

class EditorTests(unittest.TestCase):
    def test_availability_and_quoted_names(self):
        config = configuration({'on_field':['1'],'segments':['3'],'minutes_per_segment':['5'], 'roster':['"Comet, Jr",1,2\nRocket,2,3']})
        result = plan(config)
        self.assertEqual(result['rounds'][0]['field'], ['Comet, Jr'])
        self.assertEqual(result['rounds'][2]['field'], ['Rocket'])
    def test_nickname_only(self):
        config = configuration({'roster':['Comet\nRocket\n']})
        self.assertEqual(config['players'], [{'name':'Comet'},{'name':'Rocket'}])
    def test_error_preserves_input_and_escapes(self):
        body = urlencode({'roster':'<script>,2,1'})
        document, invalid = page(body)
        self.assertTrue(invalid)
        self.assertIn('role="alert"', document)
        self.assertIn('&lt;script&gt;,2,1', document)
        self.assertNotIn('<script>', document)
    def test_bad_rows_and_duplicate_nicknames(self):
        for roster in ('Comet,1', 'Comet\ncomet', 'Comet,a,2', 'Comet,0,2'):
            with self.subTest(roster=roster):
                self.assertTrue(page(urlencode({'roster':roster}))[1])
    def test_form_and_result(self):
        document, invalid = page()
        self.assertFalse(invalid)
        self.assertIn('method="post"', document)
        document, invalid = page(urlencode({'roster':'Comet\nRocket','on_field':1,'segments':2,'minutes_per_segment':5}))
        self.assertFalse(invalid)
        self.assertIn('SEGMENT 2', document)
        self.assertIn('Comet', document)
        self.assertIn('Rocket', document)

if __name__ == '__main__': unittest.main()
