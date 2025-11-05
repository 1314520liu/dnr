"""随机控制模块：提供可重现的随机数工具函数。"""
from __future__ import annotations

import hashlib
import random
from typing import Iterable, List, Optional, Sequence, TypeVar


T = TypeVar("T")


def _normalize_seed(seed: Optional[int | str], default: int) -> int:
    """将随机种子规范化为整数。

    支持整数与字符串种子，字符串通过哈希派生为稳定的整数值。
    :param seed: 随机种子，整数或字符串。
    :param default: 未提供种子时的默认值。
    :return: 规范化后的整数种子。
    """
    if seed is None:
        return default
    if isinstance(seed, int):
        return seed
    # Derive deterministic int from string
    h = hashlib.sha256(seed.encode("utf-8")).hexdigest()
    return int(h[:8], 16)


class RandomController:
    """受控随机数生成器。

    提供轻量的抖动、洗牌与采样能力，确保在给定种子下结果可重现。
    """
    def __init__(self, seed: int | str | None, default: int = 42) -> None:
        self.seed = _normalize_seed(seed, default)
        self._rng = random.Random(self.seed)

    def jitter(self, base: float, scale: float = 0.01) -> float:
        """对基值进行左右范围的随机抖动。

        :param base: 基础数值。
        :param scale: 抖动幅度（最大偏移量）。
        :return: 抖动后的数值。
        """
        return base + (self._rng.random() - 0.5) * 2 * scale

    def shuffle(self, seq: List[T]) -> None:
        """原地打乱列表顺序。"""
        self._rng.shuffle(seq)

    def choice(self, seq: Sequence[T]) -> T:
        """从序列中选择一个元素。"""
        return self._rng.choice(seq)

    def randint(self, a: int, b: int) -> int:
        """返回区间 [a, b] 的随机整数。"""
        return self._rng.randint(a, b)