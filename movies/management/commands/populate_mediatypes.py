from django.core.management.base import BaseCommand
from movies.models import MediaType


class Command(BaseCommand):
    help = "Populates the database with standard Media Types"

    def handle(self, *args, **kwargs):
        # Format: (Name EN, Name RU, Name BE, Desc EN, Desc RU, Desc BE)
        media_types_data = [
            (
                "Movie",
                "Фильм",
                "Фільм",
                "A standard feature-length film.",
                "Полнометражный художественный фильм.",
                "Поўнаметражны мастацкі фільм.",
            ),
            (
                "TV Series",
                "Сериал",
                "Серыял",
                "A show consisting of multiple episodes.",
                "Многосерийное телевизионное шоу.",
                "Шматсерыйнае тэлевізійнае шоў.",
            ),
            (
                "Cartoon",
                "Мультфильм",
                "Мультфільм",
                "Animated feature film or series.",
                "Анимационный фильм или сериал.",
                "Анімацыйны фільм альбо серыял.",
            ),
            (
                "Anime",
                "Аниме",
                "Анімэ",
                "Japanese style animation.",
                "Японская анимация.",
                "Японская анімацыя.",
            ),
            (
                "Short",
                "Короткометражка",
                "Кароткаметражка",
                "A short film.",
                "Фильм небольшой продолжительности.",
                "Фільм невялікай працягласці.",
            ),
        ]

        self.stdout.write("Populating Media Types...")

        count = 0
        for item in media_types_data:
            name_en, name_ru, name_be, desc_en, desc_ru, desc_be = item

            MediaType.objects.update_or_create(
                name=name_en,
                defaults={
                    "name_en": name_en,
                    "name_ru": name_ru,
                    "name_be": name_be,
                    "description_en": desc_en,
                    "description_ru": desc_ru,
                    "description_be": desc_be,
                },
            )
            count += 1

        self.stdout.write(self.style.SUCCESS(
            f"Processed {count} Media Types."
        ))
