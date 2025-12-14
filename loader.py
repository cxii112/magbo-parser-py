import asyncio
import logging
import aiohttp
from aiohttp.client import ClientSession


class GetError(Exception):
    pass

class Loader:
    """
    Класс для конкурентной загрузки ресурсов
    """

    def __init__(self, base_url: str, max_concurrent: int = 50):
        """
        Parameters
        ----------
        base_url : str
            ссылка на сайт
        max_concurrent : int
            максимальное количество конкурентных подключений (по умолчанию 50)
        """

        self._base_url = base_url
        self._sem = asyncio.Semaphore(max_concurrent)
        self._session = aiohttp.ClientSession(base_url)

    async def load(self, url: str):
        """
        Начинает загрузку ресурса. Возвращает асинхронную функцию,
        которая обрабатывает статус и возвращает текстовое представление ответа.
        """

        sub_url = url.replace(self._base_url, "")
        logging.debug(f"loading {url}")
        async with self._sem:
            respCtx = self._session.get(sub_url)

            async def waiter():
                """
                Ожидает завершения запроса и возвращает текстовое представление результата.
                """

                logging.debug(f"waiting {sub_url}")
                resp = await respCtx
                if resp.status != 200:
                    raise GetError(resp.status)
                logging.debug(f"reading {sub_url}")
                return await resp.text("utf-8")

            return waiter

    async def stop(self):
        await self._session.close()
