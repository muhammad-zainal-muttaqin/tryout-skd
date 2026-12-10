"""Validate, assemble, and render the original SKD CPNS 2026 practice packages."""

from collections import Counter
from html import escape
from pathlib import Path
from textwrap import indent
import argparse
import json
import re
import shutil

from figural_png import save_image
from generate_tiu import QUOTAS as TIU_QUOTAS

ROOT = Path(__file__).resolve().parents[1]
PACKAGES = tuple(range(40, 59))
LETTERS = "ABCDE"
REGULATION = "https://data-jdih.menpan.go.id/dokumen/2026kepmenpanrb674.pdf#page=15"
DRILL_PACKAGE = 41
TIU_DRILLS = {
    "numerik": ("Numerik", (42, 46, 48, 53)),
    "verbal": ("Verbal", (31, 36, 39)),
    "figural": ("Figural", (55, 61, 62)),
}
PARTS = {
    "TWK": ("Tes Wawasan Kebangsaan", 30),
    "TIU": ("Tes Intelegensia Umum", 35),
    "TKP": ("Tes Karakteristik Pribadi", 45),
}
TWK_TOPICS = {"Nasionalisme", "Integritas", "Bela Negara", "Empat Konsensus Kebangsaan", "Bahasa Indonesia"}
TKP_TOPICS = {"Pelayanan Publik", "Jejaring Kerja", "Sosial Budaya", "Adaptasi TIK", "Profesionalisme", "Anti Radikalisme"}


def normalize(text):
    return " ".join(re.findall(r"\w+", text.casefold()))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_package(number):
    base = ROOT / f"part{number}"
    result = []
    for part, (_, count) in PARTS.items():
        file = base / f"{part.lower()}.json"
        rows = json.loads(file.read_text(encoding="utf-8"))
        require(isinstance(rows, list) and len(rows) == count, f"{file} harus berisi {count} soal")
        labels = Counter(row["topik"] for row in rows)
        if part == "TWK":
            require(labels == dict.fromkeys(TWK_TOPICS, 6), f"Cakupan TWK {number}: {labels}")
        elif part == "TIU":
            require(labels == TIU_QUOTAS, f"Cakupan TIU {number}: {labels}")
        else:
            require(set(labels) == TKP_TOPICS and all(value in (7, 8) for value in labels.values()),
                    f"Cakupan TKP {number}: {labels}")
        counts = Counter(row.get("kunci") for row in rows)
        require(set(counts) == set(LETTERS), f"Distribusi kunci {part} {number}: {counts}")
        for question in rows:
            identifier = len(result) + 1
            location = f"Paket {number}, soal {identifier}"
            options = question["opsi"]
            require(set(options) == set(LETTERS) and len({" ".join(value.casefold().split()) for value in options.values()}) == 5,
                    f"{location}: lima pilihan harus berbeda")
            require(all(value.strip() for value in options.values()), f"{location}: pilihan kosong")
            require(question["kunci"] in options, f"{location}: kunci tidak valid")
            require(len(question["soal"].strip()) >= 24 and len(question["pembahasan"].strip()) >= 32,
                    f"{location}: soal atau pembahasan tidak lengkap")
            if part == "TKP":
                scores = question["skor"]
                require(set(scores) == set(LETTERS) and sorted(scores.values()) == [1, 2, 3, 4, 5],
                        f"{location}: skor TKP tidak valid")
                require(scores[question["kunci"]] == 5, f"{location}: kunci TKP tidak sesuai skor 5")
                discussed = re.findall(r"\b([A-E]) \(([1-5]) poin\)", question["pembahasan"])
                require(len(discussed) == 5 and {letter: int(value) for letter, value in discussed} == scores,
                        f"{location}: pembahasan harus menjelaskan skor kelima opsi")
            figures = question.get("figural")
            if figures:
                panels = figures["panels"]
                layout = figures["layout"]
                require(part == "TIU" and (layout, len(panels)) in
                        {("sequence", 4), ("sequence", 5), ("sequence", 6), ("sequence", 8),
                         ("analogy", 3), ("matrix", 8)},
                        f"{location}: susunan panel tidak valid")
                require(all(re.fullmatch(r"[012]{9}", panel) for panel in [*panels, *options.values()]),
                        f"{location}: data gambar tidak valid")
            data = {"no": identifier, "bagian": part, **question}
            result.append(data)
    return result


def blocks(text):
    return "\n".join(
        "<p>" + "<br>\n".join(escape(line) for line in paragraph.splitlines()) + "</p>"
        for paragraph in text.strip().split("\n\n") if paragraph.strip()
    )


def grid_text(panel):
    signs = {"0": "–", "1": "hitam", "2": "lingkaran kosong"}
    return " / ".join(", ".join(signs[sign] for sign in panel[index:index+3]) for index in (0, 3, 6))


def figure(directory, panels, columns, alt, style="circle", *, prefix=""):
    src, width, height = save_image(directory / "images", panels, columns, style)
    return (f'<img src="{prefix}{src}" width="{width}" height="{height}" alt="{escape(alt)}" '
            'loading="lazy" decoding="async">')


def figural_prompt(directory, data, *, prefix=""):
    layout = data["layout"]
    panels = data["panels"]
    if layout == "matrix":
        descriptions = "; ".join(f"Panel baris {i//3+1}, kolom {i%3+1}: {grid_text(panel)}"
                                  for i, panel in enumerate(panels))
        return figure(directory, [*panels, None], 3, descriptions + "; tanda tanya pada panel kanan bawah.",
                      "tile", prefix=prefix)
    output = []
    for index, panel in enumerate(panels, start=1):
        description = f"Panel {index}: {grid_text(panel)}"
        output.append(f"<figure>{figure(directory, [panel], 1, description, prefix=prefix)}"
                      f"<figcaption>{index}</figcaption></figure>")
    answer_position = len(panels) + 1
    output.append(f"<figure>{figure(directory, [None], 1, 'Posisi panel jawaban', prefix=prefix)}"
                  f"<figcaption>{answer_position}</figcaption></figure>")
    return '<div class="figure-sequence">' + "".join(output) + "</div>"


def score_line(row):
    if row["bagian"] == "TKP":
        scores = " · ".join(f"{key} = {row['skor'][key]}" for key in LETTERS)
        return f"<p><strong>Pilihan bernilai 5: {row['kunci']}</strong><br>Skor opsi: {scores}</p>"
    return f"<p><strong>Kunci jawaban: {row['kunci']}</strong></p>"


def question_images(directory, row, *, prefix=""):
    figures = row.get("figural")
    if not figures:
        return "", "", None
    style = "tile" if figures["layout"] == "matrix" else "circle"
    prompt = figural_prompt(directory, figures, prefix=prefix)
    key_panel = row["opsi"][row["kunci"]]
    answer = figure(directory, [key_panel], 1, "Panel jawaban: " + grid_text(key_panel), style, prefix=prefix)
    return prompt, answer, style


def option_items(directory, row, style, *, prefix="", input_name=None):
    options = []
    for key in LETTERS:
        choice = row["opsi"][key]
        if style:
            alt = grid_text(choice) if input_name else f"Pilihan {key}: {grid_text(choice)}"
            content = figure(directory, [choice], 1, alt, style, prefix=prefix)
        else:
            content = "<br>".join(escape(line) for line in choice.splitlines()) if input_name else blocks(choice)
        if input_name:
            options.append(f'<li><label class="practice-choice">'
                           f'<input type="radio" name="{input_name}" value="{key}">'
                           f'<span class="option-label">{key}.</span>'
                           f'<span class="practice-choice-body">{content}</span></label></li>')
        else:
            options.append(f'<li><span class="option-label">{key}.</span><div>{content}</div></li>')
    return "\n".join(options)


def article(directory, row):
    number, topic = row["no"], escape(row["topik"])
    prompt_image, answer_image, style = question_images(directory, row)
    options = option_items(directory, row, style)
    option_class = "options figure-options" if style else "options"
    return f"""<article class="question" id="soal-{number}" aria-labelledby="judul-{number}">
  <h3 id="judul-{number}">Soal {number}</h3>
  <p class="question-topic">{topic}</p>
  {blocks(row['soal'])}
  {prompt_image}
  <ul class="{option_class}" aria-label="Pilihan jawaban">
    {options}
  </ul>
  <details>
    <summary>Lihat pembahasan<span class="visually-hidden"> soal {number}</span></summary>
    <div class="explanation">
      {score_line(row)}
      {blocks(row['pembahasan'])}
      {answer_image}
    </div>
  </details>
</article>"""


def section(directory, code, title, rows):
    first, last = rows[0]["no"], rows[-1]["no"]
    anchor = code.lower()
    links = "\n".join(f'<li><a href="#soal-{n}" aria-label="Soal {n}">{n}</a></li>'
                      for n in range(first, last+1))
    items = "\n".join(article(directory, row) for row in rows)
    return f"""<section id="{anchor}" class="subject" aria-labelledby="judul-{anchor}">
  <header class="section-heading">
    <h2 id="judul-{anchor}">{code}</h2>
    <p>{title} · Soal {first}–{last}</p>
  </header>
  <nav class="number-nav" aria-label="Nomor soal {code}"><ol>{links}</ol></nav>
  {items}
  <p class="section-end"><a href="#bagian">Kembali ke daftar bagian</a></p>
</section>"""


FONTS_HEAD = """  <link rel="icon" href="data:,">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Literata:opsz,wght@7..72,600;7..72,700&amp;family=Source+Sans+3:wght@400;600;700&amp;display=swap">"""


def masthead_html(*, root_prefix="", active=None):
    def cur(name):
        return ' aria-current="page"' if active == name else ""
    return f"""  <a class="skip-link" href="#konten-utama">Langsung ke isi</a>
  <header class="masthead">
    <div class="shell masthead-inner">
      <a class="site-name" href="{root_prefix}index.html"{cur("home")}>
        <span class="brand-mark" aria-hidden="true">
          <svg width="16" height="16" viewBox="0 0 16 16" fill="none">
            <rect x="2" y="2" width="5" height="5" rx="1" fill="currentColor"/>
            <rect x="9" y="2" width="5" height="5" rx="1" fill="currentColor" opacity=".55"/>
            <rect x="2" y="9" width="5" height="5" rx="1" fill="currentColor" opacity=".55"/>
            <rect x="9" y="9" width="5" height="5" rx="1" fill="currentColor"/>
          </svg>
        </span>
        <span>Try Out SKD</span>
      </a>
      <nav class="site-nav" aria-label="Menu utama">
        <a href="{root_prefix}materi-tiu.html"{cur("materi")}>Materi &amp; Contoh</a>
        <a href="{root_prefix}latihan-tiu.html"{cur("latihan")}>Latihan Soal</a>
        <a href="{root_prefix}index.html#paket-skd"{cur("paket")}>Paket SKD</a>
      </nav>
      <button class="theme-toggle" type="button" data-theme-toggle aria-pressed="false" aria-label="Ganti ke mode gelap">
        <svg width="15" height="15" viewBox="0 0 16 16" fill="none" aria-hidden="true">
          <path d="M8 1.5a6.5 6.5 0 1 0 6.5 6.5A5 5 0 0 1 8 1.5Z" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/>
        </svg>
        <span class="theme-toggle-text">Gelap</span>
      </button>
    </div>
  </header>"""


def package_html(number, directory, rows):
    sections = "\n".join(section(directory, code, title, [row for row in rows if row["bagian"] == code])
                         for code, (title, _) in PARTS.items())
    links = "\n".join(f'<li><a href="#{code.lower()}">{code}</a></li>' for code in PARTS)
    return f"""<!doctype html>
<html lang="id">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Paket {number}: Soal dan Pembahasan SKD | Try Out SKD</title>
{FONTS_HEAD}
  <link rel="stylesheet" href="../style.css">
  <script src="../theme.js"></script>
</head>
<body>
{masthead_html(root_prefix="../", active="paket")}
  <main class="shell" id="konten-utama">
    <header class="intro">
      <h1>Paket {number}</h1>
      <p>110 soal latihan SKD CPNS 2026 dan pembahasan. Acuan materi <a href="{REGULATION}">KepmenPANRB No. 674 Tahun 2026</a>.</p>
    </header>
    <nav class="section-nav" id="bagian" aria-label="Bagian Paket {number}" style="margin-top: 1.25rem;">
      <ul>{links}</ul>
    </nav>
    <div class="reading-column">{sections}</div>
    <footer class="site-footer">
      <p>Try Out SKD · <a href="#bagian">Kembali ke atas</a> · <a href="../materi-tiu.html">Materi &amp; Contoh TIU</a> · <a href="../index.html">Daftar Paket SKD</a></p>
    </footer>
  </main>
</body>
</html>
"""


def drill_article(directory, row, number):
    topic = escape(row["topik"])
    prefix = directory.name + "/"
    prompt_image, answer_image, style = question_images(directory, row, prefix=prefix)
    options = indent(option_items(directory, row, style, prefix=prefix, input_name=f"jawaban-{number}"), "        ")
    option_class = "options practice-options" + (" figure-options" if style else "")
    source = f"{prefix}index.html#soal-{row['no']}"
    return f"""<article class="question practice-question" id="latihan-{number}"
         aria-labelledby="judul-latihan-{number}" data-practice-question data-correct="{row['kunci']}">
  <h3 id="judul-latihan-{number}">Soal {number}</h3>
  <p class="question-topic">{topic}</p>
  {blocks(row['soal'])}
  {prompt_image}
  <form class="practice-form">
    <fieldset>
      <legend class="visually-hidden">Pilihan jawaban soal {number}</legend>
      <ul class="{option_class}">
{options}
      </ul>
    </fieldset>
    <button class="study-button practice-check" type="submit" hidden>Periksa jawaban</button>
    <p class="practice-feedback" role="status"></p>
  </form>
  <details class="practice-explanation">
    <summary>Lihat pembahasan<span class="visually-hidden"> soal {number}</span></summary>
    <div class="explanation">
      {score_line(row)}
      {blocks(row['pembahasan'])}
      {answer_image}
      <p class="source-note">Sumber: <a href="{source}">Paket {DRILL_PACKAGE} no. {row['no']}</a>.</p>
    </div>
  </details>
</article>"""


def practice_html(rows):
    directory = ROOT / f"part{DRILL_PACKAGE}"
    by_number = {row["no"]: row for row in rows if row["bagian"] == "TIU"}
    selection = [number for _, numbers in TIU_DRILLS.values() for number in numbers]
    require(len(selection) == len(set(selection)) and all(number in by_number for number in selection),
            "Latihan TIU harus memilih nomor TIU yang berbeda dari paket sumber")
    require(Counter(by_number[number]["topik"] for number in selection) == dict.fromkeys(TIU_QUOTAS, 1),
            "Latihan TIU harus mencakup satu soal untuk tiap tipe")
    sections = []
    nav = []
    position = 0
    for group, (title, numbers) in TIU_DRILLS.items():
        nav.append(f'<li><a href="#{group}">{title}</a></li>')
        items = "\n".join(indent(drill_article(directory, by_number[source], position + offset), "        ")
                          for offset, source in enumerate(numbers, start=1))
        links = "".join(f'<li><a href="#latihan-{n}" aria-label="Soal {n}">{n}</a></li>'
                        for n in range(position + 1, position + len(numbers) + 1))
        sections.append(f"""      <section id="{group}" class="study-section practice-section" aria-labelledby="judul-{group}">
        <header class="section-heading">
          <h2 id="judul-{group}">{title}</h2>
          <p>Soal {position + 1}–{position + len(numbers)} · <a href="materi-tiu.html#{group}">Pelajari cara menjawab</a></p>
        </header>
        <nav class="number-nav" aria-label="Nomor soal {title}"><ol>{links}</ol></nav>
{items}
      </section>""")
        position += len(numbers)
    return f"""<!doctype html>
<!-- Dihasilkan oleh tools/build_packages.py dari bank soal TIU. -->
<html lang="id">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="Latihan 10 soal TIU interaktif mencakup Numerik, Verbal, dan Figural tanpa membuka kunci otomatis.">
  <title>Latihan Soal TIU | Try Out SKD</title>
{FONTS_HEAD}
  <link rel="stylesheet" href="style.css">
  <script src="theme.js"></script>
  <script src="latihan-tiu.js" defer></script>
</head>
<body>
{masthead_html(root_prefix="", active="latihan")}
  <main class="shell" id="konten-utama" data-practice>
    <header class="intro">
      <h1>Latihan Soal TIU</h1>
      <p>{len(selection)} soal dari Paket {DRILL_PACKAGE}: satu untuk tiap tipe TIU. Kerjakan tanpa timer dan catat alasan Anda sebelum memeriksa jawaban.</p>
    </header>
    <div class="study-content" style="margin-top: 1.25rem;">
      <nav class="section-nav" id="bagian-latihan" aria-label="Bagian latihan TIU"><ul>{''.join(nav)}</ul></nav>
      <div class="practice-progress" hidden>
        <div>
          <p class="practice-progress-label">Progres latihan</p>
          <p class="practice-score"></p>
          <progress class="practice-meter" max="{len(selection)}" value="0" aria-label="Jumlah soal yang sudah diperiksa"></progress>
        </div>
        <button class="study-button study-button-secondary practice-reset" type="button" disabled>Ulangi latihan</button>
      </div>
      <noscript><p class="study-note">Kerjakan sendiri, lalu buka pembahasan per soal. Pemeriksaan otomatis memerlukan JavaScript.</p></noscript>
{chr(10).join(sections)}
      <aside class="study-note practice-end" aria-label="Langkah setelah berlatih">
        <p><strong>Ingin membahas cara Anda?</strong> Catat nomor latihan dan alasan memilih jawaban. Jika buntu, catat langkah terakhir yang sudah Anda pahami.</p>
        <p><a href="part42/index.html#tiu">Lanjut ke 35 soal TIU Paket 42</a> · <a href="materi-tiu.html">Kembali ke Materi &amp; Contoh</a> · <a href="#bagian-latihan">Ke atas</a></p>
      </aside>
    </div>
    <footer class="site-footer">
      <p>Try Out SKD · <a href="materi-tiu.html">Materi &amp; Contoh TIU</a> · <a href="index.html">Daftar Paket SKD</a></p>
    </footer>
  </main>
</body>
</html>
"""


def card(number):
    return f"""      <a class="package-card" href="part{number}/index.html">
        <h3>Paket {number}</h3>
        <p>110 soal · TWK, TIU, dan TKP</p>
        <span class="card-action">Buka paket</span>
      </a>"""


def index_html(numbers):
    original = (ROOT / "index.html").read_text(encoding="utf-8")
    cards = "\n".join(card(number) for number in numbers)
    pattern = r'(<section aria-label="Daftar paket" class="package-list">\n).*?( +</section>)'
    updated, count = re.subn(pattern, lambda match: match[1] + cards + "\n" + match[2], original, flags=re.S)
    require(count == 1, "Bagian daftar paket tidak ditemukan atau tidak unik")
    return updated


def write_generated(path, content):
    if not path.is_file() or path.read_text(encoding="utf-8") != content:
        path.write_text(content, encoding="utf-8", newline="\n")


def write_page(path, page):
    write_generated(path, "\n".join(line.rstrip() for line in page.splitlines()) + "\n")


def public_site(numbers):
    directory = ROOT / "_site"
    if directory.exists():
        require((directory / ".generated-skd-site").is_file(), "_site sudah berisi keluaran lain")
        shutil.rmtree(directory)
    directory.mkdir()
    (directory / ".generated-skd-site").touch()
    (directory / "index.html").write_text(index_html(numbers), encoding="utf-8", newline="\n")
    for name in ("style.css", "theme.js", "study-ui.js", "materi-tiu.html", "latihan-tiu.html", "latihan-tiu.js"):
        shutil.copyfile(ROOT / name, directory / name)
    for number in numbers:
        source = ROOT / f"part{number}"
        target = directory / source.name
        target.mkdir(exist_ok=True)
        page = (source / "index.html").read_text(encoding="utf-8")
        (target / "index.html").write_text(page, encoding="utf-8", newline="\n")
        images = set(re.findall(r'<img src="(images/[^"/]+\.png)"', page))
        require(bool(images), f"Gambar Paket {number} tidak ditemukan")
        for image in images:
            image_target = target / image
            image_target.parent.mkdir(exist_ok=True)
            shutil.copyfile(source / image, image_target)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--package", type=int, nargs="+", choices=PACKAGES, default=PACKAGES)
    parser.add_argument("--public", action="store_true", help="Siapkan situs publik dalam _site.")
    args = parser.parse_args()
    numbers = tuple(sorted(set(args.package)))
    if args.public and numbers != PACKAGES:
        parser.error("--public membutuhkan seluruh paket")
    data = {number: read_package(number) for number in numbers}
    seen = {}
    for number, rows in data.items():
        for row in rows:
            stem = normalize(row["soal"])
            if row.get("figural"):
                stem = tuple(row["figural"]["panels"])
            location = f"Paket {number}, soal {row['no']}"
            require(stem not in seen, f"Soal duplikat: {location} dan {seen.get(stem)}")
            seen[stem] = location
    for number, rows in data.items():
        directory = ROOT / f"part{number}"
        write_generated(directory / "soal.json", json.dumps(rows, ensure_ascii=False, indent=2) + "\n")
        write_page(directory / "index.html", package_html(number, directory, rows))
    if DRILL_PACKAGE in data:
        write_page(ROOT / "latihan-tiu.html", practice_html(data[DRILL_PACKAGE]))
    if numbers == PACKAGES:
        write_generated(ROOT / "index.html", index_html((39, *numbers)))
    if args.public:
        public_site((39, *numbers))
    print(f"{len(numbers)} paket, {len(seen)} soal lolos pemeriksaan struktur dan duplikat persis.")


if __name__ == "__main__":
    main()
