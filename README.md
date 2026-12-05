# Try Out SKD

Buka [situs latihan di GitHub Pages](https://muhammad-zainal-muttaqin.github.io/tryout-skd/) untuk belajar lewat ponsel atau [daftar paket lokal](index.html) untuk belajar offline. Paket 40–58 masing-masing berisi 30 soal TWK, 35 TIU, dan 45 TKP. Kunci dan pembahasan dibuka per soal. TKP menampilkan skor serta alasan penilaian untuk kelima opsi.

Cakupan materi mengikuti Lampiran I bagian F [KepmenPANRB No. 674 Tahun 2026](https://data-jdih.menpan.go.id/dokumen/2026kepmenpanrb674.pdf#page=15). Paket ini adalah latihan mandiri yang disusun berdasarkan cakupan tersebut. Gambar TIU dibuat khusus untuk latihan dan disimpan bersama halaman, sehingga halaman lokal dapat dibuka tanpa koneksi.

## Membangun ulang

- Jalankan `python3 tools/generate_tiu.py` untuk membangun data TIU.
- Jalankan `python3 tools/generate_tkp.py` untuk membangun data TKP.
- Jalankan `python3 tools/build_packages.py` untuk memvalidasi data dan membuat halaman serta gambar PNG.
- Tambahkan `--public` ke perintah terakhir untuk menyiapkan situs GitHub Pages di `_site/`.

Paket 39 memuat soal dan pembahasan Privat Al Faiz yang disertakan dengan izin. GitHub Pages menampilkan Paket 39–58. Berkas sumber Paket 39 dan catatan nilai tetap di Mac.
