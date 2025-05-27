import csv
import os

from django.core.management.base import BaseCommand

from recipes.models import Ingredient


class Command(BaseCommand):
    help = "Импортирует ингредиенты из файла ingredients.csv"

    def handle(self, *args, **options):
        # Определяем путь к ingredients.csv относительно директории manage.py
        base_dir = os.path.abspath(
            os.path.join(os.path.dirname(__file__), "..", "..", "..", "..")
        )
        docker_path = "/app/data/ingredients.csv"
        local_path = os.path.join(base_dir, "data", "ingredients.csv")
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
                if len(row) != 2:
                    self.stderr.write(
                        self.style.WARNING(f"Пропущена строка: {row}")
                    )
                    continue
                name, measurement_unit = row
                obj, created = Ingredient.objects.get_or_create(
                    name=name.strip(),
                    measurement_unit=measurement_unit.strip(),
                )
                count += int(created)
            self.stdout.write(
                self.style.SUCCESS(
                    f"Импортировано новых ингредиентов: " f"{count}"
                )
            )
