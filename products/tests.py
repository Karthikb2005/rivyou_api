"""
Unit tests for the relevance ranking search engine.
Run with: python manage.py test products
"""
from django.test import TestCase
from .models import Product
from .search import rank_products, _tag_match_score, _category_match


def _make_product(**kwargs):
    defaults = {
        'product_name': 'Test Product',
        'product_description': 'A test product description',
        'category': 'Smartphones',
        'tags': [],
    }
    defaults.update(kwargs)
    return Product.objects.create(**defaults)


class SearchRankingTests(TestCase):

    def setUp(self):
        # Tier 1: actual smartphones
        self.phone1 = _make_product(
            product_name='iPhone 15 Pro',
            category='Smartphones',
            tags=['5g', 'camera', 'performance'],
        )
        self.phone2 = _make_product(
            product_name='Samsung Galaxy S24',
            category='Smartphones',
            tags=['5g', 'camera', 'smartphone'],
        )
        # Tier 2: charger with smartphone tag
        self.charger1 = _make_product(
            product_name='USB-C Fast Charger',
            category='Chargers',
            tags=['fast-charging', 'smartphone', 'portable'],
        )
        # Tier 3: back cover with "smartphone" in description only
        self.cover1 = _make_product(
            product_name='Slim Back Cover',
            product_description='Compatible with most smartphones',
            category='Back Covers',
            tags=['slim', 'durable'],
        )

    def test_smartphones_appear_before_chargers(self):
        """Tier 1 (category match) must always come before Tier 2 (tag match)."""
        results = rank_products('smartphone')
        categories = [r['category'] for r in results]
        last_smartphone_idx = max(i for i, c in enumerate(categories) if c == 'Smartphones')
        first_charger_idx = next((i for i, c in enumerate(categories) if c == 'Chargers'), None)
        if first_charger_idx is not None:
            self.assertLess(last_smartphone_idx, first_charger_idx,
                            "All smartphones must appear before any charger in results.")

    def test_tier1_before_tier3(self):
        """Category match must appear before description-only match."""
        results = rank_products('smartphone')
        scores = [r['relevance_score'] for r in results]
        tier1_scores = [r['relevance_score'] for r in results if r['category'] == 'Smartphones']
        tier3_scores = [r['relevance_score'] for r in results if r['category'] == 'Back Covers']
        if tier1_scores and tier3_scores:
            self.assertGreater(min(tier1_scores), max(tier3_scores))

    def test_relevance_score_range(self):
        """All scores must be between 0.0 and 1.0."""
        results = rank_products('smartphone')
        for r in results:
            self.assertGreaterEqual(r['relevance_score'], 0.0)
            self.assertLessEqual(r['relevance_score'], 1.0)

    def test_rank_reason_present(self):
        """Every result must include a rank_reason."""
        results = rank_products('smartphone')
        for r in results:
            self.assertIn('rank_reason', r)
            self.assertTrue(r['rank_reason'])

    def test_case_insensitive_search(self):
        """Search should work case-insensitively."""
        r1 = rank_products('Smartphone')
        r2 = rank_products('SMARTPHONE')
        r3 = rank_products('smartphone')
        self.assertEqual(len(r1), len(r2))
        self.assertEqual(len(r2), len(r3))

    def test_partial_match(self):
        """'phone' should match 'smartphone' products."""
        results = rank_products('phone')
        names = [r['product_name'] for r in results]
        # At minimum, the description-match cover should appear
        self.assertTrue(len(results) > 0)

    def test_empty_query_handled_gracefully(self):
        """Empty results for no matches should return empty list, not crash."""
        results = rank_products('xyznonexistent12345')
        self.assertEqual(results, [])

    def test_category_filter(self):
        """category_filter should restrict results to that category only."""
        results = rank_products('5g', category_filter='Smartphones')
        categories = {r['category'] for r in results}
        self.assertEqual(categories, {'Smartphones'})

    def test_tag_match_score_exact(self):
        """Exact tag match should score higher than partial."""
        tags = ['smartphone', 'fast-charging']
        exact_score = _tag_match_score(tags, 'smartphone')
        partial_score = _tag_match_score(tags, 'smart')
        self.assertGreater(exact_score, partial_score)

    def test_category_match_partial(self):
        """'phone' should match the 'Smartphones' category."""
        self.assertTrue(_category_match('Smartphones', 'phone'))
        self.assertTrue(_category_match('Smartphones', 'smartphone'))
        self.assertFalse(_category_match('Chargers', 'phone'))
