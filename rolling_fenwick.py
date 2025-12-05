"""
A Rolling Fenwick Window module.

Provides:
 - Async Fenwick-backed rolling window (keeps original async method signatures)
 - Sync wrapper for low-latency usage
 - Optional C++ backend (fenwick_cpp) if compiled
 - Batch updates, variance, EWMA, VWAP, and streaming adapters
"""

from __future__ import annotations
from typing import Optional, Iterable
import threading
import importlib

_has_cpp = False
try:
    fenwick_cpp = importlib.import_module("fenwick_cpp")
    _has_cpp = True
except Exception:
    fenwick_cpp = None


class AsyncFenwickTreeRollingWindow:

    def __init__(self, size: int, use_array: bool = False, backend: str = 'auto'):
        if size <= 0:
            raise ValueError("size must be > 0")

        self.size = size
        self.tree = [0.0] * (size + 1)
        self.window = [0.0] * size
        self.current_index = 0
        self.count = 0
        self._lock = threading.Lock()
        self.backend = backend

        self._cpp_fenwick = None
        if (backend == "cpp" or backend == "auto") and _has_cpp:
            try:
                self._cpp_fenwick = fenwick_cpp.Fenwick(self.size)
            except Exception:
                self._cpp_fenwick = None

    def _use_cpp(self) -> bool:
        return self._cpp_fenwick is not None

    def _add_py(self, idx: int, delta: float):
        while idx <= self.size:
            self.tree[idx] += delta
            idx += idx & -idx

    def _prefix_sum_py(self, idx: int):
        total = 0.0
        while idx > 0:
            total += self.tree[idx]
            idx -= idx & -idx
        return total

    async def update(self, value: float) -> None:
        with self._lock:
            pos = self.current_index
            old = self.window[pos]
            self.window[pos] = value
            delta = value - old

            if delta != 0.0:
                if self._use_cpp():
                    self._cpp_fenwick.add(pos + 1, delta)
                else:
                    self._add_py(pos + 1, delta)

            self.current_index = (pos + 1) % self.size
            if self.count < self.size:
                self.count += 1

    async def update_batch(self, values: Iterable[float]) -> None:
        """
        Prevents deadlocks and ensures event-loop progress.
        """
        for v in values:
            await self.update(float(v))

    async def sum(self, upto: Optional[int] = None) -> float:
        with self._lock:
            if self.count == 0:
                return 0.0

            idx = self.size if upto is None else upto + 1
            if idx < 1 or idx > self.size:
                raise IndexError("upto out of range")

            if self._use_cpp():
                return self._cpp_fenwick.prefix_sum(idx)
            else:
                return self._prefix_sum_py(idx)

    async def query(self, index: int) -> float:
        if not (0 <= index < self.size):
            raise IndexError("index out of range")
        with self._lock:
            return float(self.window[index])

    async def moving_average(self) -> float:
        s = await self.sum()
        return s / self.count if self.count > 0 else 0.0

    async def variance(self) -> float:
        if self.count == 0:
            return 0.0

        mean = (await self.sum()) / self.count
        total = 0.0

        with self._lock:
            for i in range(self.count):
                diff = self.window[i] - mean
                total += diff * diff

        return total / self.count

    async def ewma(self, alpha: float = 0.2) -> float:
        if self.count == 0:
            return 0.0

        with self._lock:
            start = (self.current_index - self.count) % self.size
            ewma = self.window[start]

            for k in range(1, self.count):
                v = self.window[(start + k) % self.size]
                ewma = alpha * v + (1 - alpha) * ewma

        return ewma

    async def vwap(self, prices: Iterable[float], volumes: Iterable[float]) -> float:
        prices = list(prices)
        volumes = list(volumes)

        if len(prices) != len(volumes):
            raise ValueError("Prices and volumes length mismatch")

        total_pv = sum(p * v for p, v in zip(prices, volumes))
        total_v = sum(volumes)
        return total_pv / total_v if total_v else 0.0

    def snapshot(self) -> dict:
        return {
            "size": self.size,
            "window": list(self.window),
            "count": self.count,
            "idx": self.current_index,
            "backend_cpp": self._use_cpp(),
        }

class FenwickRollingWindowSync:
    ##Pure synchronous wrapper — no asyncio calls.

    def __init__(self, size: int, backend: str = 'auto'):
        self._impl = AsyncFenwickTreeRollingWindow(size, backend=backend)
        self._lock = self._impl._lock

    def update(self, value: float) -> None:
        with self._lock:
            pos = self._impl.current_index
            old = self._impl.window[pos]
            self._impl.window[pos] = float(value)
            delta = value - old

            if delta != 0.0:
                if self._impl._use_cpp():
                    self._impl._cpp_fenwick.add(pos + 1, delta)
                else:
                    self._impl._add_py(pos + 1, delta)

            self._impl.current_index = (pos + 1) % self._impl.size
            if self._impl.count < self._impl.size:
                self._impl.count += 1

    def update_batch(self, values: Iterable[float]) -> None:
        with self._lock:
            for v in values:
                pos = self._impl.current_index
                old = self._impl.window[pos]
                self._impl.window[pos] = float(v)
                delta = v - old

                if delta != 0.0:
                    if self._impl._use_cpp():
                        self._impl._cpp_fenwick.add(pos + 1, delta)
                    else:
                        self._impl._add_py(pos + 1, delta)

                self._impl.current_index = (pos + 1) % self._impl.size
                if self._impl.count < self._impl.size:
                    self._impl.count += 1

    def sum(self, upto: Optional[int] = None) -> float:
        if upto is None:
            idx = self._impl.size
        else:
            idx = upto + 1

        if self._impl._use_cpp():
            return self._impl._cpp_fenwick.prefix_sum(idx)
        else:
            return self._impl._prefix_sum_py(idx)

    def moving_average(self) -> float:
        s = self.sum()
        return s / self._impl.count if self._impl.count > 0 else 0.0

    def snapshot(self) -> dict:
        return self._impl.snapshot()