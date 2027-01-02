"""Render the public voice tables from the shared JSON alone."""
from collections import Counter
import json
from pathlib import Path

CATALOG = Path(__file__).resolve().parents[1] / "skills/game-voice-production/references/voice-catalog.json"
START = "<!-- profile-index -->"
END = "<!-- end-profile-index -->"
ENGINES = {"Qwen/Qwen3-TTS-12Hz-1.7B-Base": "Qwen Base", "openbmb/VoxCPM2": "VoxCPM2"}


def render(catalog):
    profiles = catalog["profiles"]
    engines = {}
    groups = {"female": [], "male": [], "unclear": []}
    for profile in profiles:
        preset = catalog["presets"][profile["preset"]]
        model = catalog["generators"][preset["generator"]]["model"]
        engines[profile["id"]] = ENGINES[model]
        groups[profile["sex"]].append(profile)

    counts = Counter(engines.values())
    lines = [f"**{len(profiles)} active profiles** · " +
             " · ".join(f"{n} {engine}" for engine, n in counts.most_common())]
    for sex, group in groups.items():
        if not group:
            continue
        heading = "Other voices" if sex == "unclear" else f"{sex.title()} voices"
        lines.extend(["", f"## {heading}", "", "| ID | Age | Hz | DE | EN | Sound and delivery | Dialogue |",
                      "| --- | ---: | ---: | ---: | ---: | --- | --- |"])
        for p in sorted(group, key=lambda x: (x["age"], x["id"])):
            traits = p["observed_traits"].replace("|", r"\|")
            scores = p["languages"]
            lines.append(f"| {p['id']} | {p['age']} | {p['pitch_hz'] or '—'} | "
                         f"{scores.get('German', '—')} | {scores.get('English', '—')} | "
                         f"{traits} | {engines[p['id']]} |")
    return "\n".join(lines)


def update(page, catalog):
    before, rest = page.split(START)
    _, after = rest.split(END)
    return before + START + "\n\n" + render(catalog) + "\n\n" + END + after


if __name__ == "__main__":
    path = CATALOG.with_suffix(".md")
    data = json.loads(CATALOG.read_text(encoding="utf-8"))
    path.write_text(update(path.read_text(encoding="utf-8"), data), encoding="utf-8")
