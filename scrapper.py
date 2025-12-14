import asyncio
import logging
from loader import GetError, Loader
from product_parse import ParseError
from products_scrapper import ProductsScrapper
from search_parse import parse_search_page


def make_request_path(query: str):
    return f"/catalog/?q={query}&s=Найти"


class Scrapper:
    def __init__(self, loader: Loader, prod_scrapper: ProductsScrapper, max_attempts=10):
        self._loader = loader
        self._prod_scrapper = prod_scrapper
        self._tasks = []
        self._got_all_links = asyncio.Event()
        self._max_attemts = max_attempts

    async def search(self, request: str):
        logging.info(f"ищем {request}")
        url = request

        while url is not None:
            attempts = self._max_attemts
            wait_time = 1000
            while attempts > 0:
                page = None
                try:
                    waiter = await self._loader.load(url)
                    page = await waiter()
                    logging.debug(f"loaded {url}")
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

                links, next_page = parse_search_page(page)
                logging.info(f"найдено {len(links)} новых ссылок")
                logging.debug(f"next page {next_page}")

                for link in links:
                    task = asyncio.create_task(self._prod_scrapper.scrape(link))
                    self._tasks.append(task)

                url = next_page
                break

        self._got_all_links.set()

    async def done(self):
        await self._got_all_links.wait()
        logging.debug("all tasks added, waiting...")
        await asyncio.gather(*self._tasks)
        logging.info("все данные собраны")
