import csv
import os

from django.core.management.base import BaseCommand

from recipes.models import Tag


class Command(BaseCommand):
    help = "Импортирует теги из файла tags.csv"

    def handle(self, *args, **options):
        base_dir = os.path.abspath(
            os.path.join(os.path.dirname(__file__), "..", "..", "..", "..")
        )
        docker_path = "/app/data/tags.csv"
        local_path = os.path.join(base_dir, "data", "tags.csv")
        self.stdout.write(self.style.WARNING(f"BASE_DIR: {base_dir}"))
        self.stdout.write(
            self.style.WARNING(f"Пробуем путь (docker): {docker_path}")
        )
        self.stdout.write(
            self.style.WARNING(f"Пробуем путь (local): {local_path}")
        )
        if os.path.exists(docker_path):
            file_path = docker_path
        elif os.path.exists(local_path):
            file_path = local_path
        else:
            self.stderr.write(
                self.style.ERROR("Файл не найден ни по одному пути!")
            )
            return
        self.stdout.write(self.style.SUCCESS(f"Используем файл: {file_path}"))
        with open(file_path, encoding="utf-8") as csvfile:
            reader = csv.reader(csvfile)
            count = 0
            for row in reader:
                if not row or row[0].startswith("#"):
                    continue
                if len(row) != 2:
                    self.stderr.write(
                        self.style.WARNING(f"Пропущена строка: {row}")
                    )
                    continue
                name, slug = row
                obj, created = Tag.objects.get_or_create(
                    name=name.strip(),
                    slug=slug.strip(),
                )
                count += int(created)
            self.stdout.write(
                self.style.SUCCESS(f"Импортировано новых тегов: {count}")
            )
