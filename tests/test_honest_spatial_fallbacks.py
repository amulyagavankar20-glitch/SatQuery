import sys
import types

import numpy as np
import rasterio
from rasterio.transform import from_origin

from backend.agents.tools.lulc import _extract_object_detections
from backend.services.bit_service import BITService
from backend.services.geospatial import extract_raster_metadata


def test_unreferenced_filename_does_not_create_map_bounds(tmp_path):
    path = tmp_path / "port_scene.tif"
    data = np.zeros((3, 16, 16), dtype=np.uint8)
    with rasterio.open(path, "w", driver="GTiff", height=16, width=16, count=3, dtype="uint8") as dst:
        dst.write(data)

    metadata = extract_raster_metadata(path)

    assert metadata["crs"] is None
    assert metadata["bounds_wgs84"] is None


def test_unreferenced_lulc_objects_report_pixels_without_map_or_area(monkeypatch):
    morphology = types.ModuleType("scipy.ndimage")
    morphology.binary_opening = lambda data, **kwargs: data
    morphology.binary_closing = lambda data, **kwargs: data
    morphology.label = lambda data: (data.astype(np.int32), 1)
    morphology.find_objects = lambda data: [(slice(0, data.shape[0]), slice(0, data.shape[1]))]
    scipy = types.ModuleType("scipy")
    scipy.ndimage = morphology
    monkeypatch.setitem(sys.modules, "scipy", scipy)
    monkeypatch.setitem(sys.modules, "scipy.ndimage", morphology)

    detections, features = _extract_object_detections(
        np.ones((20, 30), dtype=np.uint8),
        {"filename": "water_scene.png", "is_geotiff": False, "crs": None, "transform": None},
        bounds=None,
    )

    assert len(detections) == 1
    assert detections[0]["pixel_count"] == 600
    assert detections[0]["pixel_percentage"] == 100.0
    assert detections[0]["pixel_bbox"] == [0, 0, 30, 20]
    assert "bbox_wgs84" not in detections[0]
    assert "area_m2" not in detections[0]
    assert features == []


def test_unreferenced_bit_results_contain_only_pixel_metrics():
    mask = np.zeros((64, 64), dtype=np.uint8)
    mask[12:52, 8:48] = 1

    stats, features = BITService().postprocess_mask(mask, from_origin(0, 0, 1, 1), None)

    assert stats["changed_pixels"] == 1600
    assert stats["change_percentage"] == 39.06
    assert "changed_area_m2" not in stats
    assert "pixel_resolution_m" not in stats
    assert features == []
