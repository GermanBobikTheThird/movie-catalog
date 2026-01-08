import requests
import json
import time
from django.core.management.base import BaseCommand


KINOPOISK_API_KEY = "CXTAV1H-R9FMMG2-QNHN8GA-VQSVS7K"


class Command(BaseCommand):
    help = "Inspect raw JSON data from Kinopoisk and Shikimori (2-3 items)"

    def handle(self, *args, **options):
        self.inspect_kinopoisk()
        self.stdout.write("\n" + "=" * 50 + "\n")
        self.inspect_shikimori()

    def inspect_kinopoisk(self):
        self.stdout.write(self.style.WARNING(
            "--- KINOPOISK RAW DATA (Top 2) ---"))

        url = "https://api.kinopoisk.dev/v1.4/movie"
        headers = {"X-API-KEY": KINOPOISK_API_KEY,
                   "accept": "application/json"}

        params = {
            "page": 1,
            "limit": 2,
            "lists": "top250",
        }

        try:
            response = requests.get(url, params=params, headers=headers)
            if response.status_code != 200:
                self.stdout.write(
                    self.style.ERROR(
                        f"Kinopoisk Error: {response.status_code}"
                        f" {response.text}"
                    )
                )
                return

            data = response.json()
            docs = data.get("docs", [])

            for i, item in enumerate(docs):
                self.stdout.write(self.style.SUCCESS(f"\nItem #{i+1}:"))
                print(json.dumps(item, indent=4, ensure_ascii=False))

        except Exception as e:
            self.stdout.write(self.style.ERROR(f"Error: {e}"))

    def inspect_shikimori(self):
        self.stdout.write(self.style.WARNING(
            "--- SHIKIMORI RAW DATA (Top 2) ---"))

        base_url = "https://shikimori.one/api/animes"
        headers = {"User-Agent": "DjangoInspector"}

        params = {"limit": 2, "order": "ranked", "kind": "tv"}

        try:
            response = requests.get(base_url, params=params, headers=headers)
            if response.status_code != 200:
                self.stdout.write(
                    self.style.ERROR(f"Shikimori List Error:"
                                     f" {response.status_code}")
                )
                return

            short_list = response.json()

            for i, item in enumerate(short_list):
                details_url = f"{base_url}/{item['id']}"
                det_resp = requests.get(details_url, headers=headers)

                if det_resp.status_code == 200:
                    full_info = det_resp.json()
                    self.stdout.write(
                        self.style.SUCCESS(f"\nItem #{i+1} (Full Details):")
                    )
                    print(json.dumps(full_info, indent=4, ensure_ascii=False))
                else:
                    self.stdout.write(
                        self.style.ERROR(f"Error fetching "
                                         f"details for ID {item['id']}")
                    )

                time.sleep(0.5)

        except Exception as e:
            self.stdout.write(self.style.ERROR(f"Error: {e}"))
