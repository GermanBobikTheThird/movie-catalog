from django.core.management.base import BaseCommand
from movies.models import Genre


class Command(BaseCommand):
    help = (
        "Populates the database with unified "
        "Genres and their translations (EN, RU, BE)"
    )

    def handle(self, *args, **kwargs):
        genres_data = [
            ("Action", "Боевик", "Баявік"),
            ("Adventure", "Приключения", "Прыгоды"),
            ("Animation", "Анимация", "Анімацыя"),
            ("Comedy", "Комедия", "Камедыя"),
            ("Crime", "Криминал", "Крымінал"),
            ("Documentary", "Документальный", "Дакументальны"),
            ("Drama", "Драма", "Драма"),
            ("Family", "Семейный", "Сямейны"),
            ("Fantasy", "Фэнтези", "Фэнтэзі"),
            ("History", "История", "Гісторыя"),
            ("Horror", "Ужасы", "Жахі"),
            ("Music", "Музыка", "Музыка"),
            ("Mystery", "Детектив", "Дэтэктыў"),
            ("Romance", "Мелодрама", "Мелодрама"),
            ("Science Fiction", "Фантастика", "Фантастыка"),
            ("Thriller", "Триллер", "Трылер"),
            ("War", "Военный", "Ваенны"),
            ("Western", "Вестерн", "Вестэрн"),
            ("Sport", "Спорт", "Спорт"),
            ("Biography", "Биография", "Біяграфія"),
            ("Musical", "Мюзикл", "Мюзікл"),
            ("Shounen", "Сёнен", "Сёнэн"),
            ("Seinen", "Сэйнэн", "Сэйнэн"),
            ("Shoujo", "Сёдзё", "Сёдзё"),
            ("Josei", "Дзёсэй", "Дзёсэй"),
            ("Psychological", "Психологическое", "Псіхалагічнае"),
            ("Slice of Life", "Повседневность", "Паўсядзённасць"),
            ("Mecha", "Меха", "Меха"),
            ("Supernatural", "Сверхъестественное", "Звышнатуральнае"),
            ("Demons", "Демоны", "Дэманы"),
            ("Magic", "Магия", "Магія"),
            ("Vampire", "Вампиры", "Вампіры"),
            ("Harem", "Гарем", "Гарэм"),
            ("Space", "Космос", "Космас"),
            ("Military", "Военное", "Ваеннае"),
            ("School", "Школа", "Школа"),
            ("Samurai", "Самурайский", "Самурайскі"),
            ("Parody", "Пародия", "Пародыя"),
        ]

        self.stdout.write("Populating Genres...")

        count_created = 0
        count_updated = 0

        for name_en, name_ru, name_be in genres_data:
            _, created = Genre.objects.update_or_create(
                name_en=name_en,
                defaults={
                    "name_en": name_en,
                    "name_ru": name_ru,
                    "name_be": name_be
                },
            )
            if created:
                count_created += 1
                self.stdout.write(f"  + {name_en}")
            else:
                count_updated += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"\nGenres: {count_created} created, {count_updated} updated."
                f"\nTotal in DB: {Genre.objects.count()}"
            )
        )
