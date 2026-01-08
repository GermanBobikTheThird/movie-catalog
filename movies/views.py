from rest_framework import viewsets, permissions, filters
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db.models import Max, Min
from django.shortcuts import render
from django.contrib.auth.models import User
from rest_framework import generics
from rest_framework.permissions import AllowAny
from .serializers import UserRegistrationSerializer

from .models import (
    Country,
    MediaType,
    Media,
    Episode,
    UserMedia,
    UserEpisode,
    Genre,
    ListStatus,
)

from .serializers import (
    MediaTypeSerializer,
    MediaListSerializer,
    MediaDetailSerializer,
    EpisodeSerializer,
    UserMediaSerializer,
    UserEpisodeSerializer,
    GenreSerializer,
    UserSerializer,
    ListStatusSerializer,
    CountrySerializer
)

from .filters import MediaFilter


class ListStatusViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = ListStatus.objects.all()
    serializer_class = ListStatusSerializer
    permission_classes = [AllowAny]
    pagination_class = None


class MediaTypeViewSet(viewsets.ModelViewSet):
    queryset = MediaType.objects.all()
    serializer_class = MediaTypeSerializer
    permission_classes = [permissions.AllowAny]
    pagination_class = None


class CountryViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Country.objects.all()
    serializer_class = CountrySerializer
    permission_classes = [permissions.AllowAny]
    pagination_class = None


class MediaViewSet(viewsets.ModelViewSet):
    queryset = Media.objects.all()
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    filter_backends = [
        DjangoFilterBackend,
        filters.SearchFilter,
        filters.OrderingFilter,
    ]
    filterset_class = MediaFilter

    search_fields = ["title", "original_title", "synopsis"]
    ordering_fields = ["rating", "year", "budget", "fees"]

    def get_serializer_class(self):
        if self.action == "list":
            return MediaListSerializer
        return MediaDetailSerializer

    def get_queryset(self):
        queryset = super().get_queryset()
        ordering = self.request.query_params.get("ordering", "")
        if ordering == "random":
            return queryset.order_by("?")
        return queryset

    @action(detail=False, methods=["get"])
    def info(self, request):
        years_range = Media.objects.aggregate(
            min_year=Min("year"), max_year=Max("year")
        )
        genres = Genre.objects.all()
        return Response(
            {
                "years": {
                    "min": years_range["min_year"],
                    "max": years_range["max_year"],
                },
                "genres": GenreSerializer(genres, many=True).data,
            }
        )

    @action(detail=True, methods=["get"])
    def episodes(self, request, pk=None):
        media = self.get_object()
        episodes = Episode.objects.filter(media=media)
        serializer = EpisodeSerializer(episodes, many=True)
        return Response(serializer.data)


class EpisodeViewSet(viewsets.ModelViewSet):
    queryset = Episode.objects.all()
    serializer_class = EpisodeSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]


class UserMediaViewSet(viewsets.ModelViewSet):
    serializer_class = UserMediaSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ["media", "status"]

    def get_queryset(self):
        return UserMedia.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class UserMeView(generics.RetrieveUpdateAPIView):
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user


class UserEpisodeViewSet(viewsets.ModelViewSet):
    serializer_class = UserEpisodeSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return UserEpisode.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


def home_view(request):
    return render(request, "home.html")


class UserRegistrationView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = UserRegistrationSerializer
    permission_classes = [AllowAny]


class GenreViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Genre.objects.all()
    serializer_class = GenreSerializer
    permission_classes = [permissions.AllowAny]
    pagination_class = None
