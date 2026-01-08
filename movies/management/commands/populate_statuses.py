from django.core.management.base import BaseCommand
from movies.models import ListStatus


class Command(BaseCommand):
    help = (
        "Populates the database with List "
        "Statuses (Plan to Watch, Completed, etc)"
    )

    def handle(self, *args, **kwargs):
        statuses_data = [
            ("watching", 10, "Watching", "Смотрю", "Гляджу"),
            ("plan_to_watch", 20, "Plan to Watch", "Планирую", "Планую"),
            ("completed", 30, "Completed", "Просмотрено", "Праглед жана"),
            ("on_hold", 40, "On Hold", "Отложено", "Адкладзена"),
            ("dropped", 50, "Dropped", "Брошено", "Кінута"),
        ]

        self.stdout.write("Populating List Statuses...")

        for slug, order, name_en, name_ru, name_be in statuses_data:
            ListStatus.objects.update_or_create(
                slug=slug,
                defaults={
                    "order": order,
                    "name_en": name_en,
                    "name_ru": name_ru,
                    "name_be": name_be,
                },
            )

        self.stdout.write(self.style.SUCCESS(
            "Successfully processed list statuses."))
