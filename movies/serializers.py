from rest_framework import serializers
from .models import (
    Genre,
    MediaType,
    Media,
    Episode,
    UserMedia,
    UserEpisode,
    ListStatus,
    Country,
)
from django.contrib.auth.models import User


class CountrySerializer(serializers.ModelSerializer):
    class Meta:
        model = Country
        fields = ["id", "name", "code"]


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ("id", "username", "email", "first_name", "last_name")
        read_only_fields = ("id", "username")


class ListStatusSerializer(serializers.ModelSerializer):
    class Meta:
        model = ListStatus
        fields = ["id", "slug", "name", "order"]


class UserMediaSerializer(serializers.ModelSerializer):
    user_username = serializers.CharField(source="user.username",
                                          read_only=True)
    media_title = serializers.CharField(source="media.title",
                                        read_only=True)
    media_poster = serializers.ImageField(source="media.poster",
                                          read_only=True)
    status_details = ListStatusSerializer(source="status",
                                          read_only=True)
    status = serializers.PrimaryKeyRelatedField(
        queryset=ListStatus.objects.all()
    )
    media_year = serializers.IntegerField(source="media.year", read_only=True)
    media_rating = serializers.DecimalField(source="media.rating",
                                            max_digits=3,
                                            decimal_places=1,
                                            read_only=True)

    class Meta:
        model = UserMedia
        fields = [
            "id", "user", "media", "status",
            "user_username", "media_title", "media_poster",
            "status_details", "media_year", "media_rating"
        ]
        read_only_fields = ("user", "status_details")

    def validate(self, attrs):
        request = self.context.get("request")
        if request and hasattr(request, "user"):
            user = request.user
            media = attrs.get("media")
            if not self.instance:
                if UserMedia.objects.filter(user=user, media=media).exists():
                    raise serializers.ValidationError(
                        {"message": "This work is already on your list.."}
                    )
        return attrs


class MediaTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = MediaType
        fields = "__all__"


class GenreSerializer(serializers.ModelSerializer):
    class Meta:
        model = Genre
        fields = "__all__"


class MediaSerializer(serializers.ModelSerializer):
    media_type_name = serializers.CharField(source="media_type.name",
                                            read_only=True)
    countries = CountrySerializer(many=True, read_only=True)

    class Meta:
        model = Media
        fields = "__all__"


class MediaListSerializer(serializers.ModelSerializer):
    media_type_name = serializers.CharField(source="media_type.name",
                                            read_only=True)
    genres = serializers.StringRelatedField(many=True)

    countries = serializers.SlugRelatedField(
        many=True, read_only=True, slug_field="name"
    )

    class Meta:
        model = Media
        fields = [
            "id",
            "title",
            "poster",
            "year",
            "rating",
            "media_type_name",
            "genres",
            "countries",
            "age_rating",
        ]


class MediaDetailSerializer(serializers.ModelSerializer):
    media_type_name = serializers.CharField(source="media_type.name",
                                            read_only=True)
    genres = GenreSerializer(many=True, read_only=True)

    countries = CountrySerializer(many=True, read_only=True)

    class Meta:
        model = Media
        fields = "__all__"


class EpisodeSerializer(serializers.ModelSerializer):
    media_title = serializers.CharField(source="media.title", read_only=True)

    class Meta:
        model = Episode
        fields = "__all__"


class UserEpisodeSerializer(serializers.ModelSerializer):
    user_username = serializers.CharField(source="user.username",
                                          read_only=True)
    episode_title = serializers.CharField(source="episode.title",
                                          read_only=True)

    class Meta:
        model = UserEpisode
        fields = "__all__"


class UserRegistrationSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ("username", "email", "password")

    def create(self, validated_data):
        user = User.objects.create_user(
            username=validated_data["username"],
            email=validated_data.get("email"),
            password=validated_data["password"],
        )
        return user
