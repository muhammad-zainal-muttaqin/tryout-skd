"""Validate, assemble, and render the original SKD CPNS 2026 practice packages."""

from collections import Counter
from html import escape
from pathlib import Path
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
        rows = json.loads(file.read_text())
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


def figure(directory, panels, columns, alt, style="circle"):
    src, width, height = save_image(directory / "images", panels, columns, style)
    return (f'<img src="{src}" width="{width}" height="{height}" alt="{escape(alt)}" '
            'loading="lazy" decoding="async">')


def figural_prompt(directory, data):
    layout = data["layout"]
    panels = data["panels"]
    if layout == "matrix":
        descriptions = "; ".join(f"Panel baris {i//3+1}, kolom {i%3+1}: {grid_text(panel)}"
                                  for i, panel in enumerate(panels))
        return figure(directory, [*panels, None], 3, descriptions + "; tanda tanya pada panel kanan bawah.", "tile")
    output = []
    for index, panel in enumerate(panels, start=1):
        description = f"Panel {index}: {grid_text(panel)}"
        output.append(f"<figure>{figure(directory, [panel], 1, description)}"
                      f"<figcaption>{index}</figcaption></figure>")
    answer_position = len(panels) + 1
    output.append(f"<figure>{figure(directory, [None], 1, 'Posisi panel jawaban')}"
                  f"<figcaption>{answer_position}</figcaption></figure>")
    return '<div class="figure-sequence">' + "".join(output) + "</div>"


def score_line(row):
    if row["bagian"] == "TKP":
        scores = " · ".join(f"{key} = {row['skor'][key]}" for key in LETTERS)
        return f"<p><strong>Pilihan bernilai 5: {row['kunci']}</strong><br>Skor opsi: {scores}</p>"
    return f"<p><strong>Kunci jawaban: {row['kunci']}</strong></p>"


def article(directory, row):
    number, topic = row["no"], escape(row["topik"])
    prompt_image = ""
    answer_image = ""
    figures = row.get("figural")
    if figures:
        style = "tile" if figures["layout"] == "matrix" else "circle"
        prompt_image = figural_prompt(directory, figures)
        key_panel = row["opsi"][row["kunci"]]
        answer_image = figure(directory, [key_panel], 1, "Panel jawaban: " + grid_text(key_panel), style)
    options = []
    for key in LETTERS:
        choice = row["opsi"][key]
        content = (figure(directory, [choice], 1, f"Pilihan {key}: {grid_text(choice)}", style)
                   if figures else blocks(choice))
        options.append(f'<li><span class="option-label">{key}.</span><div>{content}</div></li>')
    option_class = "options figure-options" if figures else "options"
    return f"""<article class="question" id="soal-{number}" aria-labelledby="judul-{number}">
  <h3 id="judul-{number}">Soal {number}</h3>
  <p class="question-topic">{topic}</p>
  {blocks(row['soal'])}
  {prompt_image}
  <ul class="{option_class}" aria-label="Pilihan jawaban">
    {chr(10).join(options)}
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


def package_html(number, directory, rows):
    sections = "\n".join(section(directory, code, title, [row for row in rows if row["bagian"] == code])
                         for code, (title, _) in PARTS.items())
    links = "\n".join(f'<li><a href="#{code.lower()}">{code}</a></li>' for code in PARTS)
    return f"""<!doctype html>
<html lang="id">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Paket {number} — Soal dan Pembahasan SKD</title>
  <link rel="stylesheet" href="../style.css">
</head>
<body>
  <header class="masthead">
    <div class="shell masthead-inner">
      <a class="site-name" href="../index.html">Try Out SKD · Daftar paket</a>
    </div>
  </header>
  <main class="shell">
    <header class="intro">
      <h1>Paket {number}</h1>
      <p>110 soal latihan SKD CPNS 2026 dan pembahasan</p>
      <p>Acuan materi <a href="{REGULATION}">KepmenPANRB No. 674 Tahun 2026</a></p>
    </header>
    <nav class="section-nav" id="bagian" aria-label="Bagian Paket {number}">
      <ul>{links}</ul>
    </nav>
    <div class="reading-column">{sections}</div>
  </main>
</body>
</html>
"""


def card(number):
    return f"""      <a class="package-card" href="part{number}/index.html">
        <h2>Paket {number}</h2>
        <p>110 soal · TWK, TIU, dan TKP</p>
        <span class="card-action">Buka paket</span>
      </a>"""


def index_html(numbers):
    original = (ROOT / "index.html").read_text()
    cards = "\n".join(card(number) for number in numbers)
    pattern = r'(<section aria-label="Daftar paket" class="package-list">\n).*?(    </section>)'
    updated, count = re.subn(pattern, lambda match: match[1] + cards + "\n" + match[2], original, flags=re.S)
    require(count == 1, "Bagian daftar paket tidak ditemukan atau tidak unik")
    return updated


def public_site(numbers):
    directory = ROOT / "_site"
    if directory.exists():
        require((directory / ".generated-skd-site").is_file(), "_site sudah berisi keluaran lain")
        shutil.rmtree(directory)
    directory.mkdir()
    (directory / ".generated-skd-site").touch()
    (directory / "index.html").write_text(index_html(numbers))
    shutil.copyfile(ROOT / "style.css", directory / "style.css")
    for number in numbers:
        source = ROOT / f"part{number}"
        target = directory / source.name
        target.mkdir(exist_ok=True)
        page = (source / "index.html").read_text()
        (target / "index.html").write_text(page)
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
        (directory / "soal.json").write_text(json.dumps(rows, ensure_ascii=False, indent=2) + "\n")
        page = package_html(number, directory, rows)
        (directory / "index.html").write_text("\n".join(line.rstrip() for line in page.splitlines()) + "\n")
    if numbers == PACKAGES:
        (ROOT / "index.html").write_text(index_html((39, *numbers)))
    if args.public:
        public_site((39, *numbers))
    print(f"{len(numbers)} paket, {len(seen)} soal lolos pemeriksaan struktur dan duplikat persis.")


if __name__ == "__main__":
    main()
