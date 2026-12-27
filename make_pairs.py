"""Derive the three CSV tables in the slice ordering exercise from the v1 phantom."""

import argparse
import csv
import hashlib
import io
from itertools import combinations
from pathlib import Path
from zipfile import ZipFile

import numpy as np
from pydicom import dcmread


def stable_key(label):
    """Shuffle displayed rows reproducibly without using a machine-specific seed."""
    return hashlib.sha256(("synthetic-geometry-v1/" + label).encode()).hexdigest()


def write_table(path, rows):
    with path.open("x", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def extract_measurements(source):
    with (source / "expected.csv").open(encoding="utf-8") as file:
        reference = {row["filename"]: row for row in csv.DictReader(file)}

    rows = []
    with ZipFile(source / "geometry-v1.zip") as archive:
        names = sorted(archive.namelist(), key=stable_key)
        assert len(names) == 33 and set(names) == set(reference)
        for name in names:
            image = dcmread(io.BytesIO(archive.read(name)))
            assert image.PatientName == "SYNTHETIC^GEOMETRY"
            pixels = image.pixel_array
            axes = np.array(image.ImageOrientationPatient, float).reshape(2, 3)
            normal = np.cross(*axes)
            assert np.allclose(normal, [0, 0, 1])
            position = np.asarray(image.ImagePositionPatient, float)
            z = float(normal @ position)
            assert z == float(reference[name]["z_mm"])
            assert pixels[42, 86] == int(reference[name]["marker_at_row42_col86"])
            assert pixels[64, 43] == int(reference[name]["sphere_at_row64_col43"])
            rows.append({
                "filename": name,
                "x_mm": float(position[0]),
                "y_mm": float(position[1]),
                "z_mm": z,
                "marker_value": int(pixels[42, 86]),
                "sphere_center_value": int(pixels[64, 43]),
                # Restrict the count to the left half to exclude the intensity marker.
                "sphere_pixels": int((pixels[:, :64] == 800).sum()),
                "pixel_spacing_mm": float(image.PixelSpacing[1]),
            })

    assert len({row["z_mm"] for row in rows}) == 33
    assert max(row["sphere_pixels"] for row in rows) == 1009
    return rows


def make_pairs(rows):
    by_name = {row["filename"]: int(row["z_mm"]) for row in rows}
    pairs = sorted(combinations(sorted(by_name), 2), key=lambda ab: stable_key("/".join(ab)))
    questions, answers = [], []
    for index, (a, b) in enumerate(pairs):
        if index % 2:
            a, b = b, a
        delta = by_name[b] - by_name[a]
        assert delta != 0
        pair_id = "p" + stable_key(a + "|" + b)[:9]
        questions.append({"pair_id": pair_id, "file_a": a, "file_b": b})
        answers.append({
            "pair_id": pair_id,
            "first_at_lower_z": "A" if delta > 0 else "B",
            "delta_z_mm": delta,
        })
    assert len({row["pair_id"] for row in answers}) == len(questions) == 528
    assert sum(row["first_at_lower_z"] == "A" for row in answers) == 264
    return questions, sorted(answers, key=lambda row: row["pair_id"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="A new directory to hold the three CSV files")
    folder = parser.parse_args().output
    slices = extract_measurements(Path(__file__).resolve().parent)
    questions, answers = make_pairs(slices)
    folder.mkdir()
    write_table(folder / "slices.csv", slices)
    write_table(folder / "pairs.csv", questions)
    write_table(folder / "answers.csv", answers)
    print(f"Wrote {len(slices)} slices and {len(questions)} unique pairs to {folder}")


if __name__ == "__main__":
    main()
