"""Build original TIU exercises for the CPNS 2026 blueprint."""

from collections import defaultdict
from fractions import Fraction
from itertools import product
from pathlib import Path
from random import Random
import json

ROOT = Path(__file__).resolve().parents[1]
LETTERS = "ABCDE"
BANK = defaultdict(list)


def exercise(topic):
    def register(build):
        BANK[topic].append(build)
        return build
    return register


def item(prompt, answer, distractors, reasoning, *, figures=None):
    choices = [str(answer), *(str(choice) for choice in distractors)]
    if len(choices) != 5 or len(set(choices)) != 5:
        raise ValueError(f"Pilihan ganda berulang: {choices}")
    row = {"soal": prompt, "pilihan": choices, "pembahasan": reasoning}
    if figures:
        row["figural"] = figures
    return row


def numbers(rng, answer, candidates, step=1):
    alternatives = list(dict.fromkeys(value for value in candidates if value != answer))
    for offset in (1, -1, 2, -2, 3, -3, 4, -4):
        value = answer + step * offset
        if (value > 0 or answer <= 0) and value not in alternatives:
            alternatives.append(value)
    rng.shuffle(alternatives)
    return alternatives[:4]


def context(rng):
    return rng.choice([
        "pos layanan pulau", "unit restorasi arsip", "koperasi benih",
        "laboratorium air", "tim pemetaan lereng", "perpustakaan keliling",
        "bengkel alat bantu", "gudang vaksin", "pusat pelatihan kerja",
        "unit pengawasan pelabuhan", "pusat informasi wisata",
        "tim audit jaringan", "unit perawatan taman", "depo logistik",
        "kelompok pengolah hasil laut", "studio penerjemahan",
        "pusat konservasi pesisir", "klinik hewan keliling", "balai uji pangan",
        "bengkel alat ukur", "pos peringatan banjir", "unit perizinan usaha",
        "tim pemulihan saluran", "layanan konsultasi kelurahan",
    ])


def deductive(prompt, answer, distractors, reasoning, rng):
    return item(f"Di {context(rng)}, {prompt}", answer, distractors, reasoning)


@exercise("Silogisme")
def exclusion(rng):
    return deductive(
        "setiap laporan yang menetapkan penyebab kerusakan wajib memiliki hasil pengujian ulang. "
        "Semua laporan yang hanya bersumber dari wawancara tidak memiliki hasil pengujian ulang. "
        "Sebagian laporan gelombang pertama hanya bersumber dari wawancara. Apa simpulan yang pasti?",
        "Sebagian laporan gelombang pertama tidak menetapkan penyebab kerusakan.",
        ["Semua laporan gelombang pertama gagal menetapkan penyebab kerusakan.",
         "Semua laporan tanpa wawancara menetapkan penyebab kerusakan.",
         "Semua laporan yang memiliki pengujian ulang menetapkan penyebab kerusakan.",
         "Sebagian laporan yang menetapkan penyebab hanya bersumber dari wawancara."],
        "Laporan yang menetapkan penyebab harus memiliki pengujian ulang. Laporan yang hanya memakai wawancara "
        "tidak memenuhi syarat itu. Premis menjamin ada sebagian laporan gelombang pertama yang demikian, "
        "tetapi tidak memberi informasi tentang sisanya.", rng)


@exercise("Silogisme")
def overlap(rng):
    return deductive(
        "setiap relawan penanganan malam pernah mengikuti pelatihan keselamatan. "
        "Tidak ada relawan dari regu baru yang pernah mengikuti pelatihan tersebut. "
        "Sebagian pengelola aduan berasal dari regu baru. Apa yang harus benar?",
        "Sebagian pengelola aduan bukan relawan penanganan malam.",
        ["Tidak ada pengelola aduan yang pernah mengikuti pelatihan.",
         "Semua relawan terlatih menjadi relawan penanganan malam.",
         "Sebagian relawan penanganan malam berasal dari regu baru.",
         "Semua anggota regu baru menjadi pengelola aduan."],
        "Tidak pernah mengikuti pelatihan menutup kemungkinan menjadi relawan penanganan malam. "
        "Karena sebagian pengelola aduan adalah anggota regu baru, simpulan berlaku untuk sebagian itu saja.", rng)


@exercise("Silogisme")
def witness(rng):
    return deductive(
        "semua barang yang dapat diterbitkan sertifikatnya sudah melewati inspeksi. "
        "Sebagian barang yang sudah melewati inspeksi masih menunggu kalibrasi. "
        "Barang yang menunggu kalibrasi dilarang masuk distribusi. Apa simpulan yang pasti?",
        "Ada barang yang sudah diinspeksi tetapi belum boleh didistribusikan.",
        ["Seluruh barang bersertifikat sedang menunggu kalibrasi.",
         "Ada barang yang sudah bersertifikat dan dilarang didistribusikan.",
         "Barang yang tidak diinspeksi pasti boleh didistribusikan.",
         "Setiap barang yang lolos inspeksi otomatis boleh didistribusikan."],
        "Barang yang sudah diinspeksi dan masih menunggu kalibrasi dijamin ada. Larangan distribusi berlaku "
        "untuk barang itu. Inspeksi merupakan syarat sertifikasi, sehingga status sertifikatnya belum diketahui.", rng)


@exercise("Silogisme")
def disjunction(rng):
    return deductive(
        "setiap tiket darurat harus disetujui kepala regu atau mendapat kode pengganti. "
        "Tiket yang mendapat kode pengganti tercatat pada buku cadangan. "
        "Tiket Z tergolong darurat dan tidak tercatat pada buku cadangan. Apa yang harus benar?",
        "Kepala regu menyetujui tiket Z.",
        ["Tiket Z disetujui setelah memperoleh kode pengganti.",
         "Tiket Z sebenarnya bukan tiket darurat.",
         "Semua tiket yang disetujui kepala regu adalah tiket darurat.",
         "Tidak ada tiket darurat yang tercatat pada buku cadangan."],
        "Tidak ada catatan berarti tidak ada kode pengganti, sebab setiap kode wajib tercatat. "
        "Status darurat tetap berlaku, jadi satu-satunya jalur yang tersisa ialah persetujuan kepala regu.", rng)


@exercise("Silogisme")
def implications(rng):
    return deductive(
        "pengoperasian alat tanpa pendamping hanya diizinkan jika sertifikasi masih aktif. "
        "Sertifikasi petugas yang tidak lulus evaluasi dinyatakan tidak aktif. "
        "Ari memakai alat tanpa pendamping dengan izin. Apa simpulan yang pasti?",
        "Ari tidak termasuk petugas yang gagal pada evaluasi.",
        ["Ari memperoleh nilai tertinggi pada evaluasi.",
         "Semua petugas yang lulus evaluasi memiliki sertifikasi aktif.",
         "Setiap petugas bersertifikasi aktif sedang memakai alat.",
         "Ari sebenarnya bekerja dengan pendamping."],
        "Izin tanpa pendamping mengharuskan sertifikasi aktif. Gagal evaluasi akan membuat sertifikasi tidak aktif. "
        "Kedua premis menyingkirkan kegagalan evaluasi, tetapi tidak menentukan nilai Ari.", rng)


@exercise("Silogisme")
def union(rng):
    return deductive(
        "setiap pengaduan yang dialihkan ke provinsi harus memiliki nomor lacak. "
        "Setiap pengaduan tanpa nomor lacak dituntaskan di loket. "
        "Pengaduan K ternyata tidak dituntaskan di loket. Apa simpulan yang dapat dibenarkan?",
        "Pengaduan K memiliki nomor lacak, tetapi tujuan pengalihannya belum diketahui.",
        ["Pengaduan K pasti dialihkan ke provinsi.",
         "Pengaduan K dituntaskan di loket setelah diberi nomor.",
         "Pengaduan K tidak mungkin memiliki nomor lacak.",
         "Setiap pengaduan bernomor lacak dilarang dituntaskan di loket."],
        "Jika K tanpa nomor lacak, K pasti selesai di loket. Karena kenyataannya tidak, K punya nomor lacak. "
        "Memiliki nomor lacak belum cukup untuk menyimpulkan pengalihan ke provinsi.", rng)


@exercise("Silogisme")
def negative_class(rng):
    return deductive(
        "semua proposal yang memuat penggunaan data pribadi harus dinilai komite etik. "
        "Tidak ada proposal jalur cepat yang dinilai komite etik. "
        "Beberapa proposal pelatihan masuk jalur cepat. Apa yang pasti?",
        "Beberapa proposal pelatihan tidak memuat penggunaan data pribadi.",
        ["Semua proposal pelatihan memakai data pribadi.",
         "Semua proposal yang dinilai komite etik memakai data pribadi.",
         "Proposal pelatihan yang memakai data pribadi pasti masuk jalur cepat.",
         "Tidak ada proposal di luar jalur cepat yang dinilai komite etik."],
        "Proposal jalur cepat tidak masuk penilaian etik. Proposal yang memakai data pribadi wajib dinilai etik. "
        "Artinya proposal pelatihan yang masuk jalur cepat tidak memakai data pribadi.", rng)


@exercise("Silogisme")
def quantifiers(rng):
    return deductive(
        "sebagian berkas audit memerlukan izin tertulis. Semua berkas yang memerlukan izin tertulis "
        "hanya dapat diakses dari terminal internal. Tidak satu pun berkas pelatihan dibatasi ke terminal internal. "
        "Apa simpulan yang paling kuat?",
        "Ada berkas audit yang tidak termasuk berkas pelatihan.",
        ["Seluruh berkas audit bukan berkas pelatihan.",
         "Setiap berkas selain pelatihan memerlukan izin tertulis.",
         "Ada berkas pelatihan yang memerlukan izin tertulis.",
         "Semua berkas terminal internal adalah berkas audit."],
        "Saksi keberadaan ialah berkas audit yang membutuhkan izin. Ia terbatas ke terminal internal, "
        "sedangkan berkas pelatihan tidak. Sifat itu belum diketahui untuk semua berkas audit.", rng)


INDUCTIVE = [
    ("Kelompok yang menerima pengingat sehari sebelum jadwal lebih jarang absen pada empat kelas. Pada kelas kelima "
     "yang pesannya baru dikirim sesaat sebelum kelas, tingkat absennya tidak berubah. Ukuran kelas serupa.",
     "Pengingat lebih awal tampaknya membantu kehadiran dalam kondisi kelas yang diamati.",
     ["Pengingat selalu menghilangkan absensi.", "Ukuran kelas pasti menjadi penyebab utama.",
      "Pengingat sesaat sebelum kelas pasti meningkatkan absensi.", "Kelas yang tidak diamati pasti memperlihatkan pola identik."],
     "Empat pengamatan mendukung pola terbatas tentang waktu pengingat. Kelas kelima memberi alasan untuk mempertimbangkan "
     "kapan pesan diterima. Data tidak menjamin hasil di semua kelas."),
    ("Tiga cabang mencapai antrean lebih pendek setelah membuka jalur khusus untuk berkas lengkap. Pada satu cabang "
     "lain, jalur khusus dibuka, tetapi petugasnya tetap memeriksa ulang seluruh berkas dan antrean tidak membaik.",
     "Manfaat jalur khusus tampaknya bergantung pada pemeriksaan awal yang bisa dipercaya.",
     ["Jalur khusus selalu berhasil tanpa syarat.", "Pemeriksaan awal tidak berhubungan dengan hasil.",
      "Lokasi cabang sudah pasti menentukan hasil.", "Jalur khusus pasti membuat antrean lebih panjang."],
     "Kasus tanpa perbaikan berbeda pada adanya pemeriksaan ulang. Itu mendukung hipotesis bersyarat, walaupun bukti "
     "lapangan belum mengisolasi semua penyebab."),
    ("Tiga desa memasang lampu surya dengan baterai sama. Lampu yang panelnya ternaungi mati lebih awal; lampu "
     "pada tempat terbuka bertahan hingga pagi. Pola itu terlihat pada dua pekan cerah.",
     "Panel yang lebih terbuka kemungkinan memberi waktu nyala lebih panjang pada kondisi yang serupa.",
     ["Merek baterai berbeda menjadi sebabnya.", "Panel ternaungi pasti rusak permanen.",
      "Cuaca tidak akan berpengaruh pada lampu mana pun.", "Semua lampu surya di semua desa menyala sampai pagi."],
     "Jenis baterai sama dan pola berulang pada kondisi cerah. Naungan adalah petunjuk paling langsung; hasil pada "
     "cuaca atau perangkat lain belum diketahui."),
    ("Petugas mencatat bahwa pencarian dokumen lebih cepat pada unit yang memakai nama berkas konsisten. "
     "Pada dua unit dengan nama berkas bebas hasilnya lambat meskipun versi aplikasi dan jumlah dokumen sebanding.",
     "Standar penamaan layak diuji sebagai salah satu cara mempercepat pencarian.",
     ["Pembaruan versi aplikasi pasti memperlambat pencarian.", "Standar penamaan akan menghapus semua kesalahan data.",
      "Jumlah dokumen sendiri menjelaskan selisih waktu.", "Nama bebas terbukti mempercepat pencarian."],
     "Jumlah berkas dan aplikasi sebanding, sedangkan cara penamaan membedakan kelompok. Hubungan itu cukup untuk "
     "mengusulkan percobaan, belum cukup untuk menjanjikan semua pencarian membaik."),
    ("Dalam tiga simulasi, peta evakuasi berikon dipahami lebih cepat oleh pengguna yang membaca bahasa berbeda. "
     "Di lokasi dengan pencahayaan rendah, selisih mengecil karena ikon kecil sukar terlihat.",
     "Ikon membantu lintas bahasa jika cukup terlihat pada kondisi pemakaian.",
     ["Ikon sepenuhnya menghapus kebutuhan informasi tertulis.", "Pencahayaan tidak relevan bagi desain.",
      "Semua pengguna selalu memilih ikon kecil.", "Peta berikon hanya bisa dipahami penutur satu bahasa."],
     "Manfaat muncul di tiga simulasi dan melemah saat ikon sulit dilihat. Prediksi yang paling sesuai memberi "
     "syarat keterlihatan tanpa memperluas klaim ke semua jenis informasi."),
    ("Pada tiga periode, menambah frekuensi pengangkutan menurunkan volume sampah tersisa di dua pasar. "
     "Di pasar ketiga tumpukan tetap tinggi karena jadwal tambahan terjadi sebelum pedagang selesai berjualan.",
     "Pengangkutan tambahan tampaknya efektif bila waktunya mengikuti pembentukan tumpukan.",
     ["Pasar ketiga pasti menghasilkan sampah paling sedikit.", "Frekuensi tambahan tidak pernah bermanfaat.",
      "Jam tutup pasar tidak berkaitan dengan volume tersisa.", "Tumpukan pasti hilang begitu jumlah kendaraan ditambah."],
     "Kasus ketiga memberi kondisi pembeda: rute selesai sebelum tambahan sampah muncul. Kesimpulan yang paling "
     "sesuai mempertimbangkan frekuensi bersama waktu layanan."),
    ("Empat tim mencatat kesalahan lebih sedikit setelah menambahkan pemeriksaan pasangan. Tim yang mendapat kelompok "
     "kasus paling sulit nyaris tidak berubah, walau pemeriksaannya sama.",
     "Pemeriksaan pasangan layak dicoba, dengan hasil yang mungkin bergantung pada tingkat kesulitan.",
     ["Pemeriksaan pasangan menjamin hasil tanpa kesalahan.", "Tim tersulit pasti kurang disiplin.",
      "Tingkat kesulitan sudah terbukti sebagai satu-satunya sebab.", "Seluruh penurunan pasti berasal dari keberuntungan."],
     "Pola positif muncul pada beberapa tim, sedangkan kelompok tersulit menjadi pengecualian. Ini memberi dasar "
     "prediksi bersyarat, tanpa membuktikan bahwa tingkat kesulitan satu-satunya penyebab."),
    ("Jadwal konsultasi daring terisi lebih cepat daripada jadwal tatap muka pada tiga pekan kerja. "
     "Pada pekan libur panjang, kedua jadwal sama-sama lambat terisi. Jenis konsultasi dan tarif sama.",
     "Keunggulan pengisian jadwal daring teramati pada pekan kerja, sementara pola libur bisa berbeda.",
     ["Konsultasi daring pasti lebih efektif menyelesaikan masalah.", "Tingkat isian semata-mata ditentukan tarif.",
      "Semua orang lebih suka konsultasi daring pada masa libur.", "Tatap muka pasti lebih cepat terisi pada semua pekan."],
     "Pengamatan berkaitan dengan kecepatan mengisi jadwal, bukan mutu konsultasi. Pekan libur membatasi "
     "jangkauan generalisasinya."),
    ("Tiga kelompok pembibitan yang mulsanya utuh tetap lembap lebih lama. Kelompok bermulsa robek tidak "
     "berbeda dari tanah terbuka. Semua kelompok disiram dengan volume yang sama.",
     "Keutuhan mulsa kemungkinan ikut menentukan lama kelembapan bertahan.",
     ["Volume air yang berbeda pasti menjadi penyebab.", "Mulsa robek pasti lebih efektif daripada mulsa utuh.",
      "Mulsa utuh menjamin semua tanaman tumbuh sehat.", "Pola ini berlaku tanpa pengecualian pada semua jenis tanah."],
     "Volume air yang sama tidak menjelaskan selisih. Pembeda yang tampak adalah keutuhan mulsa. Data mendukung "
     "dugaan tentang kelembapan, bukan jaminan kesehatan tanaman."),
    ("Sampel dari beberapa desa yang dipilih hanya karena internetnya stabil cenderung menyukai layanan berbasis "
     "video. Sebuah desa dengan sambungan lemah yang diperiksa belakangan lebih memilih pesan suara singkat.",
     "Perlu menyertakan desa dengan mutu sambungan beragam sebelum menyimpulkan preferensi seluruh wilayah.",
     ["Sebagian besar semua desa pasti menyukai video.", "Semua desa bersambungan lemah pasti menolak video.",
      "Preferensi desa dengan internet lemah harus diabaikan.", "Cukup menambah sampel dari desa yang sama-sama stabil."],
     "Cara memilih sampel membatasi keterwakilan. Kasus tambahan menunjukkan kemungkinan hubungan dengan kondisi "
     "sambungan, sehingga sampel yang beragam dapat menguji generalisasi."),
    ("Nilai tes keselamatan naik di semua kelompok setelah pelatihan, tetapi sebelum tes akhir semua kelompok "
     "juga menerima ringkasan jawaban. Tidak ada kelompok pembanding.",
     "Hasil konsisten dengan manfaat pelatihan, tetapi pengaruh ringkasan belum bisa dipisahkan.",
     ["Pelatihan terbukti sebagai satu-satunya penyebab.", "Ringkasan tidak mungkin berpengaruh.",
      "Ringkasan terbukti cukup tanpa pelatihan.", "Kenaikan nilai membuktikan keselamatan kerja pasti membaik."],
     "Dua perubahan terjadi bersamaan. Pengamatan belum menunjukkan seberapa besar kontribusi tiap perubahan "
     "dan hanya mengukur hasil tes."),
    ("Tiga kecamatan melaporkan pelanggaran parkir lebih banyak sesudah kanal aduan daring aktif. Di salah "
     "satu kecamatan, observasi jalan yang dilakukan dengan metode sama mencatat jumlah pelanggaran stabil.",
     "Kenaikan laporan bisa mencerminkan pelaporan yang lebih mudah, sehingga jumlah laporan perlu dibedakan dari kejadian.",
     ["Pelanggaran pasti naik di semua kecamatan.", "Kanal daring terbukti membuat pengendara lebih tertib.",
      "Observasi langsung harus dibuang karena berbeda dengan jumlah laporan.", "Jumlah laporan pasti tidak berubah."],
     "Di satu lokasi jumlah laporan naik sementara pengamatan stabil. Ini mendukung kemungkinan perubahan "
     "peluang melapor, tanpa menentukan jumlah pelanggaran di semua kecamatan."),
]


def make_inductive(spec):
    @exercise("Penalaran Induktif")
    def build(rng):
        evidence, answer, wrong, reasoning = spec
        signal = rng.choice((
            "Simpulan mana yang paling didukung bukti?",
            "Dugaan apa yang paling masuk akal untuk diuji berikutnya?",
            "Jika temuan ini dirangkum tanpa melebihkan bukti, apa simpulannya?",
        ))
        return item(f"{evidence} {signal}", answer, wrong, reasoning)
    return build


for spec in INDUCTIVE:
    make_inductive(spec)


@exercise("Analitis")
def arrangement(rng):
    size = rng.choice((5, 6, 7))
    names = rng.sample(["Arsip", "Bahan", "Catatan", "Data", "Eksperimen", "Faktur", "Grafik",
                        "Hibah", "Instrumen", "Jadwal", "Kamera", "Laporan", "Meter", "Nota"], size)
    first, second, third, fourth, *others = names
    slots = list(range(1, size + 1))
    distance = rng.choice((1, 2))
    start = rng.choice(slots[1:-distance])
    reference = start + distance
    fixed = slots[-1] if reference < slots[-1] else slots[0]
    # Enumerate every valid placement rather than relying on one constructed answer.
    possible = [(a, b, c, d) for a, b, c, d in product(slots, repeat=4)
                if len({a, b, c, d}) == 4 and b - a == distance
                and b == reference and d == fixed and c < b]
    if not possible:
        return arrangement(rng)
    answer = len({c for _, _, c, _ in possible})
    prompt = (f"Di {context(rng)}, {size} modul ({', '.join(names)}) dijadwalkan pada slot 1–{size}, "
              f"satu modul per slot. Modul {second} berada di slot {reference}, tepat {distance} slot sesudah "
              f"{first}. Modul {fourth} berada di slot {fixed}, dan {third} harus mendahului {second}. "
              f"Berapa slot berbeda yang mungkin ditempati {third} dalam seluruh jadwal yang sah?")
    available = sorted({c for _, _, c, _ in possible})
    return item(prompt, answer, [v for v in range(1, 6) if v != answer],
                f"{first} berada di slot {reference} − {distance} = {start}. Slot {reference} dan {fixed} "
                f"juga sudah terisi. Sebelum slot {reference}, posisi yang masih tersedia untuk {third} ialah "
                f"{', '.join(map(str, available))}. Modul lain dapat mengisi slot tersisa. Jumlahnya {answer}.")


@exercise("Analitis")
def teams(rng):
    a, b, c, d, e, f = rng.sample(["Ayu", "Bima", "Citra", "Dian", "Eka", "Farah",
                                    "Gina", "Hadi", "Indra", "Jamil", "Kirana", "Laras"], 6)
    requirement = rng.choice((True, False, None))
    size = rng.choice((2, 3, 4))
    final_rule = ("bebas dipilih atau tidak" if requirement is None else
                  "harus ikut" if requirement else "tidak boleh ikut")
    names = [a, b, c, d, e, f]
    combinations = [set(name for name, included in zip(names, membership) if included)
                    for membership in product((False, True), repeat=6) if sum(membership) == size]
    valid = [team for team in combinations if (a not in team or b in team)
             and ((c in team) == (d in team)) and (e not in team or b not in team)
             and (requirement is None or (f in team) == requirement)]
    how_many = len(valid)
    prompt = (f"{context(rng).capitalize()} memilih tim beranggotakan {size} orang dari {', '.join(names)}. "
              f"Jika {a} dipilih, {b} juga dipilih. {c} dan {d} masuk bersama atau sama-sama tidak masuk. "
              f"{e} dan {b} tidak boleh satu tim. {f} {final_rule}. Berapa susunan anggota yang memenuhi syarat?")
    valid_text = ("Tim sah: " + "; ".join(", ".join(sorted(team)) for team in valid) + "."
                  if valid else "Tidak ada susunan sah setelah ketiga batasan lain diterapkan.")
    return item(prompt, how_many, [v for v in range(5) if v != how_many][:4],
                f"Uji dua cabang, {c} dan {d} masuk bersama atau keduanya absen. {valid_text} "
                f"Totalnya {how_many} tim.")


@exercise("Analitis")
def dependency(rng):
    head, a, b, c, d, tail = rng.sample(
        ["Susun arsip", "Beri kode", "Siapkan daftar", "Periksa format", "Uji sampel",
         "Hitung biaya", "Kirim formulir", "Rekam hasil", "Cocokkan daftar", "Siapkan berita acara"], 6)
    second_rule = rng.choice((True, False))
    before, after = (a, d) if second_rule else (d, a)
    chain = [head, a, d, tail] if second_rule else [head, c, d, a, b, tail]
    links = ((head, a), (head, c), (a, b), (c, d), (b, tail), (d, tail), (before, after))
    earliest = {step: 1 for step in [head, a, b, c, d, tail]}
    for _ in earliest:
        for previous, following in links:
            earliest[following] = max(earliest[following], earliest[previous] + 1)
    answer = earliest[tail]
    return item(
        f"Enam tugas di {context(rng)} masing-masing perlu satu sesi. Beberapa tugas boleh berjalan bersamaan, "
        f"tetapi tugas penerus baru boleh mulai pada sesi berikutnya. “{head}” mendahului “{a}” dan “{c}”. "
        f"“{a}” mendahului “{b}”; “{c}” mendahului “{d}”. Selain itu “{before}” mendahului “{after}”. "
        f"“{tail}” menunggu “{b}” dan “{d}”. Kapan “{tail}” paling cepat dimulai?",
        f"Sesi {answer}", [f"Sesi {v}" for v in range(2, 7) if v != answer],
        f"Rantai “{' → '.join(chain)}” memerlukan {answer} sesi. "
        f"Jadwal yang mencapainya ialah " + "; ".join(
            f"sesi {i}: " + ", ".join(step for step, slot in earliest.items() if slot == i)
            for i in range(1, answer + 1)) + ".")


@exercise("Analitis")
def assignment(rng):
    roles = rng.sample(["mutu", "arsip", "komunikasi", "pengiriman", "pemeriksaan", "pengadaan"], 4)
    a, b, c, d = rng.sample(["Nita", "Raka", "Tari", "Umar", "Wira", "Vina", "Sari", "Bagas"], 4)
    x, y, z, w = roles
    forbidden = rng.choice((x, w))
    return item(
        f"Empat petugas di {context(rng)} masing-masing mengisi satu peran berbeda: {', '.join(roles)}. "
        f"{a} hanya dapat mengisi {x} atau {y}; {b} hanya {y} atau {z}; {c} hanya {x} atau {w}; "
        f"{d} hanya {z} atau {w}. Pada giliran ini {c} dilarang mengisi {forbidden}. Siapa bertugas pada {z}?",
        b if forbidden == x else d, [a, c, d if forbidden == x else b, "Belum bisa dipastikan"],
        (f"Jika {c} tidak mengisi {x}, ia mengisi {w}, sehingga {d} harus mengisi {z}."
         if forbidden == x else f"{c} harus mengisi {x}, {a} lalu mengisi {y}, dan {b} mengisi {z}."),
    )


@exercise("Berhitung")
def operation(rng):
    p, q = rng.sample(range(5, 16), 2)
    a, b, c = [rng.randint(2, 9) for _ in range(3)]
    v = (p*q + a*q) // q * c - b
    return item(f"Hitung nilai ({p*q} + {a*q}) ÷ {q} × {c} − {b}.", v,
                numbers(rng, v, [p+a*c-b, p*c+a-b, (p+a)*(c-b), (p+a)*c+b]),
                f"Bagi jumlah dalam kurung dengan {q} terlebih dahulu: {p+a}. "
                f"Lalu kalikan dengan {c} dan kurangi {b}: {p+a} × {c} − {b} = {v}.")


@exercise("Berhitung")
def fractions(rng):
    m, n = rng.sample(range(4, 12), 2)
    t = rng.randint(7, 19)
    v = (m+n-2)*t
    return item(f"Tentukan nilai (1 − 1/{m}) × {m*t} + (1 − 1/{n}) × {n*t}.", v,
                numbers(rng, v, [(m+n)*t, (m+n-1)*t, (m+n-3)*t, v+1]),
                f"{m*t} ÷ {m} dan {n*t} ÷ {n} sama-sama {t}. Kurangi masing-masing hasil kali dengan "
                f"{t}, sehingga totalnya {m*t} + {n*t} − {2*t} = {v}.")


@exercise("Berhitung")
def weighted(rng):
    n = rng.randint(4, 10)
    m = rng.randint(2, 8)
    a = rng.randint(50, 72)
    diff = rng.randint(1, 3)
    b = a+n*diff
    v = a+m*diff
    return item(f"Rata-rata {n} angka pertama adalah {a}. Setelah ditambah {m} angka dengan rata-rata {b+m*diff}, "
                f"berapa rata-rata gabungan?", v,
                numbers(rng, v, [a+diff, b, (a+b+m*diff)//2, v+diff]),
                f"Kelompok tambahan berada {n+m} × {diff} di atas rata-rata awal. Dibagi atas {n+m} angka, "
                f"kenaikannya {m} × {diff} = {m*diff}. Rata-rata gabungan {a} + {m*diff} = {v}.")


@exercise("Berhitung")
def cancellation(rng):
    a, b = rng.sample(range(17, 56), 2)
    return item(f"Berapakah hasil {a}² − {b}²? Gunakan tanda hasil yang tepat.", a*a-b*b,
                [b*b-a*a, (a-b)**2, (a+b)**2, a*a+b*b],
                f"Selisih kuadrat = ({a} − {b})({a} + {b}) = ({a-b}) × {a+b} = {a*a-b*b}.")


@exercise("Berhitung")
def percentage(rng):
    total = rng.randint(3, 27)*500
    pct = rng.choice((10, 15, 20, 25, 30))
    recovery = rng.choice((10, 15, 20, 30, 40))
    base = total*(100-pct)//100
    v = Fraction(base*(100+recovery), 100)
    return item(f"Suatu nilai semula {total}. Nilai turun {pct}%, kemudian hasilnya naik {recovery}%. "
                f"Berapa nilai akhirnya?", quantity(v),
                [quantity(c) for c in numbers(rng, v, [total*(100+recovery-pct)//100, base, total,
                                                        Fraction(total*(100+recovery),100)], step=5)],
                f"Setelah turun, nilainya {total} × {100-pct}% = {base}. Kenaikan dikenakan pada "
                f"{base}, sehingga hasil akhirnya {base} × {100+recovery}% = {quantity(v)}.")


def quantity(value):
    value = Fraction(value)
    if value.denominator == 1:
        return str(value.numerator)
    if 100 % value.denominator == 0:
        return f"{float(value):.2f}".rstrip("0").replace(".", ",")
    return f"{value.numerator}/{value.denominator}"


@exercise("Deret Angka")
def paired_sequence(rng):
    a, b = rng.sample(range(3, 25), 2)
    step = rng.randint(2, 8)
    factor = rng.choice((2, 3))
    values = [value for i in range(4) for value in (a+i*step, b*factor**i)]
    return item(f"Pada deret berselang berikut setiap jalur memiliki aturan tetap. Tentukan suku ke-8: "
                f"{', '.join(map(str, values[:7]))}, …", values[-1],
                numbers(rng, values[-1], [values[-2]*factor, values[5]+step, values[5]+values[3], values[5]+b]),
                f"Suku ganjil bertambah {step}. Suku genap mengikuti {values[1]}, {values[3]}, {values[5]}, "
                f"masing-masing dikali {factor}. Jadi suku kedelapan {values[5]} × {factor} = {values[-1]}.")


@exercise("Deret Angka")
def changing_difference(rng):
    start, delta, shift = rng.randint(2, 40), rng.randint(2, 9), rng.randint(2, 6)
    values = [start+i*delta+i*(i-1)//2*shift for i in range(7)]
    return item(f"Pada deret dengan kenaikan antarsuku yang berubah teratur, tentukan bilangan yang kosong: "
                f"{values[0]}, {values[1]}, {values[2]}, {values[3]}, …, {values[5]}, {values[6]}.", values[4],
                numbers(rng, values[4], [(values[3]+values[5])//2, values[3]+delta, values[5]-delta]),
                f"Selisihnya {delta}, {delta+shift}, {delta+2*shift}, … dan naik {shift} setiap langkah. "
                f"Sesudah {values[3]} tambahkan {delta+3*shift} sehingga diperoleh {values[4]}. "
                f"Langkah berikutnya memberi {values[5]}, cocok dengan data.")


@exercise("Deret Angka")
def alternate_operations(rng):
    start, factor, drop = rng.randint(8, 24), rng.choice((2, 3)), rng.randint(2, 9)
    values = [start]
    for index in range(6):
        values.append(values[-1]*factor if index % 2 == 0 else values[-1]-drop)
    v = values[-1]
    return item(f"Dua operasi berulang bergantian pada deret ini: "
                f"{', '.join(map(str, values[:6]))}, … . Tentukan suku berikutnya.", v,
                numbers(rng, v, [values[-2]+drop, values[-3]*factor, v+drop, v-drop]),
                f"Dua langkah berulang ialah ×{factor} lalu −{drop}. Setelah {values[-2]}, "
                f"gilirannya mengurangi {drop}. Hasilnya {v}.")


@exercise("Deret Angka")
def recurrence(rng):
    a, b = rng.sample(range(4, 20), 2)
    decrement = rng.randint(1, 3)
    values = [a, b]
    for _ in range(5):
        values.append(sum(values[-2:])-decrement)
    v = values[-1]
    return item(f"Suku ketiga dan seterusnya mengikuti aturan tetap yang memakai dua suku sebelumnya. "
                f"Tentukan suku berikutnya: {', '.join(map(str, values[:6]))}, …", v,
                numbers(rng, v, [sum(values[4:6]), values[5]*2, values[5]+values[3], v-decrement]),
                f"Jumlah dua suku sebelumnya selalu dikurangi {decrement}, misalnya {a} + {b} − {decrement} "
                f"= {values[2]}. Suku berikutnya {values[4]} + {values[5]} − {decrement} = {v}.")


@exercise("Perbandingan Kuantitatif")
def normalized_production(rng):
    minutes = rng.randint(13, 55)
    rate = rng.randint(4, 12)
    other_minutes = minutes + rng.randint(4, 17)
    adjustment = rng.choice((-3, -1, 0, 1, 3))
    p, q = minutes*rate, other_minutes*rate+adjustment
    label = "P lebih besar" if adjustment < 0 else "Q lebih besar" if adjustment > 0 else "P dan Q sama"
    return item(f"Tim P menghasilkan {p} unit dalam {minutes} menit. Tim Q menghasilkan {q} unit dalam "
                f"{other_minutes} menit. Bandingkan laju produksi rata-rata per menit.",
                label, [choice for choice in ["P lebih besar", "Q lebih besar", "P dan Q sama",
                    "Tidak bisa ditentukan tanpa data per menit", "Keduanya kurang dari satu unit per menit"] if choice != label],
                f"P menghasilkan {rate} unit per menit. Pada waktu {other_minutes} menit, laju itu memberi "
                f"{other_minutes*rate} unit. Q menghasilkan {q} pada waktu yang sama. Jadi {label.lower()}.")


@exercise("Perbandingan Kuantitatif")
def proportional_loss(rng):
    a, b = rng.sample((10, 15, 20, 25, 30, 40), 2)
    base = rng.randint(14, 80)*400
    v = (a*b*base)//10000
    return item(f"Rencana A mengurangi anggaran {base} sebesar {a+b}%. Rencana B mengurangi anggaran "
                f"sebesar {a}%, lalu mengurangi saldo hasilnya sebesar {b}%. Berapa selisih saldo B di atas saldo A?",
                v, numbers(rng, v, [base*a//100, base*b//100, v*2, abs(a-b)*base//100]),
                f"Pemotongan tahap kedua B lebih kecil karena dihitung dari saldo yang telah menyusut. "
                f"Selisihnya {a}% × {b}% × {base} = {v}.")


@exercise("Perbandingan Kuantitatif")
def compare_mix(rng):
    s, t = rng.sample(range(2, 13), 2)
    da, db = rng.sample(range(2, 9), 2)
    a, b = da*s, db*t
    prompt = (f"Larutan P memakai {a} mL zat terlarut dalam {a+4*s} mL larutan. Larutan Q memakai "
              f"{b} mL zat terlarut dalam {b+4*t} mL larutan. Bandingkan konsentrasi P dengan Q.")
    answer = "P lebih pekat" if da > db else "Q lebih pekat"
    options = ["P lebih pekat", "Q lebih pekat", "Keduanya sama pekat", "Tidak bisa dibandingkan tanpa suhu",
               "Keduanya mengandung kurang dari 10% zat terlarut"]
    return item(prompt, answer, [value for value in options if value != answer],
                f"Sederhanakan pecahannya: P = {da}/{da+4} dan Q = {db}/{db+4}. "
                f"Perkalian silang memberi {da*(db+4)} untuk P dan {db*(da+4)} untuk Q. Jadi {answer}.")


@exercise("Perbandingan Kuantitatif")
def square_change(rng):
    x, y = rng.sample(range(7, 25), 2)
    step = rng.randint(2, 6)
    if y > x:
        x, y = y, x
    original, updated = x*y, (x+step)*(y-step)
    answer = original-updated
    return item(f"Panjang dan lebar persegi panjang P adalah {x} m dan {y} m. Persegi panjang Q lebih panjang "
                f"{step} m dan lebih sempit {step} m. Berapa selisih luas P di atas Q, dalam m²?",
                answer, numbers(rng, answer, [step*step, step*(x-y), original, original+updated]),
                f"Luas P = {original} m² dan luas Q = {x+step} × {y-step} = {updated} m². "
                f"Walaupun jumlah panjang dan lebar tetap, luas berkurang {original} − {updated} = {answer} m².")


@exercise("Soal Cerita")
def work_split(rng):
    slow, fast = rng.sample(range(5, 16), 2)
    first, second = rng.sample(range(3, 10), 2)
    total = slow*(first+second)+fast*second
    return item(f"Mesin P di {context(rng)} mengolah {slow} unit per jam. Ia bekerja sendiri "
                f"{first} jam, lalu mesin Q berkecepatan {fast} unit per jam ikut membantu. "
                f"Berapa jam sejak awal dibutuhkan untuk menyelesaikan {total} unit?",
                first+second, numbers(rng, first+second, [first, second, (total+slow+fast-1)//(slow+fast)]),
                f"P mengerjakan {slow*first} unit sebelum Q mulai. Sisa {total-slow*first} unit dikerjakan "
                f"dengan laju {slow+fast} per jam, sehingga perlu {second} jam lagi. Total {first+second} jam.")


@exercise("Soal Cerita")
def kits(rng):
    totals = [rng.randint(180, 310), rng.randint(159, 285), rng.randint(80, 134)]
    needs = rng.sample(range(2, 7), 3)
    limits = [a//b for a,b in zip(totals, needs)]
    v = min(limits)
    if limits.count(v) != 1:
        return kits(rng)
    components = rng.sample(["lembar panduan", "meter selang", "kotak perekat", "buah segel", "paket filter"], 3)
    inventory = ", ".join(f"{a} {name}" for a,name in zip(totals, components))
    recipe = ", ".join(f"{a} {name}" for a,name in zip(needs, components))
    return item(f"Persediaan {context(rng)} terdiri atas {inventory}. Setiap kit seragam memerlukan {recipe}. "
                f"Berapa kit lengkap paling banyak dapat dibuat?",
                v, numbers(rng, v, [*limits, v+1]),
                f"Bagi stok tiap bahan dengan kebutuhan per kit dan bulatkan ke bawah. Batas per bahan "
                f"ialah {', '.join(map(str,limits))} kit. Bahan pembatas ialah {components[limits.index(v)]}, "
                f"jadi maksimal {v} kit.")


@exercise("Soal Cerita")
def batch_allocation(rng):
    a,b = sorted(rng.sample(range(4, 17), 2))
    n = rng.randint(14, 38)
    large = rng.randint(3, n-3)
    total = a*(n-large)+b*large
    return item(f"Pada {context(rng)}, {n} paket terdiri dari paket kecil berisi {a} unit dan paket besar "
                f"berisi {b} unit. Total semua isinya {total} unit. Berapa paket besar?",
                large, numbers(rng, large, [n-large, total//b, (total-a*n)//b, large+2]),
                f"Andaikan semua kecil, totalnya {a*n}. Selisih {total-a*n} unit berasal dari paket besar, "
                f"yang masing-masing menambah {b-a} unit. Maka ada {total-a*n} ÷ {b-a} = {large} paket besar.")


@exercise("Soal Cerita")
def schedules(rng):
    a,b = rng.sample((4, 5, 6, 7, 8, 9, 10, 12), 2)
    if (a*b) % 5 == 0 and a % 5 != b % 5:
        phase = rng.randint(1, min(a,b)-1)
    else:
        phase = rng.randint(0, min(a,b)-1)
    matches = [v for v in range(1, a*b+1) if v % a == 0 and (v-phase) % b == 0 and v >= phase]
    if not matches:
        return schedules(rng)
    v = matches[0]
    return item(f"Di {context(rng)}, pemantauan P dimulai pada menit 0 dan diulang tiap {a} menit. "
                f"Pemantauan Q dimulai pada menit {phase} dan diulang tiap {b} menit. "
                f"Kapan pertama kali keduanya berjalan bersama setelah menit 0?",
                v, numbers(rng, v, [a+b, a*b, v+a, v+b]),
                f"Periksa kelipatan {a} mulai dari {a}. Yang pertama berselisih kelipatan {b} "
                f"dari {phase} adalah {v}, karena {v} − {phase} = {v-phase} = {b} × {(v-phase)//b}.")


@exercise("Serial Figural")
def moving_markers(rng):
    cells = list(range(9))
    perimeter = [0, 1, 2, 5, 8, 7, 6, 3]
    start = rng.randrange(len(perimeter))
    stride = rng.choice((-2, -1, 1, 2))
    inner = rng.sample(cells, rng.choice((2, 3, 4)))
    while any(inner[step % len(inner)] == perimeter[(start+step*stride) % 8] for step in range(12)):
        inner = rng.sample(cells, len(inner))
    length = 1 + 2 * len(inner)
    frames = []
    for step in range(length):
        black = perimeter[(start+step*stride) % 8]
        ring = inner[step % len(inner)]
        frames.append("".join("1" if cell == black else "2" if cell == ring else "0" for cell in cells))
    correct = frames[-1]
    black = correct.index("1")
    ring = correct.index("2")
    neighboring = [(black, value) for value in cells if value != ring and value != black]
    neighboring += [(value, ring) for value in cells if value != black and value != ring]
    neighboring.sort(key=lambda pair: abs(pair[0]-black)+abs(pair[1]-ring))
    wrong = ["".join("1" if v == pair[0] else "2" if v == pair[1] else "0" for v in cells)
             for pair in neighboring[:4]]
    direction = "searah" if stride > 0 else "berlawanan arah"
    positions = ", ".join(position_name(value) for value in inner)
    return item("Amati urutan panel. Lingkaran hitam bergerak dengan langkah tetap di tepi. "
                "Lingkaran kosong mengulang lintasannya sendiri. Panel mana yang berikutnya?",
                correct, wrong,
                f"Lingkaran hitam maju {abs(stride)} petak {direction} jarum jam di tepi, sehingga "
                f"berada di {position_name(black)}. Siklus lingkaran kosong ialah {positions}, "
                f"sehingga posisi berikutnya {position_name(ring)}.",
                figures={"layout": "sequence", "panels": frames[:-1]})


def position_name(cell):
    return f"baris {cell//3+1}, kolom {cell%3+1}"


def move(grid, transform):
    result = ["0"]*9
    for index, value in enumerate(grid):
        row, col = divmod(index, 3)
        new_row, new_col = transform(row, col)
        result[new_row*3+new_col] = value
    return "".join(result)


TRANSFORMS = {
    "tetap": lambda r, c: (r, c),
    "putar 90° searah jarum jam": lambda r, c: (c, 2-r),
    "putar 180°": lambda r, c: (2-r, 2-c),
    "putar 90° berlawanan arah jarum jam": lambda r, c: (2-c, r),
    "cermin kiri–kanan": lambda r, c: (r, 2-c),
    "cermin atas–bawah": lambda r, c: (2-r, c),
    "cermin pada diagonal kiri atas–kanan bawah": lambda r, c: (c, r),
    "cermin pada diagonal kanan atas–kiri bawah": lambda r, c: (2-c, 2-r),
}
SWAP = str.maketrans("12", "21")


def patterns(grid):
    return {(name, swap): move(grid, transform).translate(SWAP) if swap else move(grid, transform)
            for name, transform in TRANSFORMS.items() for swap in (False, True)}


def marks(rng, fills=3, rings=2):
    data = ["1"]*fills+["2"]*rings+["0"]*(9-fills-rings)
    rng.shuffle(data)
    return "".join(data)


def nearby(rng, correct, distractors):
    distractors = sorted(set(distractors)-{correct})
    rng.shuffle(distractors)
    return distractors[:4]


@exercise("Analogi Figural")
def transfer(rng):
    first, target = marks(rng), marks(rng, rng.choice((2, 3, 4)), 1)
    mapped, results = patterns(first), patterns(target)
    possible = [rule for rule, board in mapped.items() if list(mapped.values()).count(board) == 1
                and rule != ("tetap", False) and len(set(results.values())) >= 5]
    if not possible:
        return transfer(rng)
    name, swap = rule = rng.choice(possible)
    correct = results[rule]
    wrong = [results[(name, not swap)]]
    wrong.extend(nearby(rng, correct, set(results.values())-{wrong[0]})[:3])
    return item("Panel pertama berubah menjadi panel kedua. Pilih hasil ketika perubahan yang sama "
                "diterapkan pada panel ketiga.", correct, wrong,
                f"Aturan posisi: {name}. " + ("Setelah itu, lingkaran hitam dan kosong saling bertukar jenis."
                                             if swap else "Jenis lingkaran tetap."),
                figures={"layout": "analogy", "panels": [first, mapped[rule], target]})


@exercise("Serial Figural")
def flip_sequence(rng):
    initial = marks(rng, 4, 1)
    first, second = rng.sample(list(TRANSFORMS)[4:], 2)
    rules = [first, second]
    frames = [initial]
    for index in range(5):
        board = move(frames[-1], TRANSFORMS[rules[index % 2]])
        frames.append(board.translate(SWAP) if index % 2 == 1 else board)
    correct = frames[-1]
    candidates = [
        (one, two) for one, two in product(list(TRANSFORMS)[4:], repeat=2) if one != two
        and all(
            (move(old, TRANSFORMS[(one, two)[index % 2]]).translate(SWAP) if index % 2 else
             move(old, TRANSFORMS[one])) == observed
            for index, (old, observed) in enumerate(zip(frames, frames[1:-1]))
        )
    ]
    if {move(frames[-2], TRANSFORMS[one]) for one, _ in candidates} != {correct}:
        return flip_sequence(rng)
    wrong = nearby(rng, correct, patterns(frames[-2]).values())
    if len(wrong) != 4:
        return flip_sequence(rng)
    return item("Dua jenis pencerminan berulang bergantian pada panel berikut. Pada setiap langkah genap "
                "lingkaran hitam dan kosong saling bertukar. Langkah pertama mengubah panel 1 ke panel 2. "
                "Pilih panel keenam.", correct, wrong,
                f"Langkah ganjil memakai {first} dan langkah genap memakai {second} dengan pertukaran jenis. "
                f"Perpindahan panel 5 ke panel 6 adalah langkah 5, jadi gunakan {first} dan biarkan jenisnya.",
                figures={"layout": "sequence", "panels": frames[:-1]})


@exercise("Analogi Figural")
def local_rule(rng):
    initial = marks(rng, 2, 2)
    other = marks(rng, 3, 2)
    row = rng.randrange(3)
    replace = rng.choice(("1", "2"))
    opposite = "1" if replace == "2" else "2"
    if replace not in initial[row*3:row*3+3] or replace not in other[row*3:row*3+3]:
        return local_rule(rng)

    def change(pattern, rule_row, before, after):
        return "".join(after if index//3 == rule_row and value == before else value
                       for index, value in enumerate(pattern))

    update = change(initial, row, replace, opposite)
    correct = change(other, row, replace, opposite)
    return build_local_item(rng, initial, row, replace, opposite, other, update, correct, change)


def build_local_item(rng, initial, row, replace, opposite, other, update, correct, change):
    wrong = nearby(rng, correct, (change(other, r, pre, post)
                   for r, pre, post in product(range(3), ("1", "2"), ("0", "1", "2")) if pre != post))
    labels = {"1": "hitam", "2": "kosong"}
    return item("Dari panel pertama ke panel kedua, hanya satu jenis lingkaran pada satu baris yang berubah "
                "menjadi jenis lain. Gunakan aturan yang sama pada panel ketiga. Mana hasilnya?",
                correct, wrong, f"Hanya lingkaran {labels[replace]} pada baris {row+1} yang menjadi lingkaran "
                f"{labels[opposite]}. Posisi dan tanda lain tetap.",
                figures={"layout": "analogy", "panels": [initial, update, other]})


MATRIX_OPERATIONS = {
    "isi jika tepat salah satu terisi": lambda a, b: a ^ b,
    "isi jika salah satu atau keduanya terisi": lambda a, b: a | b,
    "isi jika kedua petak terisi": lambda a, b: a & b,
    "isi jika petak pertama terisi dan petak kedua kosong": lambda a, b: a & ~b,
    "isi jika petak pertama kosong dan petak kedua terisi": lambda a, b: b & ~a,
    "isi jika status kedua petak sama": lambda a, b: ~(a ^ b) & 511,
}


@exercise("Matriks Figural")
def matrix(rng):
    description, operate = rng.choice(list(MATRIX_OPERATIONS.items()))
    column = rng.choice((False, True))

    def as_grid(value):
        return format(value, "09b")

    while True:
        pairs = [rng.sample(range(1, 511), 2) for _ in range(3)]
        axis_rows = [[x, y, operate(x, y)] for x, y in pairs]
        aligned = list(zip(*axis_rows)) if column else axis_rows
        if len(set(value for line in aligned for value in line)) != 9:
            continue
        rivals = [
            (test_axis, name)
            for test_axis, rows in (("baris", aligned), ("kolom", list(zip(*aligned))))
            for name, test_operation in MATRIX_OPERATIONS.items()
            if all(test_operation(x, y) == z for x, y, z in rows[:2])
        ]
        if len(rivals) == 1:
            break
    target = axis_rows[-1][-1]
    x, y = pairs[-1]
    wrong = nearby(rng, as_grid(target),
                   [as_grid(other(x, y)) for other in MATRIX_OPERATIONS.values()]
                   + [as_grid(target ^ (1 << n)) for n in range(9)])
    cells = [position_name(index) for index, b in enumerate(as_grid(target)) if b == "1"]
    wording = "kolom" if column else "baris"
    return item("Lengkapi matriks dengan aturan per petak yang konsisten. Dua panel pertama pada setiap "
                "baris atau kolom menentukan panel ketiganya. Pilih panel untuk posisi kanan bawah.",
                as_grid(target), wrong,
                f"Aturan berlaku per {wording}: {description}. Terapkan pada {wording} ketiga. "
                + (f"Isi petak: {', '.join(cells)}." if cells else "Seluruh petak kosong."),
                figures={"layout": "matrix", "panels": [as_grid(value) for row in aligned for value in row][:-1]})


VERBAL_DOMAINS = [
    ("penilaian arsip", "berstatus salinan autentik", "memiliki tanda validasi", "memuat catatan koreksi"),
    ("audit pangan", "boleh diedarkan ke ritel", "memiliki sertifikat mutu", "masuk daftar penelusuran"),
    ("akses bengkel", "diizinkan memakai alat utama", "mengikuti pengarahan", "bertugas pada sif malam"),
    ("permintaan data", "mendapat akses terbatas", "memiliki izin tertulis", "diproses pekan ini"),
    ("pemantauan banjir", "boleh menjadi laporan resmi", "memiliki data waktu pengukuran", "berasal dari pos hulu"),
    ("penilaian penyimpanan", "diterima ke gudang dingin", "melewati pemeriksaan kemasan", "tiba sebelum siang"),
    ("pengelolaan inventaris", "boleh dipinjamkan", "sudah memiliki nomor aset", "ditandai untuk pemeriksaan ulang"),
    ("pembayaran mitra", "memenuhi syarat dibayar", "memiliki bukti serah terima", "berasal dari pemasok baru"),
    ("layanan kesehatan", "boleh dipindahkan ke jadwal baru", "memiliki persetujuan pasien", "berada di daftar tunggu khusus"),
    ("pemeriksaan alat", "lolos pemeriksaan awal", "sudah dikalibrasi pada bulan ini", "memiliki tiket perbaikan"),
    ("perpustakaan", "dapat dipinjam ke luar gedung", "tercatat dalam katalog", "berasal dari koleksi hibah"),
    ("pengadaan bahan", "masuk penawaran final", "sudah melewati tinjauan teknis", "diajukan oleh peserta baru"),
    ("penyusunan daftar", "masuk kelompok utama", "memiliki dokumen identitas lengkap", "sedang menunggu pembaruan alamat"),
    ("kelompok evakuasi", "boleh memimpin regu malam", "lulus latihan keselamatan", "berasal dari regu tambahan"),
    ("pemeriksaan lahan", "diterima sebagai hasil pengukuran", "memiliki rekaman titik awal", "diambil dari lereng timur"),
    ("perbaikan aset", "layak diuji di lapangan", "melewati pemeriksaan dasar", "diperbaiki pekan ini"),
    ("perizinan lapangan", "dapat diberi tanda persetujuan", "memiliki rencana pemulihan", "masuk jalur pemeriksaan cepat"),
    ("pengajuan naskah", "boleh masuk penyuntingan", "memiliki lampiran sumber", "diajukan oleh unit baru"),
    ("pengiriman benih", "boleh dikirim lintas zona", "memiliki bukti pemeriksaan hama", "tersimpan di rak bawah"),
    ("kendali lalu lintas", "boleh masuk rute prioritas", "memiliki izin lintas jalur", "menunggu di titik timur"),
    ("seleksi narasumber", "dapat mengisi sesi inti", "menyerahkan pernyataan konflik kepentingan", "diusulkan dari luar unit"),
    ("pengolahan rekaman", "boleh masuk rilis publik", "telah disamarkan identitasnya", "diambil pada jam sibuk"),
    ("validasi survei", "dapat masuk estimasi resmi", "mencatat asal responden", "dikumpulkan secara luring"),
    ("pengamanan gedung", "boleh mengakses ruang server", "memiliki kartu khusus", "bekerja sebagai teknisi pengganti"),
    ("pemetaan jalur", "diterima sebagai rute cadangan", "terverifikasi bisa dilalui", "berada di sisi utara"),
]


def quantified_case(rng, domain, rule):
    subject, a, b, c = domain
    categorical = {
        "A": a,
        "B": b,
        "C": c,
        "a": f"tidak {a}",
        "b": f"tidak {b}",
        "c": f"tidak {c}",
    }

    def relation(condition):
        quantifier, x, y = condition
        first, second = categorical[x], categorical[y]
        end = f"juga {second}" if y.isupper() else second
        if quantifier == "all":
            return f"Setiap entri yang {first} {end}."
        if quantifier == "none":
            return f"Tidak ada entri yang sekaligus {first} dan {second}."
        return f"Ada entri yang {first} dan {second}."

    first, second, *options = rule
    universe = list(product((False, True), repeat=3))

    def predicate(condition, model):
        quantifier, x, y = condition
        ix, iy = "ABC".index(x.upper()), "ABC".index(y.upper())
        subset = [entry[iy] == y.isupper() for entry in model if entry[ix] == x.isupper()]
        return {"all": all(subset), "none": not any(subset), "some": any(subset)}[quantifier]

    models = [
        [entry for entry, exists in zip(universe, membership) if exists]
        for membership in product((False, True), repeat=len(universe))
    ]
    compatible = [record for record in models if predicate(first, record) and predicate(second, record)]
    assert compatible
    winners = [candidate for candidate in options if all(predicate(candidate, record) for record in compatible)]
    assert len(winners) == 1, (subject, rule, winners)
    winner, = winners
    wrong = [relation(candidate) for candidate in options if candidate != winner]
    explanations = (
        f"Premis pertama menjadikan kondisi “{b}” syarat bagi entri yang “{a}”. "
        f"Entitas yang “{c}” pada premis kedua tidak memenuhi syarat itu. "
        "Karena premis menyatakan ada entri seperti itu, kita memperoleh satu contoh yang mendukung simpulan.",
        f"Setiap entri yang “{a}” juga “{b}”. Menurut premis kedua, kelompok dengan sifat “{b}” "
        f"tidak memiliki sifat “{c}”. Larangan itu ikut berlaku pada seluruh kelompok pertama.",
        f"Entri yang “{a}” wajib “{b}”. Entri dengan sifat “{b}” wajib “{c}”. "
        "Kedua implikasi dapat dirangkai mengikuti arahnya tanpa menganggap kebalikannya berlaku.",
        f"Gunakan entri berwujud nyata dari premis kedua, yang “{a}” dan “{c}”. "
        f"Premis pertama menjamin bahwa entri itu juga “{b}”. Jadi ada entri yang sekaligus "
        "memiliki dua sifat yang disebut dalam jawaban.",
    )
    index = LOGIC_RULES.index(rule)
    return item(
        f"Dalam {subject}, laporan memakai kata entri untuk satu objek yang sedang dinilai. "
        f"{relation(first)} {relation(second)} Simpulan mana yang pasti benar?",
        relation(winner), wrong,
        explanations[index])


LOGIC_RULES = [
    (("all", "A", "B"), ("some", "C", "b"), ("some", "C", "a"),
     ("all", "C", "a"), ("some", "A", "C"), ("all", "B", "A"), ("none", "A", "C")),
    (("all", "A", "B"), ("none", "B", "C"), ("none", "A", "C"),
     ("some", "C", "a"), ("all", "c", "A"), ("all", "B", "A"), ("some", "B", "A")),
    (("all", "A", "B"), ("all", "B", "C"), ("all", "A", "C"),
     ("all", "C", "A"), ("some", "A", "B"), ("all", "C", "B"), ("none", "A", "C")),
    (("all", "A", "B"), ("some", "A", "C"), ("some", "B", "C"),
     ("all", "B", "A"), ("all", "C", "B"), ("none", "C", "a"), ("all", "A", "C")),
]


def register_logic(domain, rule):
    @exercise("Silogisme")
    def build(rng):
        return quantified_case(rng, domain, rule)
    return build


for index, domain in enumerate(VERBAL_DOMAINS):
    for offset in (0, 1):
        register_logic(domain, LOGIC_RULES[(2*index+offset) % len(LOGIC_RULES)])


def register_evidence(evidence, answer, distractors, index):
    @exercise("Penalaran Induktif")
    def build(rng):
        fourth = (
            "Perbandingan itu belum memberi alasan untuk memilih hipotesis mana pun.",
            "Cukup ulangi pengamatan pada kelompok pertama untuk menyatakan hasilnya berlaku pada semua kelompok.",
            "Pengecualian yang ditemukan membuat seluruh pengamatan lain tidak dapat dipakai.",
            "Perbedaan hasil dapat diabaikan karena jumlah pengamatan belum disebutkan lengkap.",
        )[index % 4]
        prompts = (
            "Simpulan mana yang paling didukung bukti tersebut?",
            "Apa penilaian yang paling dapat dipertahankan dari catatan ini?",
            "Apa inferensi yang paling masuk akal bila informasi tersebut dibaca bersama?",
            "Jika hasil itu disampaikan tanpa melampaui data, apa pernyataan yang tepat?",
        )
        if "belum" in answer.lower() or "perlu" in answer.lower():
            principle = ("Jawaban mempertahankan batas pembanding dalam catatan. "
                         "Perubahan yang terjadi bersamaan atau kelompok yang belum terwakili "
                         "tidak boleh dianggap sudah dikendalikan.")
        else:
            principle = ("Jawaban mengaitkan pola hasil dengan perbedaan kondisi yang disebut "
                         "dalam catatan. Catatan mendukung dugaan itu tanpa membuktikan sebab tunggal "
                         "atau menjamin hasil yang sama di semua kondisi.")
        return item(f"{evidence} {prompts[index % 4]}", answer, [*distractors, fourth],
                    f"{answer} {principle} Kesimpulan “{distractors[0].rstrip('.')}” melampaui atau bertentangan dengan pengamatan.")
    return build


for index, line in enumerate((ROOT/"tools"/"tiu_induktif.tsv").read_text().splitlines()[1:]):
    evidence, answer, *distractors = line.split("\t")
    register_evidence(evidence, answer, distractors, index)




@exercise("Berhitung")
def successive_changes(rng):
    start, end = rng.sample(range(6, 18), 2)
    total = rng.randint(12, 35)
    multiplier = rng.choice((2, 3, 4))
    answer = total*(end-start)*multiplier
    return item(
        f"Diketahui x = {total} × {start} dan y = {total} × {end}. "
        f"Hitung {multiplier}y − {multiplier}x.",
        answer, numbers(rng, answer, [total*(start-end)*multiplier, (end-start)*total,
                                      (start+end)*total*multiplier, total*(multiplier*end-start)]),
        f"Faktorkan pengali bersama: {multiplier} × {total} × ({end} − {start}) = {answer}. "
        "Tanda selisih mengikuti urutan y dikurangi x.")


@exercise("Berhitung")
def inverse_fraction(rng):
    denominator = rng.randint(5, 13)
    sold = rng.randint(1, denominator-2)
    left = rng.randint(6, 19)*(denominator-sold)
    multiplier = left//(denominator-sold)
    answer = multiplier*denominator
    return item(f"Setelah {sold}/{denominator} dari suatu bilangan dikurangi dari bilangan itu, "
                f"hasilnya {left}. Berapa bilangan semula?", answer,
                numbers(rng, answer, [left, left+sold, denominator*left, multiplier*sold]),
                f"Bagian tersisa ialah {denominator-sold}/{denominator}. Satu bagian dari {denominator} "
                f"bernilai {left} ÷ {denominator-sold} = {multiplier}. Bilangan semula {answer}.")


@exercise("Deret Angka")
def alternating_sign(rng):
    start = rng.randint(4, 22)
    step = rng.randint(1, 7)
    magnitude = [start + index*step for index in range(7)]
    a = rng.choice((-1, 1))
    values = [a*(-1)**index*value for index, value in enumerate(magnitude)]
    next_value = values[-1]
    wrong = [-next_value, -values[-2], next_value+a*step, next_value-2*a*step]
    return item(f"Deret berikut memiliki pola tanda dan nilai mutlak yang teratur. "
                f"Tentukan suku berikutnya: {', '.join(map(str, values[:-1]))}, …", next_value, wrong,
                f"Tanda berganti setiap langkah. Nilai mutlaknya bertambah {step} dari {magnitude[-2]} "
                f"menjadi {magnitude[-1]}. Setelah {values[-2]}, tanda harus berlawanan, jadi {next_value}.")


@exercise("Deret Angka")
def blocks_of_three(rng):
    start, factor, added = rng.randint(4, 22), rng.randint(2, 4), rng.randint(3, 9)
    values = [start]
    for index in range(8):
        value = values[-1]
        values.append((value+added, value*factor, value-1)[index % 3])
    answer = values[-1]
    return item(f"Tiga operasi berulang dengan urutan yang sama. Tentukan suku yang kosong: "
                f"{', '.join(map(str, values[:-1]))}, …", answer,
                numbers(rng, answer, [values[-2]*factor, values[-2]-1, values[-2]+factor, values[-2]*added]),
                f"Siklus operasinya tambah {added}, kali {factor}, lalu kurangi 1. "
                f"Operasi pada suku terakhir adalah kali {factor}, maka {values[-2]} × {factor} = {answer}.")


@exercise("Perbandingan Kuantitatif")
def error_rates(rng):
    a, b = rng.sample(range(3, 11), 2)
    p, q = rng.sample(range(9, 16), 2)
    answer = "Risiko di P lebih tinggi" if a>b else "Risiko di Q lebih tinggi"
    options = ["Risiko di P lebih tinggi", "Risiko di Q lebih tinggi", "Kedua risiko sama",
               "Setiap lokasi memiliki risiko lebih dari 50%", "Perbandingan memerlukan total kedua lokasi yang sama"]
    return item(f"Dalam pemeriksaan acak, P menemukan {a*p} kesalahan pada {20*p} unit, sementara Q "
                f"menemukan {b*q} kesalahan pada {20*q} unit. Jika proporsi kesalahan itu dipakai "
                f"sebagai taksiran risiko, mana yang tepat?",
                answer, [choice for choice in options if choice != answer],
                f"Setarakan penyebut: P = {a}/20 dan Q = {b}/20. Bandingkan pembilang, "
                f"bukan jumlah kesalahan mentah. {answer}.")


@exercise("Perbandingan Kuantitatif")
def threshold_price(rng):
    unit_a = rng.randint(6, 13)
    unit_b = unit_a-rng.randint(2, 4)
    known = rng.randint(8, 18)
    base = known*(unit_a-unit_b)
    return item(f"Paket P tidak mengenakan biaya awal dan berbiaya Rp{unit_a}.000 per unit. Paket Q "
                f"berbiaya awal Rp{base}.000 dan Rp{unit_b}.000 per unit. Berapa unit yang membuat kedua "
                "total biaya tepat sama?", known,
                numbers(rng, known, [base//unit_a, base//unit_b, known-1, known+1]),
                f"Setiap unit Q lebih murah Rp{unit_a-unit_b}.000. Agar biaya tetap Rp{base}.000 tertutup "
                f"tepat, diperlukan {base} ÷ {unit_a-unit_b} = {known} unit.")


@exercise("Soal Cerita")
def weighted_delivery(rng):
    total = rng.randint(12, 34)
    delay = rng.randint(2, 7)
    target = rng.randint(13, 27)
    gain = rng.randint(3, 8)
    units = total*target+delay*gain
    answer = total+delay
    return item(f"Unit distribusi menjadwalkan penanganan {units} paket. Selama {delay} jam pertama "
                f"lajunya hanya {gain} paket per jam. Pada jam-jam berikutnya sistem kembali normal "
                f"dan laju naik menjadi {target} paket per jam. Berapa jam waktu total yang diperlukan?",
                answer, numbers(rng, answer, [total, total+1, total-delay, delay+1]),
                f"Tahap awal menyelesaikan {delay*gain} paket. Sisa {total*target} paket dibagi laju "
                f"{target} paket/jam, perlu {total} jam. Tambahkan {delay} jam awal menjadi {answer} jam.")


@exercise("Soal Cerita")
def shortlist(rng):
    desired = rng.randint(160, 360)
    reserve = rng.randint(13, 27)
    size = rng.randint(14, 32)
    target = desired+reserve
    trips = (target+size-1)//size
    return item(f"Satu unit layanan harus membawa {desired} berkas ke balai arsip dan {reserve} berkas cadangan. "
                f"Satu peti menampung maksimal {size} berkas. Jika setiap perjalanan membawa tepat satu peti "
                f"dan kedua jenis boleh dicampur, berapa perjalanan minimum?",
                trips, numbers(rng, trips, [desired//size, target//size, trips+1,
                            (desired+size-1)//size+(reserve+size-1)//size]),
                f"Gabungkan {target} berkas. {trips-1} peti hanya memuat {(trips-1)*size} berkas, sedangkan "
                f"{trips} peti mampu memuat {trips*size}. Jadi minimumnya {trips} perjalanan.")


@exercise("Soal Cerita")
def water_blend(rng):
    batch = rng.randint(20, 55)*2
    target = rng.choice((25, 30, 40, 45))
    low = target-rng.randint(8, 15)
    high = target+(target-low)
    return item(f"Pos uji menyiapkan {batch} liter campuran dengan konsentrasi {target}%, memakai hanya larutan "
                f"{low}% dan {high}%, dengan volume dapat dijumlahkan. Berapa liter larutan {high}% yang diperlukan?",
                batch//2, numbers(rng, batch//2, [batch, batch*target//100, batch*low//100, batch*high//100]),
                f"{target}% persis berada di tengah {low}% dan {high}%. Agar selisih kadar terhadap target "
                f"seimbang, kedua volume harus sama, yaitu {batch} ÷ 2 = {batch//2} liter.")




def shift_board(grid, dr, dc):
    return move(grid, lambda row, col: ((row + dr) % 3, (col + dc) % 3))


@exercise("Serial Figural")
def sliding_rows(rng):
    current = marks(rng, 2, 3)
    dr, dc = rng.choice(((-1, 1), (1, 1), (1, -1), (-1, -1)))
    frames = [current]
    for index in range(4):
        shifted = shift_board(frames[-1], dr, dc)
        frames.append(shifted.translate(SWAP) if index % 2 else shifted)
    correct = frames[-1]
    options = [shift_board(frames[-2], candidate_r, candidate_c).translate(SWAP)
               for candidate_r, candidate_c in product((-1, 0, 1), repeat=2)]
    if len(set(options)) < 5:
        return sliding_rows(rng)
    wrong = nearby(rng, correct, [*options, correct.translate(SWAP)])
    vertical, horizontal = ("atas" if dr < 0 else "bawah"), ("kiri" if dc < 0 else "kanan")
    contenders = [
        (x, y) for x, y in product((-1, 1), repeat=2)
        if all((shift_board(old, x, y).translate(SWAP) if index % 2 else shift_board(old, x, y)) == observed
               for index, (old, observed) in enumerate(zip(frames, frames[1:-1])))
    ]
    if {shift_board(frames[-2], x, y).translate(SWAP) for x, y in contenders} != {correct}:
        return sliding_rows(rng)
    return item("Setiap langkah menggeser semua lingkaran satu petak secara diagonal. Lingkaran yang keluar "
                "di satu tepi masuk lewat tepi seberangnya. Setiap langkah genap, jenis kedua lingkaran juga "
                "bertukar. Dari panel 1 ke panel 2 adalah langkah pertama. Pilih panel kelima.",
                correct, wrong,
                f"Setiap posisi digeser satu baris ke {vertical} dan satu kolom ke {horizontal}. "
                "Perpindahan panel 4 ke 5 adalah langkah genap, jadi posisi bergeser dan jenis lingkaran bertukar.",
                figures={"layout": "sequence", "panels": frames[:-1]})


@exercise("Serial Figural")
def accumulation(rng):
    path = rng.choice((
        [0, 1, 2, 5, 4, 3, 6, 7, 8],
        [2, 1, 0, 3, 4, 5, 8, 7, 6],
        [0, 3, 6, 7, 4, 1, 2, 5, 8],
        [6, 3, 0, 1, 4, 7, 8, 5, 2],
    ))
    if rng.choice((True, False)):
        path = path[::-1]
    offset = rng.randrange(9)
    path = path[offset:] + path[:offset]
    # Keep the growing set separate from a static calibration mark.
    start_length = rng.choice((2, 3, 4))
    ring = path[-1]
    def frame(filled):
        return "".join("1" if value in filled else "2" if value == ring else "0" for value in range(9))

    frames = [frame(path[:length]) for length in range(start_length, start_length+4)]
    choices = [frame([*path[:start_length+3], cell])
               for cell in range(9) if cell not in path[:start_length+3] and cell != ring]
    target = frame(path[:start_length+4])
    incorrect_position = [frame([*path[:start_length+2], cell])
                          for cell in range(9) if cell not in path[:start_length+2] and cell != ring]
    wrong = nearby(rng, target, [*choices, frames[-1], *incorrect_position])
    if len(wrong) < 4:
        return accumulation(rng)
    # Share the complete route, so the question assesses tracing it rather than guessing a hidden turn.
    route = " → ".join(f"({v//3+1},{v%3+1})" for v in path[:-1])
    return item(f"Lingkaran hitam bertambah satu pada setiap panel tanpa menghapus yang lama. "
                f"Lintasannya mengikuti urutan (baris, kolom): {route}. Lingkaran kosong tetap. "
                "Panel mana yang berikutnya?", target, wrong,
                f"Urutan sudah terisi sampai {position_name(path[start_length+2])}. "
                f"Tambahkan satu lingkaran hitam pada {position_name(path[start_length+3])}; "
                "lingkaran hitam sebelumnya dan lingkaran kosong tidak berubah.",
                figures={"layout": "sequence", "panels": frames})


@exercise("Analogi Figural")
def mixed_transform(rng):
    x, z = marks(rng, 2, 3), marks(rng, 3, 2)
    rules = [(a, b) for a, b in product(list(TRANSFORMS)[1:], repeat=2) if a != b]

    def separate(grid, rule):
        first, second = rule
        p = move("".join("1" if c == "1" else "0" for c in grid), TRANSFORMS[first])
        q = move("".join("2" if c == "2" else "0" for c in grid), TRANSFORMS[second])
        if any(a != "0" and b != "0" for a, b in zip(p, q)):
            return None
        return "".join(a if b == "0" else b for a, b in zip(p, q))

    candidates = {rule: (separate(x, rule), separate(z, rule)) for rule in rules}
    matches = [rule for rule, (a,b) in candidates.items() if a and b
               and list(value[0] for value in candidates.values()).count(a) == 1]
    finals = [values[1] for values in candidates.values() if values[1]]
    if not matches or len(set(finals)) < 5:
        return mixed_transform(rng)
    first, second = rule = rng.choice(matches)
    mid, answer = candidates[rule]
    return item("Lingkaran hitam dan lingkaran kosong menjalani dua perubahan posisi berbeda. "
                "Tidak ada tanda baru atau posisi yang bertumpuk. Dari panel 1 ke 2, kenali kedua "
                "perubahan, kemudian terapkan keduanya pada panel 3.", answer,
                nearby(rng, answer, finals),
                f"Untuk lingkaran hitam, gunakan aturan {first}. Untuk lingkaran kosong, gunakan "
                f"aturan {second}. Jejak tiap jenis harus tetap mengikuti perubahannya sendiri.",
                figures={"layout": "analogy", "panels": [x, mid, z]})


@exercise("Matriks Figural")
def rotation_matrix(rng):
    while True:
        name = rng.choice(list(TRANSFORMS)[1:])
        transform = TRANSFORMS[name]
        inverted = rng.choice((True, False))
        along_columns = rng.choice((True, False))

        def apply(grid, transformation, invert):
            transformed = move(grid, transformation)
            return transformed.translate(str.maketrans("01", "10")) if invert else transformed

        lines = []
        for _ in range(3):
            start = marks(rng, rng.choice((2, 3, 4)), 0)
            middle = apply(start, transform, inverted)
            lines.append([start, middle, apply(middle, transform, inverted)])
        if len({panel for line in lines for panel in line}) < 7:
            continue
        aligned = [list(col) for col in zip(*lines)] if along_columns else lines
        candidates = []
        for axis, rows in (("baris", aligned), ("kolom", list(zip(*aligned)))):
            observations = [(a, b) for i, row in enumerate(rows)
                            for j, (a, b) in enumerate(zip(row, row[1:])) if (i, j) != (2, 1)]
            for transform_name, invert in product(TRANSFORMS, (False, True)):
                test = TRANSFORMS[transform_name]
                if all(apply(first, test, invert) == second for first, second in observations):
                    candidates.append((axis, transform_name, invert))
        if len(candidates) == 1:
            break
    answer = lines[-1][-1]
    alternatives = {apply(lines[-1][1], method, invert)
                    for method, invert in product(TRANSFORMS.values(), (False, True))}
    if len(alternatives) < 5:
        alternatives.update(format(int(answer, 2) ^ (1 << index), "09b") for index in range(9))
    wrong = nearby(rng, answer, alternatives)
    axis = "kolom" if along_columns else "baris"
    return item("Cari perubahan yang sama dari satu panel ke panel berikutnya pada setiap baris atau "
                "setiap kolom. Perubahan bisa berupa pemindahan posisi petak dan pertukaran petak isi "
                "dengan petak kosong. Pilih panel kanan bawah.",
                answer, wrong, f"Pola konsisten terdapat pada setiap {axis}. Terapkan {name}"
                + (" lalu tukarkan petak terisi dengan petak kosong" if inverted else " dan pertahankan status petak")
                + f" pada panel kedua di {axis} ketiga.",
                figures={"layout": "matrix", "panels": [cell for row in aligned for cell in row][:-1]})


QUOTAS = {
    "Silogisme": 3, "Penalaran Induktif": 4, "Analitis": 3, "Berhitung": 4,
    "Deret Angka": 3, "Perbandingan Kuantitatif": 3, "Soal Cerita": 4,
    "Serial Figural": 4, "Analogi Figural": 3, "Matriks Figural": 4,
}


def build_package(package, seen_stems, seen_figures, used_verbal):
    rng = Random(f"skd-2026-tiu-{package}")
    keys = list(LETTERS)*7
    rng.shuffle(keys)
    output = []
    for topic, count in QUOTAS.items():
        builders = BANK[topic]
        order = [*builders]
        rng.shuffle(order)
        for offset in range(count):
            for step in range(1000):
                build = order[(offset+step) % len(order)]
                if topic in ("Silogisme", "Penalaran Induktif") and build in used_verbal:
                    continue
                row = build(rng)
                if topic in ("Silogisme", "Penalaran Induktif"):
                    used_verbal.add(build)
                if "figural" in row:
                    identifier = tuple(row["figural"]["panels"])
                    if identifier in seen_figures:
                        continue
                    seen_figures.add(identifier)
                else:
                    if row["soal"] in seen_stems:
                        continue
                    seen_stems.add(row["soal"])
                break
            else:
                raise RuntimeError(f"Tidak memperoleh soal unik untuk {topic}")
            answer, *wrong = row.pop("pilihan")
            rng.shuffle(wrong)
            key = keys[len(output)]
            wrong.insert(LETTERS.index(key), answer)
            row.update(topik=topic, opsi=dict(zip(LETTERS, wrong)), kunci=key)
            output.append(row)
    return output


def main():
    stems = set()
    figures = set()
    used_verbal = set()
    for package in range(40, 59):
        output = build_package(package, stems, figures, used_verbal)
        directory = ROOT / f"part{package}"
        directory.mkdir(exist_ok=True)
        (directory/"tiu.json").write_text(json.dumps(output, ensure_ascii=False, indent=2)+"\n")
    print(f"{len(stems)} soal teks TIU dan {len(figures)} rangkaian figural berbeda.")


if __name__ == "__main__":
    main()
