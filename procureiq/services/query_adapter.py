"""Hour 9 integration prototype. Read-only; no connection or credentials at import.
The caller supplies a PyMongo collection. Only the facet prototype was exercised
on Atlas in Hour 9; this module itself is not yet a deployed dashboard.
"""
from decimal import Decimal


def contract_filter(years=(2024, 2025, 2026), country_code=None, region=None,
                    method=None, min_value=100000, max_value=None):
    if not years or not set(years).issubset({2024, 2025, 2026}):
        raise ValueError('Select FY2024–FY2026 only')
    if min_value < 100000 or (max_value is not None and max_value < min_value):
        raise ValueError('Invalid contract value range')
    q = {'in_analysis_scope': True, 'procurement_category': 'Works',
         'fiscal_year': {'$in': sorted(set(years))},
         'contract_value_usd': {'$gte': min_value}}
    if max_value is not None:
        q['contract_value_usd']['$lte'] = max_value
    for field, value in [('borrower_country_code',country_code),('region',region),('procurement_method',method)]:
        if value is not None:
            if not isinstance(value, str):
                raise ValueError('Filter must be a string')
            q[field] = value
    return q


def facet_pipeline(match):
    amount = '$supplier_allocations.supplier_contract_amount_usd'
    country = '$supplier_allocations.supplier_country_code'
    return [{'$match': match}, {'$facet': {
        'overview': [{'$group': {'_id': None, 'contracts': {'$sum': 1},
            'value': {'$sum': '$contract_value_usd'}, 'allocations': {'$sum': '$supplier_count'}}}],
        'methods': [{'$group': {'_id': '$procurement_method', 'contracts': {'$sum': 1},
            'value': {'$sum': '$contract_value_usd'}}}],
        'suppliers': [{'$unwind': '$supplier_allocations'}, {'$group': {'_id': None,
            'total': {'$sum': amount}, 'india': {'$sum': {'$cond': [{'$eq': [country, 'IN']}, amount, 0]}},
            'unknown': {'$sum': {'$cond': [{'$eq': [country, None]}, amount, 0]}}}}]
    }}]


def run_facet(collection, match):
    result = list(collection.aggregate(facet_pipeline(match), maxTimeMS=30000))
    return result[0] if result else {'overview': [], 'methods': [], 'suppliers': []}


def as_decimal(value):
    if hasattr(value, 'to_decimal'):
        return value.to_decimal()
    if isinstance(value, dict) and '$numberDecimal' in value:
        return Decimal(value['$numberDecimal'])
    return Decimal(str(value))


def validate_facet(result):
    overview = result['overview'][0] if result['overview'] else {'contracts': 0,'value':0,'allocations':0}
    suppliers = result['suppliers'][0] if result['suppliers'] else {'total':0,'india':0,'unknown':0}
    assert as_decimal(overview['value']) == as_decimal(suppliers['total'])
    assert sum(row['contracts'] for row in result['methods']) == overview['contracts']
    assert sum((as_decimal(row['value']) for row in result['methods']), Decimal(0)) == as_decimal(overview['value'])
    return True
