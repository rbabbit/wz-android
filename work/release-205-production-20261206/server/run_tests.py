"""Run synthetic v3 tests plus unchanged retained legacy/v2 contracts."""
import importlib.util
import json
from pathlib import Path
import unittest
import wz2100_mode_totals as service

HERE=Path(__file__).resolve().parent
TOOLS=HERE.parents[2]/'tools/vps'
for name,value in list(vars(service).items()):
    if isinstance(value,Path) and (TOOLS/value.name).is_file():setattr(service,name,TOOLS/value.name)
spec=importlib.util.spec_from_file_location('retained_legacy_contracts',TOOLS/'test_wz2100_stats.py')
legacy=importlib.util.module_from_spec(spec);spec.loader.exec_module(legacy)
import test_schema3
import test_caddy_transform
suite=unittest.TestSuite([unittest.defaultTestLoader.loadTestsFromModule(legacy),unittest.defaultTestLoader.loadTestsFromModule(test_schema3),unittest.defaultTestLoader.loadTestsFromModule(test_caddy_transform)])
result=unittest.TextTestRunner(verbosity=2).run(suite)
if not result.wasSuccessful():raise SystemExit(1)
print(json.dumps({'passed':True,'tests':result.testsRun,'synthetic':True,'remoteRequests':0,'productionWrites':0}))
