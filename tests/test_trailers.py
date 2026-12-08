"""The trailer director's plain rules (no model, no video): which moments go into which version, and that the model's answer is only ever trusted by number."""
import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'tools'))
import clip


def mom(i, a, b, text='x', score=1.0):
    return {'id': i, 'start': a, 'end': b, 'text': text, 'score': score}


MOMS = [mom(1, 0, 6, 'welcome to the step well', 1.0), mom(2, 10, 16, 'why was it built? a queen wanted it', 3.0), mom(3, 20, 28, 'seven floors and 200 statues', 2.5),
        mom(4, 30, 36, 'every statue tells a story', 1.5), mom(5, 40, 46, 'UNESCO made it a world heritage site in 2014', 2.0), mom(6, 50, 58, 'visit once and follow us', 0.5)]
TOTAL = lambda v: sum(s['end'] - s['start'] for s in v['steps'])


class Director(unittest.TestCase):
    def test_every_angle_gets_a_version_with_real_moments_in_range(self):
        vs = clip.direct_choose(MOMS, 5)
        self.assertEqual([v['name'] for v in vs], ['Mystery teaser', 'The full story', 'Emotional', 'Fast hype', 'Question hook'])
        for v in vs:
            self.assertGreaterEqual(len(v['steps']), 2, v['name'])
            for s in v['steps']: self.assertTrue(any(s['start'] == m['start'] and s['end'] == m['end'] for m in MOMS))
            self.assertEqual(len({s['start'] for s in v['steps']}), len(v['steps']), 'a moment is never used twice in one version')

    def test_the_story_is_told_in_order_and_the_question_comes_first(self):
        by = {v['name']: v for v in clip.direct_choose(MOMS, 5)}
        st = [s['start'] for s in by['The full story']['steps']]; self.assertEqual(st, sorted(st))
        self.assertIn('?', by['Question hook']['steps'][0]['text']); self.assertIn('?', by['Mystery teaser']['steps'][0]['text'])

    def test_the_model_is_trusted_by_number_only(self):
        picks = [{'title': 'T', 'hook': 'H', 'moments': [5, 3, 1]}]
        v = clip.direct_choose(MOMS, 1, picks)[0]
        self.assertEqual([s['start'] for s in v['steps']], [40, 20, 0], 'the model\'s order is kept')
        self.assertEqual((v['title'], v['hook']), ('T', 'H'))
        bad = clip.direct_choose(MOMS, 1, [{'title': 'T', 'moments': [99, 98]}])[0]
        self.assertGreaterEqual(len(bad['steps']), 2, 'unknown numbers: the rule takes over'); self.assertEqual(bad['title'], 'Mystery teaser')
        rep = clip.direct_choose(MOMS, 1, [{'moments': [2, 2, 2, 3]}])[0]
        self.assertEqual([s['start'] for s in rep['steps']], [10, 20], 'repeats are dropped')
        one = clip.direct_choose(MOMS, 1, [{'moments': [4]}])[0]
        self.assertGreaterEqual(len(one['steps']), 2, 'one moment is not a trailer: the rule takes over')

    def test_a_version_is_trimmed_to_about_its_target_length(self):
        v = clip.direct_choose(MOMS, 1, [{'moments': [1, 2, 3, 4, 5, 6]}])[0]          # teaser target 15 s
        self.assertLessEqual(TOTAL(v), 15 * 1.35 + 8)
        self.assertLess(len(v['steps']), 6)

    def test_garbage_from_the_model_never_breaks_it(self):
        for picks in (None, [], ['x', 3, None], [{'moments': 'no'}], [{'moments': [None, 'a', 2.5]}]):
            self.assertEqual(len(clip.direct_choose(MOMS, 5, picks)), 5)

    def test_count_is_limited_to_the_angles_there_are(self):
        self.assertEqual(len(clip.direct_choose(MOMS, 99)), len(clip.ANGLES)); self.assertEqual(len(clip.direct_choose(MOMS, 0)), 1)

    def test_the_title_card_is_plain_ass_with_the_right_font(self):
        import tempfile
        p = os.path.join(tempfile.mkdtemp(), 't.ass'); clip.title_ass('Seven {floors}', p)
        t = open(p, encoding='utf-8').read(); self.assertIn('Dialogue: 0,0:00:00.00,0:00:02.80,Title', t); self.assertIn('Seven floors', t); self.assertIn('Noto Sans,', t)
        clip.title_ass('પાટણની વાવ', p); self.assertIn('Noto Sans Gujarati', open(p, encoding='utf-8').read())


if __name__ == '__main__':
    unittest.main()
