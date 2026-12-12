import asyncio
from typing import List

import flyte

from utils.image import SRC_DIR, image
from utils.participation_fee import (
    CAPACITY_FEE_PER_MW,
    COMMUNICATION_FEE_PER_TRADER,
    RESOURCE_FEE_PER_RESOURCE,
)

env = flyte.TaskEnvironment(name="participation_fee", image=image)


def system_usage_fee(mw: float) -> float:
    if mw < 0:
        raise ValueError(f"mw 不可為負數: {mw}")
    return COMMUNICATION_FEE_PER_TRADER + CAPACITY_FEE_PER_MW * mw


def operation_management_fee(resources: int) -> float:
    if resources < 0:
        raise ValueError(f"resources 不可為負數: {resources}")
    return RESOURCE_FEE_PER_RESOURCE * resources


@env.task
async def participation_fee_trader(
    mw_each_month: List[float], resources_each_month: List[int]
) -> float:
    if len(mw_each_month) != len(resources_each_month):
        raise ValueError(
            f"mw_each_month 與 resources_each_month 長度不同: {len(mw_each_month)} != {len(resources_each_month)}"
        )
    return sum(
        system_usage_fee(mw) + operation_management_fee(r)
        for mw, r in zip(mw_each_month, resources_each_month)
    )


@env.task
async def participation_fee_traders(
    mw_each_month: List[List[float]], resources_each_month: List[List[int]]
) -> List[float]:
    if len(mw_each_month) != len(resources_each_month):
        raise ValueError(
            f"mw_each_month 與 resources_each_month 的 trader 數不同: {len(mw_each_month)} != {len(resources_each_month)}"
        )
    return list(
        await asyncio.gather(
            *(
                participation_fee_trader(mw_each_month=m, resources_each_month=r)
                for m, r in zip(mw_each_month, resources_each_month)
            )
        )
    )


if __name__ == "__main__":
    flyte.init(root_dir=SRC_DIR)
    print(
        flyte.run(
            participation_fee_traders,
            mw_each_month=[[10.0, 12.0, 8.0], [5.0, 5.0, 0.0]],
            resources_each_month=[[3, 3, 2], [1, 2, 0]],
        ).outputs()
    )
