"""Generate the TKP practice banks for packages 40 through 58."""

import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BANK = Path(__file__).with_name("tkp")
TOPICS = (
    ("pelayanan", "Pelayanan Publik"),
    ("jejaring", "Jejaring Kerja"),
    ("sosial", "Sosial Budaya"),
    ("tik", "Adaptasi TIK"),
    ("profesional", "Profesionalisme"),
    ("radikalisme", "Anti Radikalisme"),
)
LETTERS = "ABCDE"


def read_bank(path):
    blocks = path.read_text(encoding="utf-8").strip().split("\n\n")
    checkpoint_rows = path.with_suffix(".check").read_text(encoding="utf-8").splitlines()
    assert len(blocks) == len(checkpoint_rows), path
    for block, checkpoint_row in zip(blocks, checkpoint_rows):
        stem, *lines = block.splitlines()
        variants = [
            variant
            for line in lines if line.startswith("+ ")
            for variant in line[2:].split(" | ")
        ]
        checkpoints = checkpoint_row.split(" | ")
        options = [line.split(" | ", 1) for line in lines if not line.startswith("+ ")]
        assert variants and len(variants) == len(checkpoints), stem
        assert len(options) == 5 and all(len(pair) == 2 for pair in options), stem
        yield stem, list(zip(variants, checkpoints)), options


def read_cases(slug):
    sources = (BANK / f"{slug}.txt", BANK.with_name("tkp_supplement") / f"{slug}.txt")
    return [case for source in sources if source.exists() for case in read_bank(source)]


def make_question(topic, case, variant, best_letter, rng):
    stem, variants, options = case
    context, checkpoint = variants[variant]
    ranked = [tuple(option) for option in options]
    # Vary which action directly names the additional evidence. The action's
    # follow-through, authority, and trade-offs still determine its score.
    focus_at = (1, 2, 0, 3)[variant % 4]
    focus = (
        f" Pastikan {checkpoint} tercakup.",
        f" Perhatikan juga {checkpoint}.",
        f" Pertimbangkan juga {checkpoint}.",
        f" Perhitungkan juga {checkpoint}.",
    )
    action, explanation = ranked[focus_at]
    ranked[focus_at] = (action + focus[focus_at], explanation)
    action, explanation = ranked[0]
    ranked[0] = (action, f"{explanation} Fokus kasus ini adalah {checkpoint}.")
    remaining_letters = [letter for letter in LETTERS if letter != best_letter]
    rng.shuffle(remaining_letters)
    values = dict(zip([best_letter, *remaining_letters], zip(range(5, 0, -1), ranked)))
    return {
        "topik": topic,
        "soal": f"{stem} {context} Apa tindakan Anda?",
        "opsi": {letter: values[letter][1][0] for letter in LETTERS},
        "kunci": best_letter,
        "pembahasan": "\n".join(
            f"{letter} ({score} poin). {evaluation}"
            for letter, (score, (_, evaluation)) in
            sorted(values.items(), key=lambda entry: -entry[1][0])
        ),
        "skor": {letter: values[letter][0] for letter in LETTERS},
    }


def main():
    rng = random.Random(20261205)
    cases_by_topic = [read_cases(slug) for slug, _ in TOPICS]
    decks = []
    for cases in cases_by_topic:
        deck = [
            (case_number, variant)
            for variant in range(max(len(case[1]) for case in cases))
            for case_number, case in enumerate(cases)
            if variant < len(case[1])
        ]
        assert len(cases) >= 8 and len(deck) >= 143
        # Draw from different decision cases for every row of a package.
        decks.append(deck)
    seen = set()
    for package in range(40, 59):
        roster = []
        for topic_index, ((_, topic), cases, deck) in enumerate(zip(TOPICS, cases_by_topic, decks)):
            count = 7 + ((topic_index + package) % len(TOPICS) < 3)
            chosen = set()
            for _ in range(count):
                index = next(i for i, (case_number, _) in enumerate(deck) if case_number not in chosen)
                case_number, variant = deck.pop(index)
                chosen.add(case_number)
                roster.append((topic, cases[case_number], variant))
        rng.shuffle(roster)
        keys = list(LETTERS * 9)
        rng.shuffle(keys)
        data = [make_question(*entry, letter, rng) for entry, letter in zip(roster, keys)]
        assert len(data) == 45
        assert not seen.intersection(row["soal"] for row in data)
        seen.update(row["soal"] for row in data)
        destination = ROOT / f"part{package}" / "tkp.json"
        destination.parent.mkdir(exist_ok=True)
        destination.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
