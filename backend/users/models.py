from django.contrib.auth.models import AbstractUser
from django.core.exceptions import ValidationError
from django.db import models
from .constants import MAX_NAME_LENGTH


class User(AbstractUser):
    email = models.EmailField(unique=True)
    first_name = models.CharField(
        max_length=MAX_NAME_LENGTH, verbose_name="Имя"
    )
    last_name = models.CharField(
        max_length=MAX_NAME_LENGTH, verbose_name="Фамилия"
    )
    avatar = models.ImageField(upload_to="avatars/", blank=True, null=True)

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["username", "first_name", "last_name"]

    class Meta:
        verbose_name = "Пользователь"
        verbose_name_plural = "Пользователи"
        ordering = ["username"]

    def __str__(self):
        return self.email


class Follow(models.Model):
    user = models.ForeignKey(
        'User',
        on_delete=models.CASCADE,
        related_name="follower",
        verbose_name="Подписчик",
    )
    author = models.ForeignKey(
        'User',
        on_delete=models.CASCADE,
        related_name="following",
        verbose_name="Автор",
    )

    class Meta:
        verbose_name = "Подписка"
        verbose_name_plural = "Подписки"
        constraints = [
            models.UniqueConstraint(
                fields=["user", "author"],
                name="unique_follow"
            ),
            models.CheckConstraint(
                check=~models.Q(user=models.F("author")),
                name="prevent_self_follow"
            )
        ]



    def __str__(self):
        return f"{self.user} подписан на {self.author}"
