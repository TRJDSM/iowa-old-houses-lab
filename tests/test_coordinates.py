from pathlib import Path
import sys
import unittest

import numpy as np
from numpy.testing import assert_allclose
from pyproj import Transformer

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import lab_coordinates as c


class CoordinateTests(unittest.TestCase):
    def test_crop_resize_and_rotation(self):
        uv = c.pixel_center([0, 49], [100, 50])
        assert_allclose(uv, [.005, .99])
        display = c.clockwise(uv)
        assert_allclose(display, [.01, .005])
        assert_allclose(c.pixel_center([0, 0], [50, 100]), display)
        original = c.clockwise(display, -1)
        assert_allclose(c.raster_xy(original, [200, 300], [600, 500]), [202, 498])
        assert_allclose(c.clockwise(uv, 4), uv)

    def test_returned_extent(self):
        uv = c.pixel_center([[0, 0], [3, 1]], [4, 2])
        assert_allclose(c.raster_xy(uv, [10, 13], [18, 5]), [[11, 11], [17, 7]])

    def test_affine_shear(self):
        # Synthesize three unequal, nonorthogonal screen axes in projected space.
        xy = np.array([[100, 300], [120, 100], [-200, 320]])
        lon, lat = Transformer.from_crs(3857, 4326, always_xy=True).transform(*xy.T)
        a = np.column_stack([lat, lon])
        assert_allclose(c.viewer_web(a, [[0, 0], [.25, .5], [1, 1]]),
                        [[100, 300], [-45, 260], [-180, 120]])
        with self.assertRaises(ValueError):
            c.viewer_web([a[0], a[0], a[1]], [.5, .5])

    def test_grid(self):
        web = np.array(c.WEB.transform(-93., 42.))
        pair = c.grid_xy([web, web + [100, 0]])
        self.assertAlmostEqual(pair[0, 0], 500000., places=2)
        self.assertTrue(74 < np.linalg.norm(pair[1]-pair[0]) < 75)
        assert_allclose(c.grid_xy(web), pair[0])
        with self.assertRaises(ValueError):
            c.viewer_web([[-93, 42]] * 3, [0, 0])

    def test_relative_translation_nullspace(self):
        # Three 2-D shifts. Even a closed loop cannot see a common translation.
        ties = np.kron([[1, -1, 0], [0, 1, -1], [-1, 0, 1]], np.eye(2))
        self.assertEqual(np.linalg.matrix_rank(ties), 4)
        assert_allclose(ties @ np.tile([7, -8], 3), 0)
        self.assertEqual(np.linalg.matrix_rank(np.vstack([ties, np.eye(6)[:2]])), 6)
