import unittest
import numpy as np
from sproa import matrix_pencil
from precision import choose_rows, fit_precision, consensus, stable_candidates, StablePole, adjacent_candidates, possible_split_flags
class TestPrecision(unittest.TestCase):
    def test_bounds(self):
        self.assertEqual(choose_rows(600,12),200)
        self.assertEqual(choose_rows(300,12,90),90)
        for args in [(30,12,None),(300,12,400),(300,13,None)]:
            with self.assertRaises(ValueError): choose_rows(*args)
    def test_near_pair(self):
        t=np.arange(300)/5
        f=np.array([-.110,-.079])
        y=np.exp(2j*np.pi*np.outer(t,f))@np.array([1.,.2])
        r=fit_precision(y,5,2)
        np.testing.assert_allclose(r.beta_iq_hz,f,atol=1e-9)
        r2=matrix_pencil(y,5,2,pencil_rows=None)
        np.testing.assert_allclose(r2.beta_iq_hz,r.beta_iq_hz)
        # A genuine independent 31 mHz pair is deliberately warned, not removed.
        poles = [{"offset_mhz":1000*f, "residue_abs":abs(a)}
                 for f,a in zip(r.beta_iq_hz,r.residues)]
        self.assertEqual(possible_split_flags(poles, default_order=2), [True, True])
    def test_invalid_pole(self):
        t=np.arange(300)
        y=np.exp(2j*np.pi*.04*t)+.01*.6**t
        with self.assertRaises(ValueError): matrix_pencil(y,5,2,64)
        r=matrix_pencil(y,5,2,64,discard_invalid=True)
        self.assertEqual(len(r.poles),1)
        self.assertAlmostEqual(r.beta_iq_hz[0],.2)
    def test_consensus_denominator(self):
        t=np.arange(300)/5
        y=np.exp(2j*np.pi*.2*t)
        r=fit_precision(y,5,1)
        self.assertFalse(consensus({6:r,7:r,8:r}))
        c=consensus({6:r,7:r,8:r,9:r})
        self.assertEqual(len(c),1)
        self.assertAlmostEqual(c[0].support,4/7)
        self.assertEqual(adjacent_candidates(c,[],[]),[])
        self.assertEqual(adjacent_candidates(c,c,[]),c)
    def test_split_warning(self):
        poles = [{"offset_mhz": f, "residue_abs": a, "model_order": o}
                 for f, a, o in [(0, 1, 7), (20, .4, 7), (-61, .1, 7),
                                  (10, .1, 8), (-10, .8, 7)]]
        self.assertEqual(possible_split_flags(poles, default_order=7),
                         [True, True, False, False, True])
    def test_split_warning_boundary_and_equal_strength(self):
        poles = [{"offset_mhz": f, "residue_abs": 1, "model_order": o}
                 for f, o in [(0, 7), (40, 7), (80.001, 7), (0, 8), (0, 9)]]
        self.assertEqual(possible_split_flags(poles, default_order=7),
                         [True, True, False, False, False])
        self.assertEqual(possible_split_flags([{"offset_mhz": 0}, {"offset_mhz": 0}],
                                              default_order=7), [True, True])
        self.assertEqual(possible_split_flags([{"offset_mhz": 0}], default_order=7), [False])
    def test_slow_chirp_can_split(self):
        # One source drifting only 5 mHz/min. Its similarly strong estimated
        # components both need the proximity warning.
        fs = 5
        t = (np.arange(300)-149.5)/fs
        noise = .01*(np.random.default_rng(31).normal(size=300) +
                     1j*np.random.default_rng(32).normal(size=300))
        y = np.exp(2j*np.pi*(.1*t+.5*.005/60*t*t)) + noise
        fits = {o: fit_precision(y, fs, o) for o in range(6,13)}
        near = [p for p in stable_candidates(y, fs, fits) if abs(p.frequency_hz-.1) < .03]
        self.assertGreaterEqual(len(near), 2)
        poles = [{"offset_mhz":1000*p.frequency_hz, "residue_abs":p.median_amplitude}
                 for p in near]
        self.assertTrue(all(possible_split_flags(poles, default_order=7)))
        # Actual per-order fitted poles drive the server warning.
        for order, fit in fits.items():
            in_band = [{"offset_mhz":1000*f, "residue_abs":abs(a), "model_order":order}
                       for f,a in zip(fit.beta_iq_hz, fit.residues) if abs(f) <= 2]
            flags = possible_split_flags(in_band, default_order=order)
            nearby = [flag for pole,flag in zip(in_band, flags)
                      if abs(pole["offset_mhz"]-100)<30]
            self.assertGreaterEqual(len(nearby), 2)
            self.assertTrue(all(nearby))
    def test_single_chirp_can_split(self):
        # One source with 20 mHz/min linear drift, not three sources.
        fs = 5
        t = (np.arange(300)-149.5)/fs
        noise = .01*(np.random.default_rng(31).normal(size=300) +
                     1j*np.random.default_rng(32).normal(size=300))
        y = np.exp(2j*np.pi*(.1*t+.5*.02/60*t*t)) + noise
        fits = {o: fit_precision(y, fs, o) for o in range(6,13)}
        components = stable_candidates(y, fs, fits)
        near = [p for p in components if abs(p.frequency_hz-.1) < .03]
        self.assertGreaterEqual(len(near), 2)
        poles = [{"offset_mhz":1000*p.frequency_hz, "residue_abs":p.median_amplitude}
                 for p in near]
        self.assertTrue(any(possible_split_flags(poles, default_order=7)))
if __name__=='__main__':unittest.main()

