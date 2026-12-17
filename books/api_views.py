from rest_framework import viewsets, filters
from rest_framework.pagination import PageNumberPagination

from .models import Author, Genre, Book, Review

from .serializers import (
    AuthorSerializer,
    GenreSerializer,
    BookSerializer,
    ReviewSerializer
)

from .permissions import IsAdminOrReadOnly


class BookPagination(PageNumberPagination):

    page_size = 10
    page_size_query_param = 'page_size'
    max_page_size = 100


class AuthorViewSet(viewsets.ModelViewSet):

    queryset = Author.objects.all()
    serializer_class = AuthorSerializer
    permission_classes = [IsAdminOrReadOnly]


class GenreViewSet(viewsets.ModelViewSet):

    queryset = Genre.objects.all()
    serializer_class = GenreSerializer
    permission_classes = [IsAdminOrReadOnly]


class BookViewSet(viewsets.ModelViewSet):

    serializer_class = BookSerializer

    permission_classes = [IsAdminOrReadOnly]

    pagination_class = BookPagination

    filter_backends = [
        filters.SearchFilter,
        filters.OrderingFilter
    ]

    search_fields = [
        'title',
        'author__name',
        'genre__name',
        'isbn'
    ]

    ordering_fields = [
        'price',
        'stock',
        'average_rating',
        'created_at'
    ]

    ordering = ['-created_at']

    def get_queryset(self):

        queryset = Book.objects.select_related(
            'author',
            'genre'
        )

        if not self.request.user.is_staff:
            queryset = queryset.filter(is_active=True)

        genre = self.request.query_params.get('genre')

        if genre:
            queryset = queryset.filter(
                genre__slug=genre
            )

        return queryset


class ReviewViewSet(viewsets.ReadOnlyModelViewSet):

    queryset = Review.objects.filter(
        book__is_active=True
    ).select_related('book', 'user')

    serializer_class = ReviewSerializer

    permission_classes = [IsAdminOrReadOnly]

    filter_backends = [filters.SearchFilter]

    search_fields = ['book__title']