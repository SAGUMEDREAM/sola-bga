"""Check the tunnel at output-frame times without requiring an OpenGL context."""
import unittest
import numpy as np

from motion import GATES, RAIL, at, _stabilize_rail


class TunnelMotion(unittest.TestCase):
    def test_preserves_accelerating_turn_through_outlier(self):
        t = np.arange(-24, 25)
        clean = np.zeros((len(t), 8))
        clean[:, 0] = -2*np.pi + .12*t + .001*t*t
        clean[:, 7] = .45
        noisy = clean.copy()
        noisy[24, [0, 3, 5]] += [.18, -.21, .19]
        np.testing.assert_allclose(_stabilize_rail(noisy), clean, atol=1e-4)

    def test_projected_edges_across_whole_shot(self):
        # Mirror the angular displacement in intro.glsl at several radii.
        roll, turn, curve, x, y, bx, by, width = np.array(
            [at(RAIL, i/2) for i in range(2*len(RAIL)-1)]
        ).T
        r = np.linspace(.1, 1., 37)[:, None]
        u = 1/(r+.069) - 1.47
        center = roll + u*turn + (r-.58)*curve
        dx, dy = x+u*bx, y+u*by
        for j, offset in enumerate((-dy, dx, dy, -dx), start=-1):
            for side in (-1, 1):
                a = center + j*np.pi/2 + offset + side*(width/2 if j<2 else .013)
                visible = (np.abs(r*np.cos(a)) < 8/9) & (np.abs(r*np.sin(a)) < .5)
                keep = visible[:, :-2] & visible[:, 1:-1] & visible[:, 2:]
                # Arc distance from the midpoint of adjacent frames at 1080p.
                error = np.abs(np.diff(a, n=2, axis=1))*r*1080/2
                self.assertLess(error[keep].max(), 3.)
        # A stationary or overly smoothed shot would also pass the check above.
        self.assertGreater(np.max(np.abs(np.diff(roll))), np.deg2rad(3.5))

    def test_supports_do_not_jump_when_nearest_gate_changes(self):
        gates = np.array([at(GATES, i/2) for i in range(2*len(GATES)-1)])
        centers = .56*gates[:, :2]*1080
        steps = np.linalg.norm(np.diff(centers, axis=0), axis=1)
        self.assertLess(steps.max(), 10.)


if __name__ == '__main__':
    unittest.main()
