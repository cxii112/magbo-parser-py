from bs4 import BeautifulSoup, ResultSet, Tag

def parse_search_page(html: str):
    soup = BeautifulSoup(html, 'lxml')

    links = parse_catalog_items(soup.select('.catalog_item .item_info .item-title a'))
    next_url = parse_navigation(soup.select_one('.nums'))

    return links, next_url


def parse_catalog_items(items: ResultSet[Tag])-> list[str]:
    if len(items) == 0:
        return []

    links = []
    for item in items:
        link = str(item.attrs["href"])
        links.append(link)

    return links


def parse_navigation(nums: Tag | None):
    if nums is None:
        return None

    cur = nums.select_one('span.cur')
    if cur is None:
        return None

    next = cur.find_next_sibling()
    if next is None:
        return None

    href = str(next.attrs["href"])

    return href
