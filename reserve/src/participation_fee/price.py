import asyncio
from typing import List

import flyte

from utils.image import SRC_DIR, image
from utils.participation_fee import SYSTEM_USAGE_FEE_PER_MW_PER_YEAR

env = flyte.TaskEnvironment(name="reserve_participation_fee", image=image)


def system_usage_fee(mw: float) -> float:
    if mw < 0:
        raise ValueError(f"mw 不可為負數: {mw}")
    return SYSTEM_USAGE_FEE_PER_MW_PER_YEAR * mw


@env.task
async def participation_fee_trader(mw_each_year: List[float]) -> float:
    return sum(system_usage_fee(mw) for mw in mw_each_year)


@env.task
async def participation_fee_traders(mw_each_year: List[List[float]]) -> List[float]:
    return list(
        await asyncio.gather(
            *(participation_fee_trader(mw_each_year=m) for m in mw_each_year)
        )
    )


if __name__ == "__main__":
    flyte.init(root_dir=SRC_DIR)
    print(
        flyte.run(
            participation_fee_traders,
            mw_each_year=[[10.0, 12.0], [5.0]],
        ).outputs()
    )
