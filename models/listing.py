from dataclasses import dataclass


@dataclass
class Listing:
    address: str
    price: int
    floor_area: int | None = None
    bedrooms: int | None = None
    energy_label: str | None = None
