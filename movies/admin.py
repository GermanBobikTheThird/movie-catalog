from django.contrib import admin
from modeltranslation.admin import TranslationAdmin
from .models import (
    MediaType,
    Media,
    Genre,
    Episode,
    UserMedia,
    Country,
    ListStatus
)


@admin.register(Country)
class CountryAdmin(TranslationAdmin):
    list_display = ("name", "code")
    search_fields = ("name", "code")


@admin.register(ListStatus)
class ListStatusAdmin(TranslationAdmin):
    list_display = ("name", "slug", "order")
    prepopulated_fields = {"slug": ("name",)}


@admin.register(MediaType)
class MediaTypeAdmin(TranslationAdmin):
    list_display = ("name",)


@admin.register(Genre)
class GenreAdmin(TranslationAdmin):
    list_display = ("name",)


@admin.register(Media)
class MediaAdmin(TranslationAdmin):
    list_display = ("title", "year", "rating", "media_type", "status")
    list_filter = ("media_type", "status", "countries", "genres")
    search_fields = ("title", "original_title")
    filter_horizontal = ("genres", "countries")


@admin.register(Episode)
class EpisodeAdmin(TranslationAdmin):
    list_display = ("media", "season_number", "episode_number", "title")
    search_fields = ("title", "media__title")


@admin.register(UserMedia)
class UserMediaAdmin(admin.ModelAdmin):
    list_display = ("user", "media", "status", "score", "updated_at")
    list_filter = ("status", "score")
    search_fields = ("user__username", "media__title")
