from pathlib import Path
import json
q=Path('work/terrain-diagnosis-110');p=q/'FINDING.json';d=json.loads(p.read_text())
d['additionalCause']='index.html startup removeRunDependency handler deletes and recreates native config. graphicsConfig forces terrainMode=1, terrainShadingQuality=512, textureSize=2048 but omits textureCompression, so compression defaults back to enabled each launch. Editing persistent emulator config alone does not survive this rewrite.'
d['fixture']='Temporary clean owned5562 only. Original110 APK restored. Attempted native config textureCompression=0 is overwritten by app startup; subsequent original-APK capture remained black with textureCompression=1. No lasting compatibility fix implemented.'
d['proposedFix']='Add a graphics compatibility fallback for affected renderer/compressed texture-array paths in startup configuration. --notexturecompression was verified in diagnostic APK; do not blindly rely on a persisted emulator config preference.'
d['normalAPKConfigAttempt']='normal-apk-uncompressed-result.json and normal-apk-fixture-corrected.png are a FAILED settings-only control: config actually returned to1, screenshot remains black. Filename is historical, not a passing result.'
p.write_text(json.dumps(d,indent=2));print('Recorded startup reset and actual fixture result.')
