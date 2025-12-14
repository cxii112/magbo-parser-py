import asyncio
import csv
import logging
from product_with_url import ProductWithURL


class Exporter:
    def __init__(self) -> None:
        self._data: list[ProductWithURL] = []
        self._data_lock = asyncio.Lock()

    async def add(self, prod: ProductWithURL):
        logging.debug(f"exporting {prod}")
        await self._data_lock.acquire()
        self._data.append(prod)
        logging.debug(f"now storing {len(self._data)} items")
        self._data_lock.release()

    def save(self, filename: str, delimiter=","):
        logging.info(f"сохраняем файл {filename}...")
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
        logging.info(f"сохранено в файл {filename}")
