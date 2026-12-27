import os
import unittest
from unittest.mock import patch, MagicMock
from datetime import date
from salzburgnetz_mcp.provider import clean, request
from salzburgnetz_mcp import server

FIXTURE=b"""Datum;Uhrzeit;UTC;Wert;Einheit;OBIS
01.01.2025;00:15;+01;0,2;kWh;1-0:1.8.0
01.01.2025;00:30;+01;0,3;kWh;1-0:1.8.0
01.01.2025;00:45;+01;;kWh;1-0:1.8.0
01.01.2025;00:15;+01;0,1;kWh;1-0:2.8.0
"""
class Tests(unittest.TestCase):
    def setUp(self): server.CACHE.clear(); server.RATE_LIMIT_UNTIL=0
    def test_group_and_cache(self):
        with patch.dict(os.environ, {"SALZBURG_API_KEY":"test-only","SALZBURG_CUSTOMER":"fixture","SALZBURG_METER":"fixture"}), patch.object(server,"request",return_value=FIXTURE) as api:
            r=server.daily_usage("2025-01-01","2025-01-01")
            self.assertEqual([x["kWh"] for x in r["reported"]],["0.5","0.1"])
            self.assertEqual(r["reported"][0]["blank_rows"],1)
            self.assertFalse(r["reported"][0]["quarter_hour_count_matches"])
            self.assertEqual(server.period_summary("2025-01-01","2025-01-01")["registers"][0]["kWh"],"0.5")
            self.assertEqual(api.call_count,1)
    def test_bad_dates(self):
        for a,b in [("2025-02-31","2025-03-01"),("2025-02-02","2025-01-01"),("2020-01-01","2025-01-01"),("2025-01-01","2099-01-01")]:
            with self.assertRaises(ValueError): server.validate(a,b)
    def test_dst(self):
        self.assertEqual(server.expected_intervals("2025-03-30"),92)
        self.assertEqual(server.expected_intervals("2025-10-26"),100)
    def test_duplicate_exclusion(self):
        rows=[dict(zip(("date","time","utc_offset","obis","kWh","quality_code"),r)) for r in clean(FIXTURE)]
        out=server.aggregate(rows+[rows[0]])
        self.assertEqual(out[0]["duplicate_times"],1)
        self.assertIsNone(out[0]["kWh"])
    def test_missing_credentials(self):
        with patch.dict(os.environ,{},clear=True):
            self.assertFalse(server.meter_status()["configured"])
            with self.assertRaises(ValueError): server.daily_usage("2025-01-01","2025-01-01")
    def test_quota(self):
        with patch.dict(os.environ, {"SALZBURG_API_KEY":"test-only","SALZBURG_CUSTOMER":"fixture","SALZBURG_METER":"fixture"}), patch.object(server,"request",side_effect=ValueError("daily request limit")) as api:
            for i in range(2):
                with self.assertRaises(ValueError): server.daily_usage("2025-01-01","2025-01-01")
            self.assertEqual(api.call_count,1)
    def test_successful_provider_http_201(self):
        opener=MagicMock()
        response=opener.open.return_value.__enter__.return_value
        response.status=201
        response.read.return_value=FIXTURE
        with patch("salzburgnetz_mcp.provider.urllib.request.build_opener",return_value=opener):
            self.assertEqual(request("synthetic-key","12345678","0030000000",date(2025,1,1),date(2025,1,1)),FIXTURE)
        req=opener.open.call_args.args[0]
        self.assertEqual(req.full_url,"https://api.salzburgnetz.at/api/v1/profile")
        self.assertEqual(req.method,"POST")
        self.assertEqual(req.get_header("Authorization"),"Bearer synthetic-key")
        self.assertEqual(req.data,b'{"GPNR": "12345678", "ZP": "0030000000", "AB": "2025-01-01", "BIS": "2025-01-01", "FORMAT": "csv"}')
    def test_invalid_key_rejected_before_network(self):
        with self.assertRaises(ValueError):
            request("not bearer", "12345678","0030000000",date(2025,1,1),date(2025,1,1))
if __name__=="__main__": unittest.main()
