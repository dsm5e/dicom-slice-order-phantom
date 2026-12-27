"""Small standalone teaching example. Use the synthetic ZIP provided."""
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile
from pydicom import dcmread
import numpy as np

def load_series(path):
    with ZipFile(path) as archive:
        images = [dcmread(BytesIO(archive.read(name))) for name in sorted(archive.namelist()) if name.endswith('.dcm')]
    assert len(images) == 33 and len({im.SeriesInstanceUID for im in images}) == 1
    orientation = np.array(images[0].ImageOrientationPatient, float).reshape(2, 3)
    normal = np.cross(*orientation)
    positions = [normal @ np.array(im.ImagePositionPatient, float) for im in images]
    assert np.allclose(positions, np.arange(16, -17, -1))
    order = np.argsort(positions)
    assert np.allclose(np.diff(np.array(positions)[order]), 1)
    stack = np.stack([images[i].pixel_array for i in order])
    assert np.array_equal(stack[:, 42, 86], np.arange(0, 801, 25))
    assert np.array_equal(stack[16], dcmread(path.with_name('center.dcm')).pixel_array)
    return stack

if __name__ == '__main__':
    data = load_series(Path('geometry-v1.zip'))
    print('Sorted array:', data.shape, 'Marker:', data[::8, 42, 86])
