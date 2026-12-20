import json
from pathlib import Path
import subprocess
import sys
import unittest

from shapely.geometry import LineString, Point, box, mapping
from shapely.ops import unary_union

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from complement_clip import compare_input
from lab_complement import Plane, coverage, describe_mask, partition

LEFT = "g02629190101:02629_01_1901-0049:"
RIGHT = "g02629190101:02629_01_1901-0067:"
ANCHORS = [[41.60, -93.63], [41.60, -93.62], [41.59, -93.63]]


class ComplementTests(unittest.TestCase):
    def setUp(self):
        self.plane = Plane(LEFT, "full", ANCHORS)
        self.faces = {"left": self.plane.web(box(0, 0, .75, 1)),
                      "right": self.plane.web(box(.25, 0, 1, 1))}
        self.route = self.plane.web(LineString([(.5, -.1), (.5, 1.1)]))
        self.seeds = [("left", self.plane.web(Point(.4, .4)))]

    def test_partitions_only_overlap(self):
        common, proposal, pieces = partition(self.faces, self.route, self.seeds)
        union = unary_union(list(self.faces.values()))
        self.assertEqual(len(pieces), 2)
        self.assertGreater(common.area, 0)
        for owner, before in self.faces.items():
            self.assertLess(before.difference(common).difference(proposal[owner]).area, 1e-5)
        stats = coverage(union, proposal)
        self.assertLess(stats["uncovered_m2"], 1e-5)
        self.assertLess(stats["overlap_m2"], 1e-5)

    def test_irregular_route_and_small_disconnected_component(self):
        small = box(.89, .02, .89001, .02001)
        self.faces["left"] = unary_union([self.faces["left"], self.plane.web(small)])
        self.faces["right"] = self.plane.web(box(.25, .1, 1, .9))
        route = self.plane.web(LineString([(.5, -.1), (.5, .3), (.55, .3), (.55, 1.1)]))
        _, proposed, _ = partition(self.faces, route, self.seeds)
        result = describe_mask(self.plane, proposed["left"])
        self.assertEqual(result["polygon_parts"], 2)
        self.assertAlmostEqual(min(result["part_areas_uv2"]), small.area, places=15)
        self.assertIsNone(result["viewer_ring"])

    def test_multiple_overlap_components_require_explicit_seeds(self):
        lo = self.plane.web(box(.25, .1, 1, .35))
        hi = self.plane.web(box(.25, .65, 1, .9))
        self.faces["right"] = lo.union(hi)
        with self.assertRaisesRegex(ValueError, "Unassigned"):
            partition(self.faces, self.route, [("left", self.plane.web(Point(.4, .2)))])
        seeds = [(owner, self.plane.web(Point(x, y)))
                 for y in (.2, .8) for owner, x in (("left", .4), ("right", .6))]
        _, _, pieces = partition(self.faces, self.route, seeds)
        self.assertEqual(len(pieces), 4)

    def test_reports_gap_and_duplicate_multiplicity(self):
        reference = self.plane.face
        left, right = self.faces.values()
        a = coverage(reference, {"left": left, "right": right, "third": left})
        self.assertAlmostEqual(a["duplicate_coverage_m2"], sum(
            row["area_m2"] for row in a["pairwise_overlap_m2"]) -
            a["pairwise_overlap_m2"][0]["area_m2"], delta=.001)
        self.assertGreater(a["duplicate_coverage_m2"], a["overlap_m2"])
        gap = coverage(reference, {"left": self.plane.web(box(0, 0, .4, 1)),
                                   "right": self.plane.web(box(.6, 0, 1, 1))})
        self.assertGreater(gap["uncovered_m2"], 0)
        self.assertEqual(gap["duplicate_coverage_m2"], 0)

    def test_conflicting_ownership_and_unextended_route(self):
        with self.assertRaisesRegex(ValueError, "Conflicting"):
            partition(self.faces, self.route, self.seeds + [("right", self.plane.web(Point(.41, .4)))])
        short = self.plane.web(LineString([(.5, .2), (.5, .7)]))
        with self.assertRaisesRegex(ValueError, "does not split"):
            partition(self.faces, short, self.seeds)

    def test_features_ownership_and_recorded_trims(self):
        placements = {key: Plane(key, "full", ANCHORS, list(uv.exterior.coords)[:-1])
                      for key, uv in ((LEFT, box(0, 0, .75, 1)), (RIGHT, box(.25, 0, 1, 1)))}
        feature = {"frame": "crop-uv", "region": "full", "provenance": "Synthetic",
                   "uncertainty": "Synthetic"}
        features = [{**feature, "owner": owner, "key": owner, "id": label, "geometry": mapping(shape)}
                    for owner, label, shape in (
                        (LEFT, "street line", LineString([(.4, .31), (.6, .31)])),
                        (LEFT, "shed", box(.52, .1, .520001, .100001)),
                        (RIGHT, "shed", box(.52, .1, .520001, .100001)),
                        (RIGHT, "label", Point(.65, .2)))]
        doc = {"placements": {key: {"region": "full", "provenance": "Synthetic"} for key in placements},
               "route": {"frame": "crop-uv", "region": "full", "key": LEFT, "provenance": "Synthetic",
                         "coordinates": [[.5, -.1], [.5, 1.1]]},
               "ownership_seeds": [{"owner": LEFT, "route_uv": [.4, .4], "provenance": "Synthetic"}],
               "features": features,
               "trims": {"ordinary": {LEFT: {"provenance": "Synthetic first load", "rectangle": None}},
                         "fixed_trim": {LEFT: {"provenance": "Synthetic fixed load", "rectangle": None},
                                        RIGHT: {"provenance": "Synthetic fixed load",
                                                "rectangle": {"x": .60, "y": 0, "w": .4, "h": 1}}}}}
        result = compare_input(doc, placements)
        line, shed, other, label = result["features"]
        self.assertEqual(result["ownership_conflicts"], {"shed": [LEFT, RIGHT]})
        self.assertTrue(line["active_route_intersects"])
        self.assertAlmostEqual(line["retention"]["complementary_exact"]["fraction_retained"], .5, places=7)
        self.assertEqual(shed["retention"]["complementary_exact"]["status"], "completely excluded")
        self.assertEqual(other["retention"]["complementary_exact"]["status"], "fully retained")
        self.assertEqual(other["verified_replacement"], "unknown")
        self.assertTrue(label["retention"]["fixed_trim"]["included"])
        self.assertIsNone(result["variants"]["ordinary"]["coverage"])
        self.assertIsNotNone(result["variants"]["fixed_trim"]["coverage"])

    def test_archived_replays(self):
        for case in ("49-67", "47-65"):
            with self.subTest(case=case):
                result = json.loads(subprocess.check_output(
                    [sys.executable, "-B", "scripts/complement_clip.py", "--replay", case, "--json"],
                    cwd=ROOT))
                comparison = result["archived_comparison"]
                if case == "49-67":
                    self.assertEqual(round(comparison["common_legacy_ft2"]), 85525)
                    self.assertAlmostEqual(comparison["replay_allowance_legacy_ft2"], 440.33, places=2)
                    self.assertLess(max(comparison["padded_symmetric_difference_m2"].values()), 1e-5)
                    variant = "saved_display"
                else:
                    self.assertLess(max(comparison["maximum_vertex_delta_uv"].values()), 1e-10)
                    variant = "saved_margin_exception"
                for feature in result["features"]:
                    self.assertTrue(feature["retention"][variant]["included"])


if __name__ == "__main__":
    unittest.main()
