from dataclasses import dataclass
from bs4 import BeautifulSoup, Tag


@dataclass
class Product:
    name: str
    price: int
    discount_price: int
    in_stock: bool
    art: str
    producer: str


def parse_product(html: str):
    """
    Парсит страницу продукта.
    Возвращает данные продукта.
    """

    soup = BeautifulSoup(html, 'lxml')

    title_html = soup.find('h1', id='pagetitle')
    if title_html is None:
        raise ParseError("отсутствует название")

    title = title_html.getText()

    discount_html = soup.select_one('.prices-wrapper > .price.font-bold > .price_value_block > .price_value')
    discount = None
    if discount_html is None:
        raise ParseError("отсутствует цена")

    text = discount_html.getText()
    try:
        discount = int(text.replace(' ', ''))
    except ValueError:
        raise ParseError(f"{text} не является числом")

    price_html = soup.select_one('.prices-wrapper > .price.discount > .discount.values_wrapper > .price_value')
    price = None
    if price_html is not None:
        text = price_html.getText()
        try:
            price = int(text.replace(' ', ''))
        except ValueError:
            raise ParseError(f"{text} не является числом")
    else:
        price = discount

    in_stock = False if soup.select_one('.item-stock > span.icon.stock') is None else True

    table_html = soup.select_one('.wrapper_inner #props table.props_list > tbody')
    if table_html is None:
        raise ParseError('отсутствует таблица характеристик')

    art, producer = parse_props_table_body(table_html)

    return Product(name=title, price=price, discount_price=discount, in_stock=in_stock, art=art, producer=producer)


def parse_props_table_body(table_html: Tag):
    """
    Парсит характеристики таблицы.
    """

    art = None
    producer = None

    rows_html = table_html.select('tr')
    for row_html in rows_html:
        head = row_html.select_one('td.char_name > .props_item > .js-prop-title[itemprop="name"]')
        value = row_html.select_one('td.char_value')
        if head is None or value is None:
            continue

        if head.getText() == 'Артикул':
            art_html = value.select_one('.js-prop-value[itemprop="value"]')
            art = None if art_html is None else art_html.getText()
        elif head.getText() == 'Производитель':
            producer_html = value.select_one('.js-prop-value[itemprop="value"] > a')
            producer = None if producer_html is None else producer_html.getText()

    if art is None:
        raise ParseError('отсутствует артикул')

    if producer is None:
        raise ParseError('отсутствует производитель')

    art = art.replace('\n', '').replace('\t', '')
    producer = producer.replace('\n', '').replace('\t', '')
    return art, producer


class ParseError(Exception):
    pass
