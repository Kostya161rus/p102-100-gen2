import time
import torch


def bench_gpu(idx: int, size_mb: int = 256, iters: int = 30):
    torch.cuda.set_device(idx)
    name = torch.cuda.get_device_name(idx)

    n = size_mb * 1024 * 1024 // 4  # float32
    cpu = torch.empty(n, dtype=torch.float32, pin_memory=True)
    gpu = torch.empty(n, dtype=torch.float32, device=f"cuda:{idx}")

    # Прогрев
    for _ in range(3):
        gpu.copy_(cpu, non_blocking=True)
        cpu.copy_(gpu, non_blocking=True)
    torch.cuda.synchronize(idx)

    # Host -> Device
    t0 = time.perf_counter()
    for _ in range(iters):
        gpu.copy_(cpu, non_blocking=True)
    torch.cuda.synchronize(idx)
    h2d = (size_mb * iters) / (time.perf_counter() - t0) / 1024.0

    # Device -> Host
    t0 = time.perf_counter()
    for _ in range(iters):
        cpu.copy_(gpu, non_blocking=True)
    torch.cuda.synchronize(idx)
    d2h = (size_mb * iters) / (time.perf_counter() - t0) / 1024.0

    print(f"[{idx}] {name:<25} H2D: {h2d:6.2f} GiB/s | D2H: {d2h:6.2f} GiB/s")

    del cpu, gpu
    torch.cuda.empty_cache()


if __name__ == "__main__":
    for i in range(torch.cuda.device_count()):
        try:
            bench_gpu(i)
        except Exception as e:
            print(f"[{i}] Ошибка: {e}")
