import unittest
import numpy as np
from sproa import matrix_pencil
from precision import choose_rows, fit_precision, consensus, stable_candidates, StablePole, adjacent_candidates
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
if __name__=='__main__':unittest.main()
