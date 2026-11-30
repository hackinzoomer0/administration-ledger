"""Integrity rules for the maintained, evidence-linked product assessment."""
from datetime import date
import re

SUBSTANTIVE = {'daily_review', 'weekly_review', 'faction_consistency_review'}
STATUSES = {'pending', 'contested', 'strengthening', 'weakening', 'unchanged', 'not_reviewed'}
AUDIT_COPY = re.compile(
    r'\b(?:projection_review|comparison_review|scenario_range_pct|numerical_alternative)\b'
    r'|\binherited\b[^.!?\n]{0,24}\b(?:ceiling|floor)\b'
    r'|\bautomatic national floor\b|\brecovery/backlash shares\b|\bsystemic insulation\b'
    r'|\bmodel correction\b|\bcandidate conversion assumptions\b', re.I)


def validate(ledger):
    c = ledger['collections']
    current = c['assessments']['current']
    for key in ['research_as_of', 'last_substantive_change']:
        date.fromisoformat(current[key])
    if current['last_substantive_change'] > current['research_as_of']:
        raise ValueError('Substantive change cannot postdate research coverage')
    review = current['review']
    date.fromisoformat(review['date'])
    if review['run_id'] not in c['runs'] or not review['scope'].strip():
        raise ValueError('Current assessment needs a review record and scope')
    forecast = c['nominations']['republican_2028']
    for key in ['headline', 'summary']:
        if AUDIT_COPY.search(current['nomination'][key]):
            raise ValueError(f'Nomination {key} must explain real-world prospects, not model-audit instructions')
    sources = {row['id'] for row in forecast['sources']}
    events = {row['id'] for group in c['events'].values() for row in group['items']}
    nominees = [row['id'] for row in forecast['candidates']]
    rows = current['nomination']['candidates']
    if [row['candidate_id'] for row in rows] != nominees:
        raise ValueError('Assessment must cover exactly the authorized candidate roster')
    history = [row for row in forecast['tracking']['history'] if row.get('type') in SUBSTANTIVE]
    if not history or current['nomination']['snapshot_id'] != history[-1]['id']:
        raise ValueError('Assessment must reference the latest substantive forecast, not a technical snapshot')
    people = {row['id'] for row in c['people']['all']['list']}
    for row in rows:
        for key in ['path', 'coalition', 'advantage', 'vulnerability', 'positions', 'money']:
            if not row[key].strip():
                raise ValueError(f'Missing candidate assessment field: {key}')
            if AUDIT_COPY.search(row[key]):
                raise ValueError(f'Candidate {key} must explain real-world prospects, not model-audit instructions')
        if row.get('person_id') and row['person_id'] not in people:
            raise ValueError('Unresolved candidate/person link')
    contests = current['administration']['contests']
    ids = [row['id'] for row in contests]
    if len(set(ids)) != len(ids):
        raise ValueError('Duplicate power contest identifier')
    leads = current['administration'].get('lead_review')
    if leads is not None:
        ranked = leads.get('contest_ids', [])
        if (len(ranked) != min(3, len(ids)) or len(set(ranked)) != len(ranked)
                or not set(ranked) <= set(ids)):
            raise ValueError('Power leads must rank three distinct existing contests when available')
        if leads.get('run_id') not in c['runs'] or not leads.get('reason', '').strip():
            raise ValueError('Power leads require a review record and an editorial reason')
    for row in contests:
        if row['status'] not in STATUSES or row['issue_id'] not in c['issues']:
            raise ValueError('Invalid assessment status or issue')
        for key in ['assessment', 'summary', 'authority', 'leverage', 'change', 'watch']:
            if not row[key].strip():
                raise ValueError(f'Missing power assessment field: {key}')
        if set(row['basis']) != {'actions', 'positions', 'money'} or not all(row['basis'].values()):
            raise ValueError('Power assessments must distinguish actions, positions and money')
    for row in rows + contests:
        date.fromisoformat(row['reviewed_at'])
        if row['reviewed_at'] > current['research_as_of']:
            raise ValueError('Claim review postdates declared research coverage')
    for row in current['relationships']:
        if row['source'] not in c['factions'] or row['target'] not in c['factions']:
            raise ValueError('Unresolved relationship endpoint')
        if not set(row['issues']) <= c['issues'].keys():
            raise ValueError('Unknown relationship issue')
    policies = c['assessments']['issues']
    if set(policies) != set(c['issues']):
        raise ValueError('Every issue requires a current policy assessment')
    for code, policy in policies.items():
        if not policy['policy'].strip() or not policy['dispute'].strip():
            raise ValueError('Missing policy or factional dispute assessment')
        if not set(policy['player_ids']) <= people:
            raise ValueError('Unresolved issue player')
        actors = policy.get('actors', [])
        actor_ids = [actor['person_id'] for actor in actors]
        if set(actor_ids) != set(policy['player_ids']) or len(actor_ids) != len(set(actor_ids)):
            raise ValueError('Issue actors must cover the named players exactly once')
        for actor in actors:
            if actor['faction_id'] is not None and actor['faction_id'] not in c['factions']:
                raise ValueError('Unresolved issue actor faction')
            if not all(actor.get(key, '').strip() for key in ['role', 'position', 'goal', 'basis_note']):
                raise ValueError('Issue actor needs issue-specific position, goal and basis')
            for relation in actor['financial_relationships']:
                if not all(relation.get(key, '').strip() for key in ['name', 'relationship', 'relevance']):
                    raise ValueError('Financial relationships require recipient relationship and issue relevance')
        if not set(policy['event_ids']) <= events:
            raise ValueError('Unresolved policy evidence')
        for stance in policy['factions']:
            if stance['faction_id'] not in c['factions'] or not stance['position'].strip():
                raise ValueError('Missing structured faction position')
    for shift in current.get('power_shifts', []):
        if shift['faction_id'] not in c['factions'] or any(type(shift[k]) is not int or not 0 <= shift[k] <= 5 for k in ['before', 'after']):
            raise ValueError('Invalid role leverage scenario')
    if current.get('power_shifts') and not all(current['power_method'].get(k) for k in ['scale', 'status', 'condition', 'policy_projection', 'event_ids']):
        raise ValueError('Numerical scenarios require a scale, assumptions and evidence')
    def references(value):
        if isinstance(value, dict):
            if 'event_ids' in value or 'source_ids' in value:
                if not set(value.get('event_ids', [])) <= events or not set(value.get('source_ids', [])) <= sources:
                    raise ValueError('Unresolved assessment evidence reference')
                if not value.get('event_ids') and not value.get('source_ids') and value.get('status') != 'not_reviewed':
                    raise ValueError('Assessment claims require evidence or an explicit unreviewed record')
            if 'faction_ids' in value and not set(value['faction_ids']) <= c['factions'].keys():
                raise ValueError('Unresolved assessment faction')
            for item in value.values():
                references(item)
        elif isinstance(value, list):
            for item in value:
                references(item)
    references(current)


def validate_review(before, after, section):
    validate(after)
    if section not in {'Daily', 'Weekly'}:
        return
    previous = before['collections']['assessments']['current']['review']
    current = after['collections']['assessments']['current']['review']
    expected = 'daily_review' if section == 'Daily' else 'weekly_review'
    if current == previous or current['type'] != expected:
        raise ValueError(f'{section} review must explicitly reassess the current product assessment, including holds and gaps')
    if current['run_id'] in before['collections']['runs']:
        raise ValueError('Assessment must reference this run, not an older review')
    audit = after['collections']['runs'][current['run_id']].get('assessment_audit')
    if not isinstance(audit, dict):
        raise ValueError('Review requires a reality-first assessment audit')
    coverage = audit.get('issue_coverage', {})
    if set(coverage) != set(after['collections']['issues']):
        raise ValueError('Assessment audit must cover every issue')
    for entry in coverage.values():
        if entry.get('status') not in {'reviewed', 'carried', 'unreviewed'} or not entry.get('reason', '').strip():
            raise ValueError('Issue coverage requires an honest status and reason')
    left = before['collections']['assessments']['current']['administration']
    right = after['collections']['assessments']['current']['administration']
    changed = any(left[key] != right[key] for key in ['headline', 'summary'])
    if type(audit.get('summary_changed')) is not bool or audit['summary_changed'] != changed or not audit.get('summary_reason', '').strip():
        raise ValueError('Summary audit must match the actual change and explain the interpretation')
    events = {row['id'] for group in after['collections']['events'].values() for row in group['items']}
    for key in ['major_developments', 'dated_assumptions', 'challenges']:
        if not isinstance(audit.get(key), list):
            raise ValueError(f'Assessment audit requires {key}')
    for entry in audit['major_developments']:
        if not entry.get('finding', '').strip() or not entry.get('reason', '').strip() or entry.get('disposition') not in {'reflected', 'held', 'background'}:
            raise ValueError('Material developments need a disposition and reasoning')
        if not set(entry.get('event_ids', [])) <= events or not entry.get('affected_assessments'):
            raise ValueError('Development audit needs resolved evidence and assessment paths')
    for entry in audit['dated_assumptions']:
        date.fromisoformat(entry['date'])
        if entry.get('status') not in {'verified', 'pending', 'unreviewed'} or not entry.get('assumption', '').strip() or not entry.get('reason', '').strip():
            raise ValueError('Dated assumptions require verification status and reasoning')
    if section == 'Weekly' and not audit['challenges']:
        raise ValueError('Weekly assessment must challenge a competing interpretation')
    for entry in audit['challenges']:
        if not all(entry.get(key, '').strip() for key in ['alternative', 'finding', 'consequence']):
            raise ValueError('Assessment challenges require findings and consequences')

    if section == 'Weekly' and right.get('lead_review', {}).get('run_id') != current['run_id']:
        raise ValueError('Weekly review must explicitly rank the lead power contests')
