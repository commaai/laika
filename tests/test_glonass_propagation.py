import unittest

import numpy as np

from laika.ephemeris import GLONASSEphemeris, ephemeris_structs
from laika.gps_time import GPSTime, utc_to_gpst


def get_r08_ephemeris(epoch_utc, pos, vel, acc):
  n4, nt, seconds = utc_to_gpst(epoch_utc).as_glonass()
  data = ephemeris_structs.GlonassEphemeris.new_message(
    svId=8, n4=n4, nt=nt, tb=int(seconds / 900),
    x=pos[0], y=pos[1], z=pos[2],
    xVel=vel[0], yVel=vel[1], zVel=vel[2],
    xAccel=acc[0], yAccel=acc[1], zAccel=acc[2])
  return GLONASSEphemeris(data)


class TestGlonassPropagation(unittest.TestCase):
  def test_propagate_to_next_broadcast(self):
    # Consecutive R08 records from brdc1220.24g, 2024-05-01 00:15 and 00:45 UTC (km, km/s, km/s^2)
    eph = get_r08_ephemeris(GPSTime(2312, 259200 + 15*60),
                            [-234.958007812, 16172.8061523, -19648.3413086],
                            [-1.43483734131, -2.29856967926, -1.87117481232],
                            [9.31322574616e-10, 3.72529029846e-09, 0.])
    next_eph = get_r08_ephemeris(GPSTime(2312, 259200 + 45*60),
                                 [-3332.34179688, 11968.4501953, -22207.8120117],
                                 [-1.99027919769, -2.32473659515, -0.954051017761],
                                 [9.31322574616e-10, 2.79396772385e-09, 9.31322574616e-10])

    for start, end in ((eph, next_eph), (next_eph, eph)):
      pos, vel, _, _ = start._get_sat_info(end.epoch)
      expected_pos, expected_vel, _, _ = end._get_sat_info(end.epoch)
      self.assertLess(np.linalg.norm(pos - expected_pos), 4)
      self.assertLess(np.linalg.norm(vel - expected_vel), 0.005)


if __name__ == "__main__":
  unittest.main()
