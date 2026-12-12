import flyte

from utils.collateral_product_fee import COLLATERAL_PER_MW, resolve_product
from utils.image import SRC_DIR, image

env = flyte.TaskEnvironment(name="collateral", image=image)


@env.task
def collateral_product_money(product: str, mw: float) -> float:
    if mw < 0:
        raise ValueError(f"mw 不可為負數: {mw}")
    return COLLATERAL_PER_MW[resolve_product(product)] * mw


if __name__ == "__main__":
    flyte.init(root_dir=SRC_DIR)
    print(flyte.run(collateral_product_money, product="dreg", mw=10.0).outputs())
