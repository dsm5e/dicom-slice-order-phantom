# DICOM slice-order phantom

Can your viewer reconstruct a volume when the filenames run backwards? This tiny synthetic CT series lets you check slice order, pixel spacing and multiplanar views without patient data.

**[Open the 33-slice CT in Ossidex](https://ossidex.com/dicom-viewer?sample=slice-order&utm_source=github&utm_medium=referral&utm_campaign=slice_order)**

The browser opens image 17 of 33. Select **MPR** and look at the coronal view. The sphere should stay round and the cylinder should form a vertical bar.

[Download the 33-slice ZIP](https://raw.githubusercontent.com/dsm5e/dicom-slice-order-phantom/main/geometry-v1.zip) · [One DICOM image](https://raw.githubusercontent.com/dsm5e/dicom-slice-order-phantom/main/center.dcm) · [Expected values](expected.csv) · [Python exercise](slice-order.ipynb)

To test another viewer, open the ZIP directly or extract it and select the whole series folder. Open the single image separately. It duplicates the middle instance in the ZIP.

![Synthetic axial and coronal sections through the same sphere and cylinder](sections.png)

[Run the exercise in Google Colab](https://colab.research.google.com/github/dsm5e/dicom-slice-order-phantom/blob/main/slice-order.ipynb) or [view the completed notebook](slice-order.ipynb). The plots show two independent errors. Sorting by filename reverses the marker sequence. Ignoring slice spacing makes a round object look flat. The notebook reads the two verified example files from Zenodo if local copies are missing. It installs missing Python packages in the current kernel.

ToolIndex submission pending review · [![Listed in ToolIndex](https://toolindex.org/badges/toolindex.svg)](https://toolindex.org/)

## What to check

| Check | Expected result |
| --- | --- |
| Middle axial image | Image 17 of 33 shows the widest part of the bright sphere. |
| Coronal view through the centre | The sphere stays round. The constant cylinder forms a vertical bar. |
| Spacing | 0.5 mm per pixel in both in-plane directions, 1 mm between image centres. |
| Size | The sphere spans 18 mm and the constant cylinder is 10 mm in diameter. Allow for discrete sampling at the edges. |
| Slice order | Along increasing patient z, filenames run from 033.dcm to 001.dcm. The small marker increases from 0 to 800 in steps of 25. |

A viewer can reverse the scroll direction. Compare values in patient coordinates. Project Image Position (Patient) onto the normal computed from Image Orientation (Patient). For this parallel series the normal points along positive z. Positions range from −16 to +16 mm. The small cylinder is sampled at zero-based row 42, column 86. The centre of the sphere is at row 64, column 43 on the middle image. That pixel intersects the sphere on 19 planes, including both poles.

## Reproduce the test

The ZIP contains 33 single-frame CT Image Storage objects, 128 × 128 signed 16-bit pixels each, Explicit VR Little Endian. Every pixel and identifier is synthetic. This test assumes one particular parallel series and cannot establish clinical accuracy.

Use Python 3.12 or newer in a virtual environment. From the repository directory run

```sh
python3 -m pip install -r requirements.txt
shasum -a 256 -c SHA256SUMS
python3 check_series.py
```

On Linux you can use `sha256sum -c SHA256SUMS`. To regenerate the data run `python3 generate.py`. This replaces the ZIP, single image, expected values and local checksum file. ZIP compression can differ across platforms. The decoded test values should match. The [notebook](slice-order.ipynb) includes a second exercise on pixel centres and physical distances.

The Ossidex team at VVL MEDICAL LLC created this example. See the [DICOM image plane specification](https://dicom.nema.org/medical/dicom/2023a/output/chtml/part03/sect_C.7.6.2.html) for the coordinate convention.

## Try the same test with tables

Use the [33-row reference table on Hugging Face](https://huggingface.co/datasets/fastapps/dicom-slice-order-phantom) to check a loader, or try [528 different pairs of slices on Kaggle](https://www.kaggle.com/datasets/fastappsd/dicom-slice-ordering-in-528-synthetic-ct-pairs). For each pair, predict which image is lower in patient coordinates. Compare your answers by pair ID. The expected signed distance is the position of B minus the position of A.

To reproduce the three CSV files, run `python3 make_pairs.py exercise` with the dependencies above. This creates a new directory. All pairs come from a single volume and reuse the same slices. A random train/test split would leak information.

## Cite the dataset

VVL MEDICAL LLC (2026). *A synthetic 33-slice CT phantom for testing DICOM slice ordering and multiplanar reconstruction* (Version 1.0.0). Zenodo. [https://doi.org/10.5281/zenodo.25697384](https://doi.org/10.5281/zenodo.25697384)

The [archived dataset](https://zenodo.org/records/25697384) includes the ZIP, single image, expected values, checksums and illustration. The [v1.0.0 release](https://github.com/dsm5e/dicom-slice-order-phantom/releases/tag/v1.0.0) preserves the corresponding generator and notebook.

## Reuse

Synthetic data, educational text and illustration are available under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Python and notebook code use the MIT license. See [LICENSE](LICENSE) for scope and attribution.
