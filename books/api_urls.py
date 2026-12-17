from rest_framework.routers import DefaultRouter

from .api_views import (
    AuthorViewSet,
    GenreViewSet,
    BookViewSet,
    ReviewViewSet
)

router = DefaultRouter()

router.register(
    'authors',
    AuthorViewSet,
    basename='author'
)

router.register(
    'genres',
    GenreViewSet,
    basename='genre'
)

router.register(
    'books',
    BookViewSet,
    basename='book'
)

router.register(
    'reviews',
    ReviewViewSet,
    basename='review'
)

urlpatterns = router.urls