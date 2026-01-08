from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    MediaTypeViewSet, MediaViewSet, EpisodeViewSet,
    UserMediaViewSet, UserEpisodeViewSet, UserMeView,
    UserRegistrationView, GenreViewSet, ListStatusViewSet,
    CountryViewSet
)

router = DefaultRouter()
router.register(r'media-types', MediaTypeViewSet)
router.register(r'media', MediaViewSet)
router.register(r'genres', GenreViewSet)
router.register(r'countries', CountryViewSet)
router.register(r'episodes', EpisodeViewSet)
router.register(r'user-media', UserMediaViewSet, basename='user-media')
router.register(r'user-episodes', UserEpisodeViewSet, basename='user-episodes')
router.register(r'list-statuses', ListStatusViewSet)

urlpatterns = [
    path('', include(router.urls)),
    path('user/me/', UserMeView.as_view(), name='user-me'),
    path('register/', UserRegistrationView.as_view(), name='register'),
]
