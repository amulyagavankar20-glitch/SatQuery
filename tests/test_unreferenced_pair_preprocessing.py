import numpy as np
from PIL import Image

from backend.services.preprocessing.bitemporal import BitemporalPreprocessor
from backend.services.preprocessing.optical_sar import OpticalSARPreprocessor


def _write_image(path, color):
    pixels = np.zeros((24, 32, 3), dtype=np.uint8)
    pixels[:] = color
    Image.fromarray(pixels).save(path)


def test_unreferenced_png_pair_uses_pixel_coordinates(tmp_path):
    first, second = tmp_path / "before.png", tmp_path / "after.png"
    _write_image(first, (30, 90, 140))
    _write_image(second, (35, 95, 145))

    result = BitemporalPreprocessor(tile_size=16).preprocess(
        [{"file_path": str(first)}, {"file_path": str(second)}],
        "unreferenced-bitemporal",
        job_storage_dir=tmp_path / "jobs",
    )

    assert result.success
    assert result.spatial_reference["intersection_bounds"] is None
    assert result.spatial_reference["crs"] == "PIXEL"
    assert all(ref.bounds_wgs84 is None for ref in result.tile_references)


def test_unreferenced_optical_sar_pair_uses_pixel_coordinates(tmp_path):
    optical, sar = tmp_path / "optical.png", tmp_path / "sar.png"
    _write_image(optical, (40, 100, 150))
    _write_image(sar, (90, 80, 70))

    result = OpticalSARPreprocessor(tile_size=16, apply_sar_speckle_filter=False).preprocess(
        [
            {"file_path": str(optical), "modality": "OPTICAL"},
            {"file_path": str(sar), "modality": "SAR"},
        ],
        "unreferenced-optical-sar",
        job_storage_dir=tmp_path / "jobs",
    )

    assert result.success
    assert result.spatial_reference["intersection_bounds"] is None
    assert result.spatial_reference["crs"] == "PIXEL"
    assert all(ref.bounds_wgs84 is None for ref in result.tile_references)
