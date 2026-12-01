"""
MAZE SOLVER - Perbandingan BFS, DFS, dan A* (Simultan dalam 1 Peta)
Tugas Besar Pengantar Kecerdasan Artifisial - Kelompok 8-A

Cara pakai:
    pip install pygame
    python Tubes.py

Kontrol:
    1 / 2 / 3          = pilih skenario (semua algoritma langsung jalan bersamaan)
    R                  = ulangi animasi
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

# Skenario 1 dibuat manual. Simbol: # dinding, . biaya 1, 3 biaya 3, 5 biaya 5
# Rute atas pendek tapi mahal, rute bawah sama panjang tapi murah
PETA_1 = """
#####################
#.....555555555....G#
#.########.########.#
#.....####.####.....#
#.########.########.#
#.....333333333.....#
#.########.########.#
#.....####.####.....#
#.########.########.#
#S..................#
#####################
"""

# Daerah biaya mahal untuk peta acak: (baris awal, baris akhir, kolom awal, kolom akhir, biaya)
DAERAH_2 = [(1, 30, 10, 13, 3), (1, 30, 20, 23, 5), (14, 17, 1, 30, 3)]
DAERAH_3 = [(1, 40, 10, 14, 3), (1, 40, 28, 32, 5), (10, 14, 1, 40, 5),
            (26, 30, 1, 40, 3), (18, 22, 1, 40, 3)]


def baca_peta(teks):
    grid = []
    start = goal = None
    for r, baris in enumerate(teks.strip().split("\n")):
        isi = []
        for c, ch in enumerate(baris):
            if ch == "S":
                start = (r, c)
            elif ch == "G":
                goal = (r, c)
            if ch == "#":
                isi.append(0)
            elif ch in "S.G":
                isi.append(1)
            else:
                isi.append(int(ch))
        grid.append(isi)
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


SKENARIO = {
    1: ("Skenario 1 - Labirin Sederhana", lambda: baca_peta(PETA_1)),
    2: ("Skenario 2 - Banyak Jalan Buntu",
        lambda: buat_peta(31, 181, 12, DAERAH_2, (1, 29), (29, 1))),
    3: ("Skenario 3 - Kompleks / Skala Luas",
        lambda: buat_peta(41, 33, 200, DAERAH_3, (1, 39), (39, 1))),
}


# ---------------------------------------------------------------------
# ALGORITMA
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
    tumpukan = [(start, None)]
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
        for t in reversed(tetangga(grid, sekarang)):
            if t not in induk:
                tumpukan.append((t, sekarang))
    return urutan, None


def manhattan(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def a_star(grid, start, goal):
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

ULANG = 50


def uji_algoritma(nama, fungsi, grid, start, goal):
    awal = time.perf_counter()
    for _ in range(ULANG):
        urutan, induk = fungsi(grid, start, goal)
    waktu_ms = (time.perf_counter() - awal) * 1000 / ULANG
    jalur = susun_jalur(induk, goal) if induk else []
    return {
        "nama": nama,
        "urutan": urutan,
        "jalur": jalur,
        "waktu_ms": waktu_ms,
        "simpul": len(urutan),
        "panjang": len(jalur) - 1,
        "biaya": sum(grid[r][c] for r, c in jalur[1:]),
    }


def uji_semua(grid, start, goal):
    return [
        uji_algoritma("BFS", bfs, grid, start, goal),
        uji_algoritma("DFS", dfs, grid, start, goal),
        uji_algoritma("A*", a_star, grid, start, goal),
    ]


def cetak_tabel(judul, hasil):
    print("\n=== " + judul + " ===")
    print(f"{'Algoritma':<10}{'Waktu (ms)':>12}{'Simpul':>10}{'Panjang':>10}{'Biaya':>8}")
    for h in hasil:
        print(f"{h['nama']:<10}{h['waktu_ms']:>12.4f}{h['simpul']:>10}{h['panjang']:>10}{h['biaya']:>8}")


# ---------------------------------------------------------------------
# TAMPILAN PYGAME (SIMULTAN)
# ---------------------------------------------------------------------

LEBAR, TINGGI = 1140, 700
X_PETA, Y_PETA = 20, 60
X_PANEL = 690

WARNA_LATAR = (30, 33, 40)
WARNA_TEKS = (230, 230, 230)
WARNA_DINDING = (40, 44, 52)
WARNA_START = (46, 160, 67)
WARNA_GOAL = (220, 50, 47)
WARNA_BIAYA = {1: (245, 245, 245), 3: (250, 215, 170), 5: (185, 140, 100)}

# Warna unik untuk tiap algoritma: BFS (Biru), DFS (Magenta), A* (Emas)
WARNA_ALGO = [
    (30, 120, 255),   # BFS - Biru
    (210, 60, 210),   # DFS - Ungu/Magenta
    (255, 195, 0),    # A*  - Kuning Emas
]

# Posisi titik kunjungan di dalam 1 petak supaya tidak saling menimpa
# (rasio_x, rasio_y)
POSISI_TITIK = [
    (0.28, 0.30),  # BFS: kiri atas
    (0.72, 0.30),  # DFS: kanan atas
    (0.50, 0.72),  # A* : bawah tengah
]


def kotak(layar, warna, r, c, ukuran, jarak=0):
    x = X_PETA + c * ukuran + jarak
    y = Y_PETA + r * ukuran + jarak
    pygame.draw.rect(layar, warna, (x, y, ukuran - 2 * jarak, ukuran - 2 * jarak))


def gambar_jalur_garis(layar, jalur, warna, ukuran, ketebalan, geser=0):
    if len(jalur) < 2:
        return
    titik = []
    for r, c in jalur:
        px = X_PETA + c * ukuran + ukuran // 2 + geser
        py = Y_PETA + r * ukuran + ukuran // 2 + geser
        titik.append((px, py))
    pygame.draw.lines(layar, warna, False, titik, ketebalan)


def gambar_peta_simultan(layar, grid, semua, langkah, start, goal, ukuran):
    # 1. Gambar dasar peta & biaya
    for r in range(len(grid)):
        for c in range(len(grid[0])):
            kotak(layar, WARNA_DINDING if grid[r][c] == 0 else WARNA_BIAYA[grid[r][c]], r, c, ukuran)

    # 2. Gambar titik kunjungan ketiga algoritma secara bersamaan
    radius = max(2, ukuran // 6)
    for idx, h in enumerate(semua):
        tampil_algo = min(langkah, h["simpul"])
        rx, ry = POSISI_TITIK[idx]
        warna = WARNA_ALGO[idx]
        for r, c in h["urutan"][:tampil_algo]:
            cx = int(X_PETA + (c + rx) * ukuran)
            cy = int(Y_PETA + (r + ry) * ukuran)
            pygame.draw.circle(layar, warna, (cx, cy), radius)

    # 3. Gambar garis jalur akhir masing-masing jika animasinya sudah sampai Goal
    # Digambar sedikit digeser (offset) agar jika jalurnya berimpit tetap terlihat semua
    geser_garis = [-max(2, ukuran // 7), 0, max(2, ukuran // 7)]
    tebal_garis = max(2, ukuran // 6)
    for idx, h in enumerate(semua):
        if langkah >= h["simpul"]:
            gambar_jalur_garis(
                layar,
                h["jalur"],
                WARNA_ALGO[idx],
                ukuran,
                tebal_garis,
                geser=geser_garis[idx],
            )

    # 4. Gambar Start & Goal di lapisan paling atas
    kotak(layar, WARNA_START, *start, ukuran)
    kotak(layar, WARNA_GOAL, *goal, ukuran)


def tulis(layar, font, teks, x, y, warna=WARNA_TEKS):
    layar.blit(font.render(teks, True, warna), (x, y))


def gambar_panel(layar, font, semua, langkah):
    # Tabel hasil perbandingan
    tulis(layar, font, "HASIL PERBANDINGAN (SIMULTAN)", X_PANEL, Y_PETA)
    kolom = [0, 65, 175, 250, 330]
    for x, judul in zip(kolom, ["Algo", "Waktu (ms)", "Simpul", "Panjang", "Biaya"]):
        tulis(layar, font, judul, X_PANEL + x, Y_PETA + 35, (150, 150, 150))

    for i, h in enumerate(semua):
        y = Y_PETA + 62 + i * 30
        isi = [h["nama"], "%.4f" % h["waktu_ms"], h["simpul"], h["panjang"], h["biaya"]]
        for x, teks in zip(kolom, isi):
            tulis(layar, font, str(teks), X_PANEL + x, y, WARNA_ALGO[i])

    # Progres real-time tiap algoritma
    tulis(layar, font, "PROGRES PENCARIAN REAL-TIME", X_PANEL, Y_PETA + 175)
    for i, h in enumerate(semua):
        y = Y_PETA + 205 + i * 28
        tampil_algo = min(langkah, h["simpul"])
        status = "SELESAI" if tampil_algo >= h["simpul"] else "Mencari..."
        teks = "%-4s : %4d / %-4d simpul (%s)" % (h["nama"], tampil_algo, h["simpul"], status)
        tulis(layar, font, teks, X_PANEL, y, WARNA_ALGO[i])

    # Legenda
    tulis(layar, font, "KETERANGAN", X_PANEL, Y_PETA + 315)
    item = [
        (WARNA_ALGO[0], "BFS (Biru - titik kiri atas & garis jalur)"),
        (WARNA_ALGO[1], "DFS (Ungu - titik kanan atas & garis jalur)"),
        (WARNA_ALGO[2], "A*  (Emas - titik bawah & garis jalur)"),
        (WARNA_START, "Start (Titik Mulai)"),
        (WARNA_GOAL, "Goal (Titik Tujuan)"),
        (WARNA_DINDING, "Dinding"),
        (WARNA_BIAYA[1], "Jalan biaya 1"),
        (WARNA_BIAYA[3], "Jalan biaya 3 (sedang)"),
        (WARNA_BIAYA[5], "Jalan biaya 5 (mahal)"),
    ]
    for i, (warna, nama) in enumerate(item):
        y = Y_PETA + 345 + i * 26
        pygame.draw.rect(layar, warna, (X_PANEL, y, 16, 16))
        tulis(layar, font, nama, X_PANEL + 26, y)


def main():
    pygame.init()
    layar = pygame.display.set_mode((LEBAR, TINGGI))
    pygame.display.set_caption("Maze Solver - Perbandingan Simultan BFS vs DFS vs A*")
    font = pygame.font.Font(None, 24)
    jam = pygame.time.Clock()

    kecepatan = 3
    skenario = 1
    langkah = 0
    maks_simpul = 0
    semua = []
    grid = start = goal = None
    ukuran = 10

    def muat_skenario(n):
        nonlocal skenario, semua, langkah, maks_simpul, grid, start, goal, ukuran
        skenario = n
        grid, start, goal = SKENARIO[n][1]()
        ukuran = min(580 // len(grid), 640 // len(grid[0]))
        semua = uji_semua(grid, start, goal)
        maks_simpul = max(h["simpul"] for h in semua)
        cetak_tabel(SKENARIO[n][0], semua)
        langkah = 0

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
                    langkah = 0
                elif e.key == pygame.K_UP:
                    kecepatan = min(kecepatan + 1, 30)
                elif e.key == pygame.K_DOWN:
                    kecepatan = max(kecepatan - 1, 1)

        langkah = min(langkah + kecepatan, maks_simpul)

        layar.fill(WARNA_LATAR)
        tulis(layar, font, SKENARIO[skenario][0] + " (BFS vs DFS vs A*)", X_PETA, 12)
        bantuan = "[1][2][3] pilih skenario | [R] ulangi | [Atas/Bawah] kecepatan: %d | [ESC] keluar" % kecepatan
        tulis(layar, font, bantuan, X_PETA, 34, (170, 170, 170))

        gambar_peta_simultan(layar, grid, semua, langkah, start, goal, ukuran)
        gambar_panel(layar, font, semua, langkah)

        pygame.display.flip()
        jam.tick(30)

    pygame.quit()


if __name__ == "__main__":
    main()