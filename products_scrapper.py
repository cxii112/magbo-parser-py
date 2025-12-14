import asyncio
import logging
from exporter import Exporter
from loader import GetError, Loader
from product_with_url import ProductWithURL
from product_parse import ParseError, parse_product
from test_exporter import TestExporter


class ProductsScrapper:
    def __init__(self, loader: Loader, exporter: Exporter, max_attempts=10):
        self._loader = loader
        self._exporter = exporter
        self._max_attempts = max_attempts

    async def scrape(self, url: str):
        logging.debug(f"scraping {url}")
        attempts = self._max_attempts
        wait_time = 1000
        while attempts > 0:
            page_loader = await self._loader.load(url)
            page = None
            try:
                page = await page_loader()
                logging.debug(f"loaded {url}")
                prod = parse_product(page)
                logging.debug(f"parsed {url}")
                product = ProductWithURL(
                    url=url,
                    name=prod.name,
                    price=prod.price,
                    discount_price=prod.discount_price,
                    art=prod.art,
                    producer=prod.producer,
                    in_stock=prod.in_stock
                )
                return asyncio.create_task(self._exporter.add(product))

            except GetError as ge:
                logging.debug(f"error {ge}")
                logging.warning(f"can't load page {url}, reason={ge}")
                attempts -= 1
                logging.warning(f"attempts left {attempts}")
                await asyncio.sleep(wait_time/1000)
                wait_time += 1000
                continue
            except ParseError as pe:
                logging.debug(f"error {pe}")
                logging.warning(f"can't parse page {url}, reason={pe}")
                attempts -= 1
                logging.warning(f"attempts left {attempts}")
                await asyncio.sleep(wait_time/1000)
                wait_time += 1000
                continue
