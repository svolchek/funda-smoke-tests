from dataclasses import dataclass


@dataclass
class PriceRange:
    min: str
    max: str
    should_show_error: bool
