from std.time import perf_counter_ns

def main():
    comptime limit = 100000000
    var start = perf_counter_ns()

    var s: Int = 0
    for i in range(limit):
        if i % 2 == 0:
            s += i
        else:
            s -= i

    var end = perf_counter_ns()
    var duration = Float64(end - start) / 1_000_000
    print("Mojo Süresi (100M complex loop):", duration, "ms")
    print("Sonuç:", s)
