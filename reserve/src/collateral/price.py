import flyte

from utils.collateral_product_fee import COLLATERAL_RATE, FIXED_AMOUNT_PER_MW
from utils.image import SRC_DIR, image

env = flyte.TaskEnvironment(name="reserve_collateral", image=image)


@env.task
def collateral_product_money(mw: float) -> float:
    if mw < 0:
        raise ValueError(f"mw 不可為負數: {mw}")
    return mw * FIXED_AMOUNT_PER_MW * COLLATERAL_RATE


if __name__ == "__main__":
    flyte.init(root_dir=SRC_DIR)
    print(flyte.run(collateral_product_money, mw=10.0).outputs())
