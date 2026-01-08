from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils.translation import gettext_lazy as _
from django.contrib.auth.models import User


class Country(models.Model):
    name = models.CharField(_("Name"), max_length=100)
    code = models.CharField(
        _("Code"),
        max_length=2,
        unique=True,
        help_text=_("ISO 3166-1 alpha-2 code (e.g. US, RU, FR)"),
    )

    class Meta:
        verbose_name = _("Country")
        verbose_name_plural = _("Countries")
        ordering = ["name"]

    def __str__(self):
        return self.name


class MediaType(models.Model):
    name = models.CharField(_("Name"), max_length=50, unique=True)
    description = models.TextField(_("Description"), blank=True, null=True)

    class Meta:
        verbose_name = _("Media Type")
        verbose_name_plural = _("Media Types")

    def __str__(self):
        return self.name


class Genre(models.Model):
    name = models.CharField(_("Name"), max_length=50, unique=True)

    class Meta:
        verbose_name = _("Genre")
        verbose_name_plural = _("Genres")

    def __str__(self):
        return self.name


class ListStatus(models.Model):
    slug = models.SlugField(_("Slug"), unique=True)
    name = models.CharField(_("Name"), max_length=50)
    order = models.PositiveIntegerField(_("Order"), default=0)

    class Meta:
        ordering = ["order"]
        verbose_name = _("List Status")
        verbose_name_plural = _("List Statuses")

    def __str__(self):
        return self.name


class Media(models.Model):
    class Status(models.TextChoices):
        RELEASED = "released", _("Released")
        UPCOMING = "upcoming", _("Upcoming")
        ONGOING = "ongoing", _("Ongoing")

    title = models.TextField(_("Title"))
    original_title = models.TextField(_("Original Title"), blank=True,
                                      null=True)
    synopsis = models.TextField(_("Synopsis"), blank=True, null=True)
    year = models.IntegerField(_("Year"), blank=True, null=True)
    countries = models.ManyToManyField(Country, verbose_name=_("Countries"),
                                       blank=True)

    rating = models.DecimalField(
        _("Rating"), max_digits=3, decimal_places=1, blank=True, null=True
    )
    budget = models.BigIntegerField(_("Budget"), blank=True, null=True)
    fees = models.BigIntegerField(_("Fees"), blank=True, null=True)
    genres = models.ManyToManyField(Genre, verbose_name=_("Genres"),
                                    blank=True)
    release_date = models.DateField(_("Release Date"), blank=True, null=True)
    poster = models.ImageField(upload_to="posters/%Y/%m/", blank=True,
                               null=True)
    background_url = models.URLField(_("Background URL"), blank=True,
                                     null=True)
    age_rating = models.CharField(_("Age Rating"), max_length=10, blank=True,
                                  null=True)

    media_type = models.ForeignKey(
        MediaType, verbose_name=_("Media Type"), on_delete=models.PROTECT
    )

    is_series = models.BooleanField(_("Is Series"), default=False)
    total_episodes = models.IntegerField(_("Total Episodes"), default=1)
    duration = models.IntegerField(_("Duration (minutes)"), blank=True,
                                   null=True)

    status = models.CharField(
        _("Status"), max_length=20, choices=Status.choices,
        default=Status.RELEASED
    )

    created_at = models.DateTimeField(_("Created At"), auto_now_add=True)
    updated_at = models.DateTimeField(_("Updated At"), auto_now=True)

    class Meta:
        verbose_name = _("Media")
        verbose_name_plural = _("Media")
        indexes = [
            models.Index(fields=["media_type"]),
            models.Index(fields=["release_date"]),
            models.Index(fields=["year"]),
            models.Index(fields=["rating"]),
        ]

    def __str__(self):
        return self.title


class Episode(models.Model):
    media = models.ForeignKey(Media, verbose_name=_("Media"),
                              on_delete=models.CASCADE)
    season_number = models.IntegerField(_("Season Number"), default=1)
    episode_number = models.IntegerField(_("Episode Number"))
    title = models.TextField(_("Title"))
    duration = models.IntegerField(_("Duration (minutes)"), blank=True,
                                   null=True)
    synopsis = models.TextField(_("Synopsis"), blank=True, null=True)
    air_date = models.DateField(_("Air Date"), blank=True, null=True)
    thumbnail_url = models.URLField(_("Thumbnail URL"), blank=True, null=True)
    created_at = models.DateTimeField(_("Created At"), auto_now_add=True)

    class Meta:
        verbose_name = _("Episode")
        verbose_name_plural = _("Episodes")
        unique_together = ["media", "season_number", "episode_number"]
        indexes = [models.Index(fields=["media"])]

    def __str__(self):
        return (f"{self.media.title} - "
                f"S{self.season_number}"
                f"E{self.episode_number}")


class UserMedia(models.Model):
    user = models.ForeignKey(User, verbose_name=_("User"),
                             on_delete=models.CASCADE)
    media = models.ForeignKey(Media, verbose_name=_("Media"),
                              on_delete=models.CASCADE)
    status = models.ForeignKey(
        ListStatus,
        verbose_name=_("Status"),
        on_delete=models.CASCADE,
        related_name="user_records",
    )
    score = models.SmallIntegerField(
        _("Score"),
        validators=[MinValueValidator(0), MaxValueValidator(10)],
        blank=True,
        null=True,
    )
    notes = models.TextField(_("Notes"), blank=True, null=True)
    progress = models.IntegerField(_("Progress"), default=0)
    last_watched_at = models.DateTimeField(_("Last Watched At"), blank=True,
                                           null=True)
    rewatch_count = models.IntegerField(_("Rewatch Count"), default=0)
    created_at = models.DateTimeField(_("Created At"), auto_now_add=True)
    updated_at = models.DateTimeField(_("Updated At"), auto_now=True)

    class Meta:
        verbose_name = _("User Media")
        verbose_name_plural = _("User Media")
        unique_together = ["user", "media"]
        indexes = [models.Index(fields=["status"])]

    def __str__(self):
        return f"{self.user.username} - {self.media.title}"


class UserEpisode(models.Model):
    user = models.ForeignKey(User, verbose_name=_("User"),
                             on_delete=models.CASCADE)
    episode = models.ForeignKey(
        Episode, verbose_name=_("Episode"), on_delete=models.CASCADE
    )
    watched = models.BooleanField(_("Watched"), default=False)
    watched_at = models.DateTimeField(_("Watched At"), blank=True, null=True)
    created_at = models.DateTimeField(_("Created At"), auto_now_add=True)

    class Meta:
        indexes = [models.Index(fields=["episode"])]
        unique_together = ["user", "episode"]

    def __str__(self):
        return f"{self.user.username} - {self.episode}"
