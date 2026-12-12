COLLATERAL_PER_MW: dict[str, float] = {
    "調頻備轉容量": 197100.0,
    "電能移轉複合動態調節備轉容量": 197100.0,
    "即時備轉容量": 153300.0,
    "補充備轉容量": 109500.0,
}

PRODUCT_ALIASES: dict[str, str] = {
    "dreg": "調頻備轉容量",
    "edreg": "電能移轉複合動態調節備轉容量",
    "sr": "即時備轉容量",
    "sup": "補充備轉容量",
}


def resolve_product(product: str) -> str:
    name = product.strip()
    name = PRODUCT_ALIASES.get(name.lower(), name)
    if name not in COLLATERAL_PER_MW:
        supported = list(COLLATERAL_PER_MW) + list(PRODUCT_ALIASES)
        raise ValueError(f"未知的產品名稱: {product!r}，支援: {supported}")
    return name
