import asyncio
import math
from rolling_fenwick import AsyncFenwickTreeRollingWindow, FenwickRollingWindowSync

def test_basic_python_backend():
    async def coro():
        w = AsyncFenwickTreeRollingWindow(5, backend='python')
        await w.update(10.0)
        await w.update(20.0)
        await w.update(30.0)
        s = await w.sum()

        assert math.isclose(s, 60.0, rel_tol=1e-9)
        assert w.count == 3

    asyncio.run(coro())

def test_wraparound_eviction_python():
    async def coro():
        w = AsyncFenwickTreeRollingWindow(3, backend='python')
        await w.update(1.0)
        await w.update(2.0)
        await w.update(3.0)

        assert math.isclose(await w.sum(), 6.0)
        await w.update(10.0)

        assert math.isclose(await w.sum(), 15.0)

    asyncio.run(coro())

def test_batch_update_and_stats():
    async def coro():
        w = AsyncFenwickTreeRollingWindow(4, backend='python')
        await w.update_batch([1.0, 2.0, 3.0, 4.0])
        assert math.isclose(await w.sum(), 10.0)

        ma = await w.moving_average()
        assert math.isclose(ma, 2.5)

        var = await w.variance()
        assert math.isclose(var, 1.25)

    asyncio.run(coro())

def test_sync_wrapper():
    w = FenwickRollingWindowSync(5, backend='python')
    
    w.update_batch([5,6,7])
    assert math.isclose(w.sum(), 18.0)