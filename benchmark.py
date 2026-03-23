import time

def benchmark():
    start = time.perf_counter_ns()
    s = 0
    for i in range(100000000):
        if i % 2 == 0:
            s += i
        else:
            s -= i
    end = time.perf_counter_ns()
    print("Python Süresi (100M complex loop):", (end - start) / 1000000, "ms")
    print("Sonuç:", s)

if __name__ == "__main__":
    benchmark()
