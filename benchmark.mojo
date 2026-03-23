import time

def main():
    var start = time.perf_counter_ns()
    var s: Int = 0
    # Modulo ekleyerek derleyicinin döngüyü tamamen yok etmesini engellemeye çalışalım
    for i in range(100000000):
        if i % 2 == 0:
            s += i
        else:
            s -= i
    var end = time.perf_counter_ns()
    print("Mojo Süresi (100M complex loop):", (end - start) / 1000000, "ms")
    print("Sonuç:", s)
