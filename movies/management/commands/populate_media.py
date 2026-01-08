import requests
import time
from django.core.management.base import BaseCommand
from django.core.files.base import ContentFile
from movies.models import Media, MediaType, Genre, Country


KINOPOISK_API_KEY = "CXTAV1H-R9FMMG2-QNHN8GA-VQSVS7K"


class Command(BaseCommand):
    help = "Populates DB with strict mapping to existing MediaTypes and Genres"

    MEDIA_TYPE_MAPPING_KP = {
        "movie": "Фильм",
        "tv-series": "Сериал",
        "cartoon": "Мультфильм",
        "anime": "Аниме",
        "tv-show": "Сериал",
    }

    MEDIA_TYPE_MAPPING_SHIKI = {
        "tv": "Аниме",
        "movie": "Аниме",
        "ova": "Аниме",
        "ona": "Аниме",
        "special": "Аниме",
    }

    GENRE_MAPPING_KP = {
        "драма": "Drama",
        "боевик": "Action",
        "комедия": "Comedy",
        "фэнтези": "Fantasy",
        "криминал": "Crime",
        "фантастика": "Science Fiction",
        "триллер": "Thriller",
        "мелодрама": "Romance",
        "детектив": "Mystery",
        "военный": "War",
        "биография": "Biography",
        "спорт": "Sport",
        "история": "History",
        "приключения": "Adventure",
        "мультфильм": "Animation",
        "семейный": "Family",
        "ужасы": "Horror",
        "музыка": "Music",
        "документальный": "Documentary",
        "вестерн": "Western",
        "мюзикл": "Musical",
        "аниме": "Animation",
    }

    GENRE_MAPPING_SHIKI = {
        "action": "Action",
        "adventure": "Adventure",
        "comedy": "Comedy",
        "drama": "Drama",
        "fantasy": "Fantasy",
        "horror": "Horror",
        "mystery": "Mystery",
        "psychological": "Psychological",
        "romance": "Romance",
        "sci-fi": "Science Fiction",
        "thriller": "Thriller",
        "seinen": "Seinen",
        "shoujo": "Shoujo",
        "shounen": "Shounen",
        "josei": "Josei",
        "slice of life": "Slice of Life",
        "supernatural": "Supernatural",
        "magic": "Magic",
        "military": "Military",
        "school": "School",
        "sports": "Sport",
        "mecha": "Mecha",
        "demons": "Demons",
        "vampire": "Vampire",
        "harem": "Harem",
        "space": "Space",
        "samurai": "Samurai",
        "parody": "Parody",
        "music": "Music",
    }

    COUNTRY_MAPPING_KP = {
        "россия": "RU",
        "сша": "US",
        "великобритания": "GB",
        "франция": "FR",
        "германия": "DE",
        "италия": "IT",
        "испания": "ES",
        "канада": "CA",
        "япония": "JP",
        "китай": "CN",
        "южная корея": "KR",
        "индия": "IN",
        "австралия": "AU",
        "бельгия": "BE",
        "нидерланды": "NL",
        "швеция": "SE",
        "норвегия": "NO",
        "дания": "DK",
        "финляндия": "FI",
        "польша": "PL",
        "чехия": "CZ",
        "австрия": "AT",
        "швейцария": "CH",
        "португалия": "PT",
        "греция": "GR",
        "турция": "TR",
        "бразилия": "BR",
        "аргентина": "AR",
        "мексика": "MX",
        "латвия": "LV",
        "эстония": "EE",
        "литва": "LT",
        "украина": "UA",
        "беларусь": "BY",
        "казахстан": "KZ",
        "новая зеландия": "NZ",
        "ирландия": "IE",
        "исландия": "IS",
        "венгрия": "HU",
        "румыния": "RO",
        "болгария": "BG",
        "хорватия": "HR",
        "сербия": "RS",
        "словения": "SI",
        "словакия": "SK",
        "таиланд": "TH",
        "вьетнам": "VN",
        "индонезия": "ID",
        "малайзия": "MY",
        "сингапур": "SG",
        "филиппины": "PH",
        "пакистан": "PK",
        "бангладеш": "BD",
        "иран": "IR",
        "ирак": "IQ",
        "израиль": "IL",
        "саудовская аравия": "SA",
        "египет": "EG",
        "марокко": "MA",
        "алжир": "DZ",
        "тунис": "TN",
        "кения": "KE",
        "нигерия": "NG",
        "южная африка": "ZA",
        "чили": "CL",
        "колумбия": "CO",
        "перу": "PE",
        "венесуэла": "VE",
        "куба": "CU",
        "ссср": "RU",
    }

    def handle(self, *args, **options):
        source = options.get("source")
        limit = options.get("limit", 10)

        if source == "kinopoisk":
            self.fetch_kinopoisk(limit)
        elif source == "shikimori":
            self.fetch_shikimori(limit)

    def add_arguments(self, parser):
        parser.add_argument(
            "--source", required=True, choices=["kinopoisk", "shikimori"]
        )
        parser.add_argument("--limit", type=int, default=10)

    # =========================
    # HELPERS
    # =========================

    def download_image(self, url):
        if not url:
            return None
        try:
            r = requests.get(url, timeout=10)
            if r.status_code == 200:
                return ContentFile(r.content)
        except Exception as e:
            self.stdout.write(self.style.WARNING(f"Image download error: {e}"))
        return None

    def get_canonical_genre(self, raw_name, source="kinopoisk"):
        if not raw_name:
            return None
        key = raw_name.lower().strip()
        mapping = (
            self.GENRE_MAPPING_KP
            if source == "kinopoisk"
            else self.GENRE_MAPPING_SHIKI
        )
        canonical = mapping.get(key)
        if not canonical:
            self.stdout.write(
                self.style.WARNING(
                    f"Unknown genre skipped: '{raw_name}' (key: '{key}')"
                )
            )
            return None

        # ВАЖНО: Ищем по name_en, т.к. name зависит от текущего языка!
        g = Genre.objects.filter(name_en=canonical).first()
        if not g:
            self.stdout.write(
                self.style.ERROR(
                    f"Genre not found in DB: '{canonical}' "
                    f"(searched by name_en). Run populate_genres first!"
                )
            )
        return g

    def get_canonical_country(self, raw_name):
        if not raw_name:
            return None
        key = raw_name.lower().strip()
        iso_code = self.COUNTRY_MAPPING_KP.get(key)
        if not iso_code:
            self.stdout.write(
                self.style.WARNING(f"Unknown country skipped: '{raw_name}'")
            )
            return None

        country = Country.objects.filter(code=iso_code).first()
        if not country:
            self.stdout.write(
                self.style.ERROR(
                    f"Country not found in DB: code='{iso_code}' "
                    f"(for '{raw_name}'). Run populate_countries first!"
                )
            )
        return country

    def get_canonical_media_type(self, raw_type, *, source, is_series=False):
        mapping = (
            self.MEDIA_TYPE_MAPPING_KP
            if source == "kinopoisk"
            else self.MEDIA_TYPE_MAPPING_SHIKI
        )
        default = (
            "Сериал"
            if is_series
            else ("Фильм"
                  if source == "kinopoisk"
                  else "Аниме")
        )
        name_ru = mapping.get((raw_type or "").lower(), default)

        mt = MediaType.objects.filter(name_ru=name_ru).first()
        if not mt:
            raise RuntimeError(
                f"MediaType '{name_ru}' not found in DB "
                f"(searched by name_ru). Run populate_mediatypes first!"
            )
        return mt

    # =========================
    # KINOPOISK
    # =========================

    def fetch_kinopoisk(self, limit):
        self.stdout.write(f"Fetching {limit} items from Kinopoisk")
        url = "https://api.kinopoisk.dev/v1.4/movie"
        headers = {"X-API-KEY": KINOPOISK_API_KEY}
        params = {
            "page": 1,
            "limit": limit,
            "lists": "top250",
            "sortField": "rating.kp",
            "sortType": "-1",
        }
        r = requests.get(url, headers=headers, params=params)
        if r.status_code != 200:
            self.stderr.write(
                self.style.ERROR(f"Kinopoisk HTTP {r.status_code}: {r.text}")
            )
            return

        data = r.json()
        for item in data.get("docs", []):
            title = (
                item.get("name") or
                item.get("enName") or
                item.get("alternativeName")
            )
            if not title:
                self.stdout.write(self.style.WARNING(
                    "Skipping item without title"))
                continue

            self.stdout.write(f"\nProcessing: {title}")

            media_type = self.get_canonical_media_type(
                item.get("type"),
                source="kinopoisk",
                is_series=item.get("isSeries", False),
            )

            media, created = Media.objects.update_or_create(
                title=title,
                year=item.get("year"),
                defaults={
                    "original_title": (item.get("enName") or
                                       item.get("alternativeName")),
                    "synopsis": item.get("description"),
                    "rating": item.get("rating", {}).get("kp"),
                    "media_type": media_type,
                    "is_series": item.get("isSeries", False),
                    "duration": item.get("movieLength"),
                    # budget и fees отсутствуют в Kinopoisk API v1.4
                },
            )

            # Постер
            poster_url = item.get("poster", {}).get("url")
            if poster_url:
                poster_file = self.download_image(poster_url)
                if poster_file:
                    media.poster.save(f"{media.id}.jpg", poster_file,
                                      save=True)

            # Жанры
            genres = [
                g
                for g in (
                    self.get_canonical_genre(x["name"], source="kinopoisk")
                    for x in item.get("genres", [])
                )
                if g
            ]
            media.genres.set(genres)

            # Страны
            countries = [
                c
                for c in (
                    self.get_canonical_country(x["name"])
                    for x in item.get("countries", [])
                )
                if c
            ]
            media.countries.set(countries)

            status = "created" if created else "updated"
            self.stdout.write(self.style.SUCCESS(f"  -> {status.upper()}"))
            time.sleep(0.3)

    # =========================
    # SHIKIMORI
    # =========================

    def fetch_shikimori(self, limit):
        self.stdout.write(f"Fetching {limit} items from Shikimori")
        url = "https://shikimori.one/api/animes"
        headers = {"User-Agent": "DjangoMovieCatalog/1.0"}
        params = {"limit": limit, "order": "ranked"}

        r = requests.get(url, headers=headers, params=params)
        if r.status_code != 200:
            self.stderr.write(
                self.style.ERROR(f"Shikimori HTTP {r.status_code}: {r.text}")
            )
            return

        for item in r.json():
            title = item.get("russian") or item.get("name")
            if not title:
                self.stdout.write(self.style.WARNING(
                    "Skipping item without title"))
                continue

            self.stdout.write(f"\nProcessing: {title}")

            media_type = self.get_canonical_media_type(
                item.get("kind", "tv"), source="shikimori", is_series=True
            )

            year = None
            release_date = None
            if item.get("aired_on"):
                try:
                    from datetime import datetime

                    date_obj = (datetime.strptime(item["aired_on"], "%Y-%m-%d")
                                        .date())
                    year = date_obj.year
                    release_date = date_obj
                except (ValueError, TypeError):
                    pass

            media, created = Media.objects.update_or_create(
                title=title,
                year=year,
                defaults={
                    "original_title": item.get("name"),
                    "synopsis": item.get("description"),
                    "rating": (
                        float(item.get("score", 0))
                        if item.get("score")
                        else None
                    ),
                    "media_type": media_type,
                    "is_series": True,
                    "duration": item.get("duration"),
                    "total_episodes": item.get("episodes", 1),
                    "release_date": release_date,
                },
            )

            poster_url = None
            if item.get("image", {}).get("original"):
                poster_url = ("https://shikimori.one" +
                              item["image"]["original"])

            if poster_url:
                poster_file = self.download_image(poster_url)
                if poster_file:
                    media.poster.save(f"{media.id}.jpg", poster_file,
                                      save=True)

            genres = [
                g
                for g in (
                    self.get_canonical_genre(x["name"], source="shikimori")
                    for x in item.get("genres", [])
                )
                if g
            ]
            media.genres.set(genres)

            # Для аниме страна всегда Япония
            japan = Country.objects.filter(code="JP").first()
            if japan:
                media.countries.set([japan])

            status = "created" if created else "updated"
            self.stdout.write(self.style.SUCCESS(f"  -> {status.upper()}"))
            time.sleep(0.5)
