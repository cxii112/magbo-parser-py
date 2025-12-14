import asyncio
import csv
import logging
from product_with_url import ProductWithURL


class Exporter:
    def __init__(self) -> None:
        self._data: list[ProductWithURL] = []

    async def add(self, prod: ProductWithURL):
        logging.debug(f"exporting {prod}")
        self._data.append(prod)
        logging.debug(f"now storing {len(self._data)} items")

    def save(self, filename: str, delimiter=","):
        logging.info(f"сохраняем файл {filename}...")
        try:
            with open(filename, 'x') as file:
                writer = csv.writer(file, delimiter=delimiter)
                writer.writerow(['name', 'discount_price', 'price', 'art', 'producer', 'in_stock', 'url'])
                for prod in self._data:
                    writer.writerow([
                        prod.name,
                        str(prod.discount_price),
                        str(prod.price),
                        prod.art,
                        prod.producer,
                        str(prod.in_stock),
                        prod.url,
                    ])
        except FileExistsError:
            logging.error(f"файл {filename} уже существует")
        logging.info(f"сохранено {len(self._data)} товаров в файл {filename}")
