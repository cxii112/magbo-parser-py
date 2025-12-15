import asyncio
import logging
import os
import sys
from exporter import Exporter
from loader import Loader
import asyncio

from products_scrapper import ProductsScrapper
from scrapper import Scrapper, make_request_path


async def main():
    filename = sys.argv[1]
    queries = sys.argv[2:]
    base_url = os.getenv("BASE_URL", 'https://magbo.ru')
    max_retries = abs(int(os.getenv("MAX_RETRIES", 10)))
    max_concurrent = abs(int(os.getenv("MAX_CONCURRENT", 24)))
    logging.basicConfig(level=logging.INFO)

    if os.path.exists(filename):
        logging.error(f"файл {filename} уже существует, укажите другой файл или удалите/переместите/переименуйте {filename}")
        return

    loader = Loader(base_url, max_concurrent=max_concurrent)
    exporter = Exporter()
    prod_scrapper = ProductsScrapper(loader, exporter, max_attempts=max_retries)

    tasks = []
    for query in queries:
        scrapper = Scrapper(loader, prod_scrapper, max_attempts=max_retries)
        asyncio.create_task(scrapper.search(make_request_path(query)))
        t = asyncio.create_task(scrapper.done())
        tasks.append(t)

    await asyncio.gather(*tasks)
    await loader.stop()
    exporter.save(filename, delimiter=";")



if __name__ == '__main__':
    asyncio.run(main())
