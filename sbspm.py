import flyte
from typing import List

DEFAULT_BASE_FREQUENCY = 60.0
HOURLY_DATA_COUNT = 3600

env = flyte.TaskEnvironment(name="my_env")

@env.task
def expect_dreg_ratio(
    f: float,
    w: float,
    base_f: float = DEFAULT_BASE_FREQUENCY,
) -> float:
    df = f - base_f

    if df <= -0.25:
        return 1.0
    if df < -0.14:
        return 1.0 - (df + 0.25) / 0.11 * 0.48
    if df < -0.02:
        return 0.52 - (df + 0.14) / 0.12 * 0.43
    if df <= 0.02:
        return 0.09 if w > 0 else -0.09 if w < 0 else 0.0
    if df < 0.14:
        return -0.09 - (df - 0.02) / 0.12 * 0.43
    if df < 0.25:
        return -0.52 - (df - 0.14) / 0.11 * 0.48
    return -1.0


@env.task
def dreg_quality(
    f: float,
    w: float,
    capacity: float,
    base_f: float = DEFAULT_BASE_FREQUENCY,
) -> int:
    actual = w / capacity

    # ±0.02 Hz 為 ±9% 彈性調整區
    if abs(f - base_f) <= 0.02 and abs(actual) <= 0.09:
        return 100

    expected = expect_dreg_ratio(base_f=base_f, f=f, w=w)
    return round(
        max(0.0, 100.0 - abs(actual - expected) * 100.0)
    )


@env.task
def dreg_sbspm_second(
    last_second_f: List[float],
    last_second_frequency: List[float],
    currnet_total_w: List[float],
    capacity: float,
) -> List[int]:
    lengths = {
        len(last_second_f),
        len(last_second_frequency),
        len(currnet_total_w),
    }
    if len(lengths) != 1:
        raise ValueError("frequency and power lists must have the same length")

    sbspm = [
        dreg_quality(
            base_f=base_f,
            f=frequency,
            w=total_w,
            capacity=capacity,
        )
        for frequency, base_f, total_w in zip(
            last_second_f,
            last_second_frequency,
            currnet_total_w,
        )
    ]

    return [
        max(sbspm[max(0, second - 3):second + 1])
        for second in range(len(sbspm))
    ]


@env.task
def dreg_sbspm_hour(
    last_second_f: List[float],
    last_second_frequency: List[float],
    currnet_total_w: List[float],
    capacity: float,
) -> int:
    second_sbspm = dreg_sbspm_second(
        last_second_f=last_second_f,
        last_second_frequency=last_second_frequency,
        currnet_total_w=currnet_total_w,
        capacity=capacity,
    )
    if len(second_sbspm) != HOURLY_DATA_COUNT:
        raise ValueError(
            f"hourly SBSPM requires exactly {HOURLY_DATA_COUNT} seconds"
        )

    return min(second_sbspm)
