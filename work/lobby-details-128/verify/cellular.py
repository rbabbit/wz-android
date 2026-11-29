from pathlib import Path
import sys,json,time,re,importlib.util
R=Path.cwd();Q=R/'work/lobby-details-128/verify';s=importlib.util.spec_from_file_location('t',R/'work/mp-connect-128/android-checks.py');t=importlib.util.module_from_spec(s);s.loader.exec_module(t);t.Q=Q;l=t.l;l.ui.OUT=Q
before={key:l.ui.adb('shell','settings','get','global',key).decode().strip() for key in ['wifi_on','mobile_data']};(Q/'network-before.json').write_text(json.dumps(before))
l.ui.adb('shell','svc','data','enable');l.ui.adb('shell','svc','wifi','disable')
try:
 end=time.time()+20;transport=None
 while time.time()<end:
  c=l.ui.adb('shell','dumpsys','connectivity').decode();active=re.search(r'Active default network: (\d+)',c)
  agent=re.search(r'NetworkAgentInfo\{network\{'+active[1]+r'\}[\s\S]*?nc\{\[ Transports: ([A-Z|]+) Capabilities: ([^\]]+)',c) if active else None
  if agent and agent[1]=='CELLULAR' and 'VALIDATED' in agent[2]:transport={'defaultNetwork':active[1],'transport':agent[1],'validated':True};break
  time.sleep(.2)
 t.check('Validated emulator cellular network active',transport is not None,transport)
 t.join('10.0.2.2:22122','verified-emulated-cellular-ipv4');t.leave('verified-emulated-cellular-ipv4')
 t.join('[::1]:22127','verified-emulated-cellular-ipv6');t.leave('verified-emulated-cellular-ipv6')
finally:
 l.ui.adb('shell','svc','wifi','enable' if before['wifi_on']=='1' else 'disable');l.ui.adb('shell','svc','data','enable' if before['mobile_data']=='1' else 'disable')
 after={key:l.ui.adb('shell','settings','get','global',key).decode().strip() for key in before};t.check('Original emulator network settings restored',before==after,after);(Q/'network-restored.json').write_text(json.dumps(after))
