import time
import random

def tulis_log(pesan):
    waktu = time.strftime("%H:%M:%S")
    baris = f"[{waktu}] {pesan}\n"
    print(baris.strip())
    with open("server.log", "a") as f:
        f.write(baris)

tulis_log("INFO: Toko Server berhasil menyala dan melayani pembeli.")

hitung = 1
while True:
    time.sleep(3)
    # 15% kemungkinan error acak per transaksi (atau hapus bagian if ini jika ingin aman terus)
    if random.random() < 0.15:
        tulis_log("CRITICAL: OutOfMemoryError - Layanan Toko Server CRASH dan berhenti total!")
        break
    
    tulis_log(f"INFO: Transaksi #{hitung} berhasil diproses.")
    hitung += 1