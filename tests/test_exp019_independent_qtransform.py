"""Synthetic oracle tests for the independent tiled Q-transform."""
import unittest

try:
    import numpy as np
    from gwpy.timeseries import TimeSeries
    from scripts.independent_qtransform import independent_q_transform
except ModuleNotFoundError as exc:
    raise unittest.SkipTest(f"optional EXP-019 Q-transform dependencies unavailable: {exc}")

FS=4096
DURATION=8.0
EPOCH=1000000000.0
CENTRE=EPOCH+4.0
OUTSEG=(CENTRE-0.30,CENTRE+0.30)

def fixtures():
    n=int(FS*DURATION)
    t=np.arange(n,dtype=np.float64)/FS
    rng=np.random.default_rng(20261217)
    white=rng.normal(size=n)
    f=np.fft.rfftfreq(n,1.0/FS)
    shaped=np.fft.rfft(white)/np.sqrt(1.0+(np.maximum(f,1.0)/70.0)**1.4)
    coloured=np.fft.irfft(shaped,n=n)
    phase=2*np.pi*(35*t+(220-35)*t*t/(2*DURATION))
    chirp=np.sin(phase)
    impulse=np.zeros(n); impulse[n//2+137]=1.0
    mixed=0.25*coloured+0.8*np.sin(2*np.pi*73*t)+0.4*chirp
    return {"sinusoid":np.sin(2*np.pi*54*t),"chirp":chirp,
            "impulse":impulse,"coloured_noise":coloured,"mixed":mixed}

class SyntheticEquivalence(unittest.TestCase):
    def test_five_frozen_synthetic_fixtures(self):
        for name,samples in fixtures().items():
            with self.subTest(fixture=name):
                actual,times,freqs,q=independent_q_transform(samples,FS,EPOCH,OUTSEG)
                reference=TimeSeries(samples,sample_rate=FS,t0=EPOCH).q_transform(
                    qrange=(4,64),frange=(20,300),outseg=OUTSEG,
                    whiten=False,norm=False,mismatch=0.2,tres=0.002,fres=1.0)
                expected=np.asarray(reference.value,dtype=np.float64)
                if expected.shape==(len(reference.times),len(reference.frequencies)):
                    expected=expected.T
                np.testing.assert_array_equal(times,np.asarray(reference.times.value))
                np.testing.assert_array_equal(freqs,np.asarray(reference.frequencies.value))
                self.assertEqual(actual.shape,expected.shape)
                scale=max(float(np.max(np.abs(expected))),1e-30)
                maxerr=float(np.max(np.abs(actual-expected))/scale)
                rmserr=float(np.sqrt(np.mean((actual-expected)**2))/
                             max(float(np.sqrt(np.mean(expected**2))),1e-30))
                self.assertLess(maxerr,2e-5,f"{name}: max relative error {maxerr}")
                self.assertLess(rmserr,2e-6,f"{name}: RMS relative error {rmserr}")
                self.assertTrue(np.isfinite(actual).all())
                self.assertGreaterEqual(q,4.0)
                self.assertLessEqual(q,64.0)

if __name__=="__main__":
    unittest.main()
