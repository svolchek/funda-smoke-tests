from models.price_range import PriceRange

PRICE_BOUNDARIES = [
    PriceRange(min="100000", max="500000", should_show_error=False),
    PriceRange(min="0",      max="",       should_show_error=False),
    PriceRange(min="",       max="1000000", should_show_error=False),
    PriceRange(min="500000", max="100000", should_show_error=True),
]
