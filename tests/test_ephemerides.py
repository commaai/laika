import numpy as np
import unittest

#from datetime import datetime, timezone
from laika.ephemeris import EphemerisType, read_prn_data
from laika.gps_time import GPSTime
#from laika.constants import SECS_IN_DAY
from laika.constants import SPEED_OF_LIGHT
from laika import AstroDog

gps_times_list = [[2300, 415621.0],
                  [2330, 455457.0],
                  [2360, 443787.0]]

svIds = ['G07', 'G31', 'R08']
gps_times = [GPSTime(*gps_time_list) for gps_time_list in gps_times_list]


class TestAstroDog(unittest.TestCase):
  '''
  def test_nav_vs_orbit_now(self):
    dog_orbit = AstroDog(valid_ephem_types=EphemerisType.all_orbits())
    dog_nav = AstroDog(valid_ephem_types=EphemerisType.NAV)
    gps_time = GPSTime.from_datetime(datetime.now(timezone.utc)) - SECS_IN_DAY*3
    for svId in svIds:
      sat_info_nav = dog_nav.get_sat_info(svId, gps_time)
      assert sat_info_nav is not None, f"Failed to get sat info for {svId} at {gps_time}"
      sat_info_orbit = dog_orbit.get_sat_info(svId, gps_time)
      assert sat_info_orbit is not None
      np.testing.assert_allclose(sat_info_nav[0], sat_info_orbit[0], rtol=0, atol=5e2)
      np.testing.assert_allclose(sat_info_nav[1], sat_info_orbit[1], rtol=0, atol=1e0)
      np.testing.assert_allclose(sat_info_nav[2], sat_info_orbit[2], rtol=0, atol=1e-7)
      np.testing.assert_allclose(sat_info_nav[3], sat_info_orbit[3], rtol=0, atol=1e-10)
  '''

  def test_nav_vs_orbit_old(self):
    dog_orbit = AstroDog(valid_ephem_types=EphemerisType.all_orbits())
    dog_nav = AstroDog(valid_ephem_types=EphemerisType.NAV)
    for gps_time in gps_times:
      for svId in svIds:
        sat_info_nav = dog_nav.get_sat_info(svId, gps_time)
        assert sat_info_nav is not None
        sat_info_orbit = dog_orbit.get_sat_info(svId, gps_time)
        assert sat_info_orbit is not None
        dog_orbit.get_delay(svId, gps_time, np.array([-2703115.2660, -4291768.3500, 3854247.9590]))
        np.testing.assert_allclose(sat_info_nav[0], sat_info_orbit[0], rtol=0, atol=5)
        np.testing.assert_allclose(sat_info_nav[1], sat_info_orbit[1], rtol=0, atol=.1)
        np.testing.assert_allclose(sat_info_nav[2], sat_info_orbit[2], rtol=0, atol=1e-7)
        np.testing.assert_allclose(sat_info_nav[3], sat_info_orbit[3], rtol=0, atol=1e-11)

  def test_read_prn_data(self):
    prn = 'G01'
    deg = 16

    def get_single_measurement(t):
      return [(EphemerisType.ULTRA_RAPID_ORBIT, GPSTime(0,0), "filename.filetype"), GPSTime(week=2177, tow=172800.0 + t),
                                                                    -22481344.405, -14485178.376, -554329.557, 0.000555129133]

    data = {prn: [get_single_measurement(t * 900) for t in range(deg + 1)]}
    data[prn][0][5] = 0.01
    # Verify no error
    ephems = read_prn_data(data, prn, deg=deg, deg_t=1)
    self.assertEqual(1, len(ephems))

    # should return empty list because of one faulty satellite
    data[prn][0][5] = 1.
    ephems = read_prn_data(data, prn, deg=deg, deg_t=1)
    self.assertEqual(0, len(ephems))

  def test_read_prn_data_sample_intervals(self):
    prn = 'G01'
    t0 = GPSTime(2312, 259200.)
    radius, orbit_rate = 26.56e6, 1.4585e-4
    clock_bias, clock_rate = 1e-4, 1e-11

    def get_pos(t):
      return radius * np.array([np.cos(orbit_rate * t), np.sin(orbit_rate * t), 0.5])

    for interval in (300, 900):
      data = {prn: [[(EphemerisType.FINAL_ORBIT, t0, "filename"), t0 + t, *get_pos(t), clock_bias + clock_rate * t]
                    for t in range(0, 6*3600, interval)]}
      for eph in read_prn_data(data, prn):
        self.assertEqual(eph.max_time_diff, min(3600, 8 * interval))
        for dt in (-eph.max_time_diff, eph.max_time_diff):
          time = eph.epoch + dt
          pos, vel, clock_err, clock_rate_err = eph._get_sat_info(time)
          clock_err += 2 * np.inner(pos, vel) / SPEED_OF_LIGHT**2
          np.testing.assert_allclose(pos, get_pos(time - t0), rtol=0, atol=1)
          np.testing.assert_allclose(clock_err, clock_bias + clock_rate * (time - t0), rtol=0, atol=1e-10)
          np.testing.assert_allclose(clock_rate_err, clock_rate, rtol=0, atol=1e-14)


if __name__ == "__main__":
  unittest.main()
