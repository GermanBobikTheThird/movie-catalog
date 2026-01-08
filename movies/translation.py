from modeltranslation.translator import register, TranslationOptions
from .models import Country, Genre, ListStatus, MediaType, Media, Episode


@register(MediaType)
class MediaTypeTranslationOptions(TranslationOptions):
    fields = ('name', 'description')


@register(Genre)
class GenreTranslationOptions(TranslationOptions):
    fields = ('name',)


@register(Media)
class MediaTranslationOptions(TranslationOptions):
    fields = ('title', 'synopsis')


@register(Episode)
class EpisodeTranslationOptions(TranslationOptions):
    fields = ('title', 'synopsis')


@register(Country)
class CountryTranslationOptions(TranslationOptions):
    fields = ('name',)


@register(ListStatus)
class ListStatusTranslationOptions(TranslationOptions):
    fields = ('name',)
