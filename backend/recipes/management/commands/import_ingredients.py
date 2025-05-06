import csv
from django.core.management.base import BaseCommand
from recipes.models import Ingredient
from django.conf import settings
import os

class Command(BaseCommand):
    help = 'Импортирует ингредиенты из файла ingredients.csv'

    def handle(self, *args, **options):
        # Определяем путь к ingredients.csv относительно директории manage.py
        base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', '..'))
        file_path = os.path.join(base_dir, 'data', 'ingredients.csv')
        self.stdout.write(self.style.WARNING(f'BASE_DIR: {base_dir}'))
        self.stdout.write(self.style.WARNING(f'Ожидаемый путь к файлу: {file_path}'))
        if not os.path.exists(file_path):
            self.stderr.write(self.style.ERROR(f'Файл не найден: {file_path}'))
            return
        with open(file_path, encoding='utf-8') as csvfile:
            reader = csv.reader(csvfile)
            count = 0
            for row in reader:
                if len(row) != 2:
                    self.stderr.write(self.style.WARNING(f'Пропущена строка: {row}'))
                    continue
                name, measurement_unit = row
                obj, created = Ingredient.objects.get_or_create(
                    name=name.strip(),
                    measurement_unit=measurement_unit.strip()
                )
                count += int(created)
            self.stdout.write(self.style.SUCCESS(f'Импортировано новых ингредиентов: {count}'))
