"""Conservative one-to-one reconciliation using exact decimal currency amounts."""
from collections import defaultdict
from datetime import date
from decimal import Decimal, InvalidOperation

def normalize(rows):
    out = []
    for number, row in enumerate(rows, 2):
        try:
            day = date.fromisoformat(str(row['date']).strip())
            amount = Decimal(str(row['amount']).strip())
            if not amount.is_finite() or amount != amount.quantize(Decimal('0.01')):
                raise ValueError('Amount must be finite with at most two decimal places')
            out.append(dict(id=str(row['id']).strip(), date=day, amount=amount,
                            reference=str(row.get('reference', '') or '').strip().casefold()))
            if not out[-1]['id']:
                raise ValueError('Empty ID')
        except (KeyError, ValueError, InvalidOperation) as exc:
            raise ValueError(f'Invalid row {number}: {exc}') from exc
    if len({r['id'] for r in out}) != len(out):
        raise ValueError('IDs must be unique within each file')
    return out

def reconcile(bank_rows, ledger_rows, days=3):
    if not isinstance(days, int) or days < 0:
        raise ValueError('Date tolerance must be a nonnegative integer')
    bank, ledger = normalize(bank_rows), normalize(ledger_rows)
    matched_b, matched_l, output = set(), set(), []
    # Resolve only mutually unique candidates. References take priority, followed by amount/date.
    for reference_required in (True, False):
        edges, reverse = defaultdict(list), defaultdict(list)
        for b in bank:
            if b['id'] in matched_b: continue
            for l in ledger:
                if l['id'] in matched_l: continue
                if b['amount'] != l['amount'] or abs((b['date']-l['date']).days) > days: continue
                if reference_required and (not b['reference'] or b['reference'] != l['reference']): continue
                # Conflicting nonempty references must be reviewed manually.
                if b['reference'] and l['reference'] and b['reference'] != l['reference']: continue
                edges[b['id']].append(l['id'])
                reverse[l['id']].append(b['id'])
        for bid, candidates in edges.items():
            if len(candidates) == 1 and len(reverse[candidates[0]]) == 1:
                lid = candidates[0]
                matched_b.add(bid); matched_l.add(lid)
                output.append(dict(bank_id=bid, ledger_id=lid,
                                   status='matched', reason='reference_amount_date' if reference_required else 'unique_amount_date'))
    for side, rows, used in [('bank', bank, matched_b), ('ledger', ledger, matched_l)]:
        for row in rows:
            if row['id'] not in used:
                output.append(dict(bank_id=row['id'] if side == 'bank' else '',
                                   ledger_id=row['id'] if side == 'ledger' else '',
                                   status='review', reason=f'unmatched_or_ambiguous_{side}'))
    return output
