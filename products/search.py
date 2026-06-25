"""
Relevance Ranking Engine — Core of the assignment.

Three-tier system:
  Tier 1 → category matches query (highest relevance)
  Tier 2 → tags contain query term (but category doesn't match)
  Tier 3 → product_name or description contains query
"""

from .models import Product


def _normalize(text: str) -> str:
    return text.lower().strip()


def _tag_match_score(tags: list, query: str) -> float:
    """
    Score tag relevance:
    - Exact tag match  → 1.0 per tag
    - Partial tag match → 0.5 per tag
    Returns normalized score (0–1).
    """
    if not tags:
        return 0.0
    q = _normalize(query)
    score = 0.0
    for tag in tags:
        t = _normalize(tag)
        if t == q:
            score += 1.0
        elif q in t or t in q:
            score += 0.5
    # Normalize: max possible score is len(tags)
    return min(score / len(tags), 1.0)


def _category_match(category: str, query: str) -> bool:
    """True if the category contains the query (case-insensitive)."""
    return _normalize(query) in _normalize(category)


def _name_or_desc_match(product: Product, query: str) -> bool:
    q = _normalize(query)
    return (
        q in _normalize(product.product_name)
        or q in _normalize(product.product_description)
    )


def _has_tag_match(tags: list, query: str) -> bool:
    q = _normalize(query)
    return any(q in _normalize(t) for t in tags)


def rank_products(query: str, queryset=None, category_filter: str = None):
    """
    Main ranking function.
    Returns a list of dicts with product data + relevance_score + rank_reason.
    """
    if queryset is None:
        queryset = Product.objects.all()

    if category_filter:
        queryset = queryset.filter(category__iexact=category_filter)

    q = _normalize(query)

    tier1 = []  # category match
    tier2 = []  # tag match (no category match)
    tier3 = []  # name/description match only

    for product in queryset:
        cat_match = _category_match(product.category, q)
        tag_match = _has_tag_match(product.tags, q)
        text_match = _name_or_desc_match(product, q)

        if cat_match:
            # Tier 1: sub-sort by tag count that match query
            matching_tags = [t for t in product.tags if q in _normalize(t)]
            tag_score = len(matching_tags) / max(len(product.tags), 1)
            # Score range: 0.80 – 1.00
            relevance_score = round(0.80 + 0.20 * tag_score, 4)
            tier1.append({
                'id': product.id,
                'product_name': product.product_name,
                'category': product.category,
                'tags': product.tags,
                'relevance_score': relevance_score,
                'rank_reason': 'Category match',
                '_sort_key': relevance_score,
            })

        elif tag_match:
            # Tier 2: score by tag match quality
            tms = _tag_match_score(product.tags, q)
            # Score range: 0.40 – 0.79
            relevance_score = round(0.40 + 0.39 * tms, 4)
            matching_tags = [t for t in product.tags if q in _normalize(t)]
            tier2.append({
                'id': product.id,
                'product_name': product.product_name,
                'category': product.category,
                'tags': product.tags,
                'relevance_score': relevance_score,
                'rank_reason': f'Tag match ({", ".join(matching_tags)})',
                '_sort_key': relevance_score,
            })

        elif text_match:
            # Tier 3: name/description match
            # Score range: 0.10 – 0.39
            name_match = q in _normalize(product.product_name)
            relevance_score = round(0.25 if name_match else 0.10, 4)
            tier3.append({
                'id': product.id,
                'product_name': product.product_name,
                'category': product.category,
                'tags': product.tags,
                'relevance_score': relevance_score,
                'rank_reason': 'Name match' if name_match else 'Description match',
                '_sort_key': relevance_score,
            })

    # Sort each tier by score descending
    tier1.sort(key=lambda x: x['_sort_key'], reverse=True)
    tier2.sort(key=lambda x: x['_sort_key'], reverse=True)
    tier3.sort(key=lambda x: x['_sort_key'], reverse=True)

    results = tier1 + tier2 + tier3

    # Remove internal sort key before returning
    for r in results:
        r.pop('_sort_key', None)

    return results
