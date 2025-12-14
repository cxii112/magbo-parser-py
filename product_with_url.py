from dataclasses import dataclass
from product_parse import Product

@dataclass
class ProductWithURL(Product):
    url: str
