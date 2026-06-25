from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated, IsAdminUser
from django.shortcuts import get_object_or_404

from .models import Product
from .serializers import ProductSerializer, ProductCreateSerializer
from .search import rank_products


class ProductSearchView(APIView):
    """
    GET /api/products/search?q=<query>&limit=20&category_filter=<category>
    Returns products ranked by relevance (3-tier system).
    """
    permission_classes = [IsAuthenticated]

    def get(self, request):
        query = request.query_params.get('q', '').strip()
        if not query:
            return Response(
                {'error': 'Search query "q" is required.'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            limit = int(request.query_params.get('limit', 20))
            limit = max(1, min(limit, 100))  # clamp between 1 and 100
        except ValueError:
            limit = 20

        category_filter = request.query_params.get('category_filter', None)

        # Pagination
        try:
            page = int(request.query_params.get('page', 1))
            page = max(1, page)
        except ValueError:
            page = 1

        all_results = rank_products(query, category_filter=category_filter)
        total = len(all_results)

        start = (page - 1) * limit
        end = start + limit
        paginated = all_results[start:end]

        return Response({
            'query': query,
            'total_results': total,
            'page': page,
            'limit': limit,
            'results': paginated,
        })


class ProductDetailView(APIView):
    """GET /api/products/<id>"""
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        product = get_object_or_404(Product, pk=pk)
        serializer = ProductSerializer(product)
        return Response(serializer.data)


class ProductCategoryView(APIView):
    """GET /api/products/category/<category>"""
    permission_classes = [IsAuthenticated]

    def get(self, request, category):
        products = Product.objects.filter(category__iexact=category)
        if not products.exists():
            return Response(
                {'error': f'No products found in category "{category}".'},
                status=status.HTTP_404_NOT_FOUND
            )
        serializer = ProductSerializer(products, many=True)
        return Response({
            'category': category,
            'count': products.count(),
            'results': serializer.data,
        })


class ProductCreateView(APIView):
    """POST /api/products — Admin only"""
    permission_classes = [IsAuthenticated, IsAdminUser]

    def post(self, request):
        serializer = ProductCreateSerializer(data=request.data)
        if serializer.is_valid():
            product = serializer.save()
            return Response(ProductSerializer(product).data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
