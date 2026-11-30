import copy
import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from database import load
from validate_assessments import validate, validate_review

class AssessmentIntegrity(unittest.TestCase):
    def setUp(self):
        self.before = load()
        self.after = copy.deepcopy(self.before)
        self.current = self.after['collections']['assessments']['current']

    def test_technical_forecast_cannot_be_presented_as_latest_assessment(self):
        history = self.after['collections']['nominations']['republican_2028']['tracking']['history']
        self.current['nomination']['snapshot_id'] = next(row['id'] for row in reversed(history) if row.get('type') == 'workflow_migration')
        with self.assertRaisesRegex(ValueError, 'substantive'):
            validate(self.after)

    def test_broken_evidence_is_rejected(self):
        self.current['administration']['contests'][0]['event_ids'] = ['invented-episode']
        with self.assertRaisesRegex(ValueError, 'evidence reference'):
            validate(self.after)

    def test_candidate_summary_rejects_model_audit_leakage(self):
        row=self.current['nomination']['candidates'][0]
        original=row['path']
        for text in ['Remove the inherited 1–3 ceiling.', 'Reduce the automatic national floor.',
                     'See comparison_review for the numerical_alternative.']:
            with self.subTest(text=text):
                row['path']=text
                with self.assertRaisesRegex(ValueError,'real-world prospects'):
                    validate(self.after)
        row['path']=original
        self.current['nomination']['summary']='The weekly review revises candidate conversion assumptions. This is a model correction.'
        with self.assertRaisesRegex(ValueError,'real-world prospects'):
            validate(self.after)

    def test_real_policy_language_is_not_confused_with_forecast_audits(self):
        self.current['nomination']['candidates'][0]['path']='The candidate could support a price ceiling and seek a floor vote on the bill.'
        validate(self.after)

    def test_daily_review_cannot_skip_the_product_assessment(self):
        with self.assertRaisesRegex(ValueError, 'explicitly reassess'):
            validate_review(self.before, self.after, 'Daily')

    def test_authority_and_leverage_cannot_be_collapsed(self):
        self.current['administration']['contests'][0]['authority'] = ''
        with self.assertRaisesRegex(ValueError, 'authority'):
            validate(self.after)

    def test_assessment_cannot_add_an_outside_candidate(self):
        self.current['nomination']['candidates'].append({'candidate_id': 'outside'})
        with self.assertRaisesRegex(ValueError, 'roster'):
            validate(self.after)

    def test_missing_issue_policy_is_rejected(self):
        del self.after['collections']['assessments']['issues']['AI']
        with self.assertRaisesRegex(ValueError, 'Every issue'):
            validate(self.after)

    def test_role_scenario_cannot_exceed_explained_scale(self):
        self.current['power_shifts'][0]['after'] = 100
        with self.assertRaisesRegex(ValueError, 'role leverage'):
            validate(self.after)

    def test_weekly_cannot_reuse_the_daily_review_stamp(self):
        with self.assertRaisesRegex(ValueError, 'explicitly reassess'):
            validate_review(self.before, self.after, 'Weekly')

    def test_new_review_stamp_alone_does_not_establish_a_current_assessment(self):
        self.current['review'].update(run_id='audit-fixture', type='daily_review')
        self.after['collections']['runs']['audit-fixture'] = {}
        with self.assertRaisesRegex(ValueError, 'reality-first'):
            validate_review(self.before, self.after, 'Daily')

    def test_weekly_hold_still_requires_a_competing_interpretation(self):
        self.current['review'].update(run_id='weekly-audit-fixture', type='weekly_review')
        self.after['collections']['runs']['weekly-audit-fixture'] = {'assessment_audit': {
            'major_developments': [], 'dated_assumptions': [], 'challenges': [],
            'summary_changed': False, 'summary_reason': 'A justified hold.',
            'issue_coverage': {code: {'status': 'carried', 'reason': 'Prior evidence retained; no new verification in this fixture.'} for code in self.after['collections']['issues']}
        }}
        with self.assertRaisesRegex(ValueError, 'competing interpretation'):
            validate_review(self.before, self.after, 'Weekly')
        self.after['collections']['runs']['weekly-audit-fixture']['assessment_audit']['challenges'] = [{
            'alternative': 'An alternative causal explanation.', 'finding': 'Evidence remains insufficient.',
            'consequence': 'Retain the assessment and its stated uncertainty.'
        }]
        with self.assertRaisesRegex(ValueError, 'explicitly rank'):
            validate_review(self.before, self.after, 'Weekly')
        administration = self.current['administration']
        contest_ids = [row['id'] for row in administration['contests'][:3]]
        administration['lead_review'] = {
            'run_id': 'weekly-audit-fixture',
            'contest_ids': contest_ids,
            'reason': 'The first contest has current decision authority at stake.',
        }
        validate_review(self.before, self.after, 'Weekly')
        administration['lead_review']['contest_ids'] = [contest_ids[0]] * 3
        with self.assertRaisesRegex(ValueError, 'distinct existing contests'):
            validate_review(self.before, self.after, 'Weekly')

    def test_missing_issue_actor_is_rejected(self):
        self.after['collections']['assessments']['issues']['AI']['actors'].pop()
        with self.assertRaisesRegex(ValueError, 'named players'):
            validate(self.after)

    def test_financial_connection_without_relevance_is_rejected(self):
        self.after['collections']['assessments']['issues']['AI']['actors'][0]['financial_relationships'][0]['relevance'] = ''
        with self.assertRaisesRegex(ValueError, 'issue relevance'):
            validate(self.after)
