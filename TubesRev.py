"""
MAZE SOLVER - Perbandingan BFS, DFS, dan A*
Tugas Besar Pengantar Kecerdasan Artifisial - Kelompok 8-A

Cara pakai:
    pip install pygame
    python Tubes.py

Kontrol:
    1 / 2 / 3          = pilih skenario (tiap skenario punya 5 peta acak)
    (tiap tekan nomor skenario (juga nomor yang sama), peta di layar berganti acak dari 5 peta;
     rata-rata 50 percobaan acak dari 5 peta itu dicetak di terminal; hasilnya tetap)
    B / D / A          = tampilkan animasi BFS / DFS / A*
    R                  = putar animasi dari awal (default: hasil langsung tampil)
    PANAH ATAS / BAWAH = percepat / perlambat animasi
    ESC                = keluar
"""

import heapq
import random
import time
from collections import deque

import pygame

# ---------------------------------------------------------------------
# PETA (isi grid: 0 = dinding, angka lain = biaya melewati petak)
# ---------------------------------------------------------------------

ARAH = [(-1, 0), (0, 1), (1, 0), (0, -1)]  # atas, kanan, bawah, kiri

# Tiap skenario punya 5 peta acak. Seed dibuat tetap supaya hasil pengujian bisa
# diulang dan dilaporkan. Ganti angkanya kalau ingin kumpulan peta yang lain.
JUMLAH_PETA = 5
SEED_1 = [417, 902, 138, 655, 273]
SEED_2 = [181, 764, 329, 508, 946]
SEED_3 = [33, 871, 214, 590, 667]

# Daerah biaya mahal untuk peta labirin: (baris awal, baris akhir, kolom awal, kolom akhir, biaya)
DAERAH_2 = [(1, 30, 10, 13, 3), (1, 30, 20, 23, 5), (14, 17, 1, 30, 3)]
DAERAH_3 = [(1, 40, 10, 14, 3), (1, 40, 28, 32, 5), (10, 14, 1, 40, 5),
            (26, 30, 1, 40, 3), (18, 22, 1, 40, 3)]


def buat_labirin_dfs(baris, kolom, seed, lubang, start, goal):
    # Skenario 1: labirin kecil dengan sedikit jalur alternatif. Syarat skenario ini:
    # DFS harus memeriksa simpul paling sedikit (peta yang tidak memenuhi dibuang).
    rnd = random.Random(seed)
    while True:
        grid = [[0] * kolom for _ in range(baris)]
        grid[1][1] = 1
        tumpukan = [(1, 1)]
        while tumpukan:
            r, c = tumpukan[-1]
            pilihan = []
            for dr, dc in ARAH:
                nr, nc = r + 2 * dr, c + 2 * dc
                if 0 < nr < baris - 1 and 0 < nc < kolom - 1 and grid[nr][nc] == 0:
                    pilihan.append((nr, nc, dr, dc))
            if pilihan:
                nr, nc, dr, dc = rnd.choice(pilihan)
                grid[r + dr][c + dc] = 1
                grid[nr][nc] = 1
                tumpukan.append((nr, nc))
            else:
                tumpukan.pop()
        for _ in range(lubang):
            r = rnd.randint(1, baris - 2)
            c = rnd.randint(1, kolom - 2)
            if (r + c) % 2 == 1:
                grid[r][c] = 1
        n_bfs = len(bfs(grid, start, goal)[0])
        n_dfs = len(dfs(grid, start, goal)[0])
        n_astar = len(a_star(grid, start, goal)[0])
        if n_dfs < 0.7 * n_bfs and n_dfs < 0.7 * n_astar:
            return grid, start, goal


def buat_peta(n, seed, lubang, daerah, start, goal):
    rnd = random.Random(seed)
    grid = [[0] * n for _ in range(n)]
    grid[1][1] = 1
    tumpukan = [(1, 1)]
    while tumpukan:
        r, c = tumpukan[-1]
        pilihan = []
        for dr, dc in ARAH:
            nr, nc = r + 2 * dr, c + 2 * dc
            if 0 < nr < n - 1 and 0 < nc < n - 1 and grid[nr][nc] == 0:
                pilihan.append((nr, nc, dr, dc))
        if pilihan:
            nr, nc, dr, dc = rnd.choice(pilihan)
            grid[r + dr][c + dc] = 1
            grid[nr][nc] = 1
            tumpukan.append((nr, nc))
        else:
            tumpukan.pop()
    # bolongi beberapa dinding supaya ada lebih dari satu jalur
    for _ in range(lubang):
        r = rnd.randint(1, n - 2)
        c = rnd.randint(1, n - 2)
        if (r + c) % 2 == 1:
            grid[r][c] = 1
    for r1, r2, c1, c2, biaya in daerah:
        for r in range(r1, r2):
            for c in range(c1, c2):
                if grid[r][c] != 0:
                    grid[r][c] = biaya
    return grid, start, goal


# (judul, fungsi pembuat peta berdasarkan seed, daftar seed)
SKENARIO = {
    1: ("Skenario 1 - Labirin Sederhana",
        lambda s: buat_labirin_dfs(15, 25, s, 4, (13, 1), (1, 23)), SEED_1),
    2: ("Skenario 2 - Banyak Jalan Buntu",
        lambda s: buat_peta(31, s, 12, DAERAH_2, (1, 29), (29, 1)), SEED_2),
    3: ("Skenario 3 - Kompleks / Skala Luas",
        lambda s: buat_peta(41, s, 200, DAERAH_3, (1, 39), (39, 1)), SEED_3),
}


# ---------------------------------------------------------------------
# ALGORITMA (hasil: urutan petak yang diperiksa, peta induk / None)
# ---------------------------------------------------------------------

def tetangga(grid, posisi):
    r, c = posisi
    hasil = []
    for dr, dc in ARAH:
        nr, nc = r + dr, c + dc
        if 0 <= nr < len(grid) and 0 <= nc < len(grid[0]) and grid[nr][nc] != 0:
            hasil.append((nr, nc))
    return hasil


def susun_jalur(induk, goal):
    jalur = []
    posisi = goal
    while posisi is not None:
        jalur.append(posisi)
        posisi = induk[posisi]
    jalur.reverse()
    return jalur


def bfs(grid, start, goal):
    antrean = deque([start])
    induk = {start: None}
    urutan = []
    while antrean:
        sekarang = antrean.popleft()
        urutan.append(sekarang)
        if sekarang == goal:
            return urutan, induk
        for t in tetangga(grid, sekarang):
            if t not in induk:
                induk[t] = sekarang
                antrean.append(t)
    return urutan, None


def dfs(grid, start, goal):
    tumpukan = [(start, None)]  # (petak, petak asal)
    induk = {}
    urutan = []
    while tumpukan:
        sekarang, asal = tumpukan.pop()
        if sekarang in induk:
            continue
        induk[sekarang] = asal
        urutan.append(sekarang)
        if sekarang == goal:
            return urutan, induk
        # dibalik supaya yang dicoba pertama: atas, kanan, bawah, kiri
        for t in reversed(tetangga(grid, sekarang)):
            if t not in induk:
                tumpukan.append((t, sekarang))
    return urutan, None


def manhattan(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def a_star(grid, start, goal):
    # f = g + h; g = total biaya dari start, h = jarak Manhattan ke goal
    antrean = [(manhattan(start, goal), start)]
    g = {start: 0}
    induk = {start: None}
    selesai = set()
    urutan = []
    while antrean:
        _, sekarang = heapq.heappop(antrean)
        if sekarang in selesai:
            continue
        selesai.add(sekarang)
        urutan.append(sekarang)
        if sekarang == goal:
            return urutan, induk
        for t in tetangga(grid, sekarang):
            g_baru = g[sekarang] + grid[t[0]][t[1]]
            if t not in g or g_baru < g[t]:
                g[t] = g_baru
                induk[t] = sekarang
                heapq.heappush(antrean, (g_baru + manhattan(t, goal), t))
    return urutan, None


# ---------------------------------------------------------------------
# PENGUKURAN METRIK
# ---------------------------------------------------------------------

ULANG = 50  # 50 percobaan per skenario, tiap percobaan memilih 1 dari 5 peta secara acak


def uji_algoritma(nama, fungsi, grid, start, goal, ulang):
    awal = time.perf_counter()
    for _ in range(ulang):
        urutan, induk = fungsi(grid, start, goal)
    waktu_ms = (time.perf_counter() - awal) * 1000 / ulang
    jalur = susun_jalur(induk, goal) if induk else []
    return {
        "nama": nama,
        "urutan": urutan,
        "jalur": jalur,
        "waktu_ms": waktu_ms,
        "simpul": len(urutan),
        "panjang": len(jalur) - 1,
        "biaya": sum(grid[r][c] for r, c in jalur[1:]),  # start tidak dihitung
    }


def uji_semua(grid, start, goal, ulang):
    return [
        uji_algoritma("BFS", bfs, grid, start, goal, ulang),
        uji_algoritma("DFS", dfs, grid, start, goal, ulang),
        uji_algoritma("A*", a_star, grid, start, goal, ulang),
    ]


def cetak_tabel(judul, hasil):
    print("\n=== " + judul + " ===")
    print(f"{'Algoritma':<10}{'Waktu (ms)':>12}{'Simpul':>10}{'Panjang':>10}{'Biaya':>8}")
    for h in hasil:
        print(f"{h['nama']:<10}{h['waktu_ms']:>12.4f}{h['simpul']:>10}{h['panjang']:>10}{h['biaya']:>8}")


_CACHE = {}
SEED_URUTAN = 2026  # seed untuk urutan pemilihan peta di 50 percobaan


def uji_skenario(n):
    # 50 percobaan; tiap percobaan memilih 1 dari 5 peta secara acak lalu menjalankan
    # BFS, DFS, A* satu kali di peta itu. Hasil 50 percobaan dirata-rata.
    # Urutan peta memakai seed tetap dan hasilnya disimpan, jadi tabel di terminal
    # selalu sama setiap nomor skenario ditekan (waktu hanya bergeser sedikit antar-eksekusi program).
    judul, buat, seeds = SKENARIO[n]
    if n not in _CACHE:
        peta = [buat(seed) for seed in seeds]
        rnd = random.Random(SEED_URUTAN + n)
        urutan = [rnd.randrange(JUMLAH_PETA) for _ in range(ULANG)]
        percobaan = []
        for k in urutan:
            grid, start, goal = peta[k]
            percobaan.append((k, uji_semua(grid, start, goal, 1)))
        # hasil tiap peta untuk ditampilkan di layar (ambil dari percobaan terakhir di peta itu)
        per_peta = {}
        for k, hasil in percobaan:
            per_peta[k] = hasil
        for k in range(JUMLAH_PETA):
            if k not in per_peta:
                per_peta[k] = uji_semua(*peta[k], 1)
        _CACHE[n] = (peta, per_peta, percobaan)
    peta, per_peta, percobaan = _CACHE[n]
    cetak_rata(judul, rata_rata([p[1] for p in percobaan]))
    return peta, per_peta


def rata_rata(daftar_hasil):
    # daftar_hasil: satu list hasil (BFS, DFS, A*) per percobaan
    rata = []
    for k in range(3):
        h = [hasil[k] for hasil in daftar_hasil]
        rata.append({
            "nama": h[0]["nama"],
            "waktu_ms": sum(x["waktu_ms"] for x in h) / len(h),
            "simpul": sum(x["simpul"] for x in h) / len(h),
            "panjang": sum(x["panjang"] for x in h) / len(h),
            "biaya": sum(x["biaya"] for x in h) / len(h),
        })
    return rata


def cetak_rata(judul, rata):
    print("\n=== %s | RATA-RATA %d PETA (%d percobaan, peta dipilih acak, urutan tetap) ===" % (judul, JUMLAH_PETA, ULANG))
    print(f"{'Algoritma':<10}{'Waktu (ms)':>12}{'Simpul':>10}{'Panjang':>10}{'Biaya':>8}")
    for h in rata:
        print(f"{h['nama']:<10}{h['waktu_ms']:>12.4f}{h['simpul']:>10.1f}{h['panjang']:>10.1f}{h['biaya']:>8.1f}")


# ---------------------------------------------------------------------
# TAMPILAN PYGAME (3 algoritma ditampilkan berdampingan di peta yang sama)
# ---------------------------------------------------------------------

LEBAR, TINGGI = 1380, 700
Y_PETA = 90
LEBAR_KOLOM = 430   # lebar area tiap peta
JARAK_KOLOM = 20
X_AWAL = 20

WARNA_LATAR = (30, 33, 40)
WARNA_TEKS = (230, 230, 230)
WARNA_ABU = (150, 150, 150)
WARNA_DINDING = (40, 44, 52)
WARNA_START = (46, 160, 67)
WARNA_GOAL = (220, 50, 47)
# warna tiap algoritma: (titik petak dikunjungi, kotak jalur yang diambil)
WARNA_ALGO = {
    "BFS": ((30, 90, 220), (70, 190, 255)),   # biru
    "DFS": ((140, 50, 210), (240, 70, 200)),  # ungu / magenta
    "A*": ((0, 150, 130), (255, 215, 0)),     # hijau tosca / kuning
}
WARNA_BIAYA = {1: (245, 245, 245), 3: (250, 215, 170), 5: (185, 140, 100)}


def kotak(layar, warna, x0, r, c, ukuran, jarak=0):
    x = x0 + c * ukuran + jarak
    y = Y_PETA + r * ukuran + jarak
    pygame.draw.rect(layar, warna, (x, y, ukuran - 2 * jarak, ukuran - 2 * jarak))


def gambar_peta(layar, grid, hasil, tampil, start, goal, ukuran, x0):
    w_titik, w_jalur = WARNA_ALGO[hasil["nama"]]
    dilihat = hasil["urutan"][:tampil]
    for r in range(len(grid)):
        for c in range(len(grid[0])):
            kotak(layar, WARNA_DINDING if grid[r][c] == 0 else WARNA_BIAYA[grid[r][c]], x0, r, c, ukuran)
    # petak yang dikunjungi = titik biru
    for r, c in dilihat:
        kotak(layar, w_titik, x0, r, c, ukuran, ukuran // 3)
    # jalur yang diambil = kotak kuning penuh, baru muncul setelah animasi selesai
    if tampil >= hasil["simpul"]:
        for r, c in hasil["jalur"]:
            kotak(layar, w_jalur, x0, r, c, ukuran)
    kotak(layar, WARNA_START, x0, *start, ukuran)
    kotak(layar, WARNA_GOAL, x0, *goal, ukuran)


def tulis(layar, font, teks, x, y, warna=WARNA_TEKS):
    layar.blit(font.render(teks, True, warna), (x, y))


def gambar_info(layar, font, h, tampil, x0, y):
    # info tiap algoritma, ditaruh di bawah petaknya
    tulis(layar, font, "Waktu: %.4f ms" % h["waktu_ms"], x0, y)
    tulis(layar, font, "Simpul diperiksa: %d / %d" % (tampil, h["simpul"]), x0, y + 26)
    if tampil >= h["simpul"]:
        tulis(layar, font, "Panjang: %d langkah" % h["panjang"], x0, y + 52)
        tulis(layar, font, "Biaya: %d" % h["biaya"], x0, y + 78)
    else:
        tulis(layar, font, "Mencari...", x0, y + 52, WARNA_ABU)


def gambar_legenda(layar, font, y):
    item = [(WARNA_START, "Start"), (WARNA_GOAL, "Goal"), (WARNA_DINDING, "Dinding"),
            (WARNA_BIAYA[1], "Biaya 1"), (WARNA_BIAYA[3], "Biaya 3"), (WARNA_BIAYA[5], "Biaya 5"),
            (WARNA_ALGO["BFS"][1], "BFS"), (WARNA_ALGO["DFS"][1], "DFS"), (WARNA_ALGO["A*"][1], "A*")]
    x = X_AWAL
    for warna, nama in item:
        pygame.draw.rect(layar, warna, (x, y, 16, 16))
        tulis(layar, font, nama, x + 24, y)
        x += 24 + font.size(nama)[0] + 28
    tulis(layar, font, "Titik kecil = petak dikunjungi, kotak penuh = jalur yang diambil", X_AWAL, y + 26, (170, 170, 170))


def main():
    pygame.init()
    layar = pygame.display.set_mode((LEBAR, TINGGI))
    pygame.display.set_caption("Maze Solver - BFS vs DFS vs A*")
    font = pygame.font.Font(None, 24)  # font bawaan pygame
    font_judul = pygame.font.Font(None, 30)
    jam = pygame.time.Clock()

    kecepatan = 3  # simpul yang dibuka per frame (sama untuk ketiga algoritma)
    skenario = 1
    peta_ke = 0
    tampil = 0
    semua = []
    grid = start = goal = None
    ukuran = 10

    def muat_skenario(n):
        nonlocal skenario, peta_ke, semua, tampil, grid, start, goal, ukuran
        skenario = n
        peta, per_peta = uji_skenario(n)  # terminal: tabel rata-rata 50 percobaan (tetap)
        # layar: tiap nomor ditekan, tampilkan salah satu dari 5 peta secara acak
        pilihan = [k for k in range(JUMLAH_PETA) if k != peta_ke] or [0]
        peta_ke = random.choice(pilihan)
        semua = per_peta[peta_ke]
        grid, start, goal = peta[peta_ke]
        ukuran = min(LEBAR_KOLOM // len(grid[0]), 420 // len(grid))
        tampil = max(h["simpul"] for h in semua)  # langsung tampil hasil akhir; R untuk animasi

    muat_skenario(1)

    jalan = True
    while jalan:
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                jalan = False
            elif e.type == pygame.KEYDOWN:
                if e.key == pygame.K_ESCAPE:
                    jalan = False
                elif e.key == pygame.K_1:
                    muat_skenario(1)
                elif e.key == pygame.K_2:
                    muat_skenario(2)
                elif e.key == pygame.K_3:
                    muat_skenario(3)
                elif e.key == pygame.K_r:
                    tampil = 0
                elif e.key == pygame.K_UP:
                    kecepatan = min(kecepatan + 1, 30)
                elif e.key == pygame.K_DOWN:
                    kecepatan = max(kecepatan - 1, 1)

        tampil += kecepatan

        layar.fill(WARNA_LATAR)
        judul = "%s | Peta %d/%d (seed %d)" % (
            SKENARIO[skenario][0], peta_ke + 1, JUMLAH_PETA, SKENARIO[skenario][2][peta_ke])
        tulis(layar, font_judul, judul, X_AWAL, 12)
        bantuan = ("[1][2][3] skenario (peta acak) | [R] ulangi | "
                   "[Atas/Bawah] kecepatan: %d | [ESC] keluar" % kecepatan)
        tulis(layar, font, bantuan, X_AWAL, 40, (170, 170, 170))

        y_info = Y_PETA + len(grid) * ukuran + 15
        for i, h in enumerate(semua):
            x0 = X_AWAL + i * (LEBAR_KOLOM + JARAK_KOLOM)
            tulis(layar, font_judul, h["nama"], x0, Y_PETA - 28, WARNA_ALGO[h["nama"]][1])
            t = min(tampil, h["simpul"])
            gambar_peta(layar, grid, h, t, start, goal, ukuran, x0)
            gambar_info(layar, font, h, t, x0, y_info)
        gambar_legenda(layar, font, TINGGI - 55)

        pygame.display.flip()
        jam.tick(30)

    pygame.quit()


if __name__ == "__main__":
    main()