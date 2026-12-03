"""
Demonstrate sequential vs concurrent device probe calls using asyncio.

This script probes three device IDs sequentially, then concurrently,
to show how asyncio.gather() can reduce total wait time.
"""

import asyncio
import time
from app.services.probe import simulate_device_probe


async def main():
    device_ids = ["RTR-101", "SW-102", "SRV-103"]
    
    print("=" * 60)
    print("Sequential Device Probe Demo")
    print("=" * 60)
    
    # Sequential probe
    start_seq = time.perf_counter()
    sequential_results = []
    for device_id in device_ids:
        result = await simulate_device_probe(device_id)
        sequential_results.append(result)
        print(f"  Probed {device_id}: {result}")
    
    elapsed_seq = time.perf_counter() - start_seq
    print(f"\nSequential elapsed time: {elapsed_seq:.3f} seconds")
    print(f"Results: {len(sequential_results)} devices probed\n")
    
    print("=" * 60)
    print("Concurrent Device Probe Demo")
    print("=" * 60)
    
    # Concurrent probe
    start_conc = time.perf_counter()
    concurrent_results = await asyncio.gather(
        *[simulate_device_probe(device_id) for device_id in device_ids]
    )
    
    for result in concurrent_results:
        print(f"  Probed {result['device_id']}: {result}")
    
    elapsed_conc = time.perf_counter() - start_conc
    print(f"\nConcurrent elapsed time: {elapsed_conc:.3f} seconds")
    print(f"Results: {len(concurrent_results)} devices probed\n")
    
    print("=" * 60)
    print("Summary")
    print("=" * 60)
    print(f"Sequential: {elapsed_seq:.3f}s | Concurrent: {elapsed_conc:.3f}s")
    print(f"Time saved: {elapsed_seq - elapsed_conc:.3f}s ({((elapsed_seq - elapsed_conc) / elapsed_seq * 100):.1f}%)")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(main())
