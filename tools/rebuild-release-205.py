"""Rebuild205 direct candidate using process-only existing signing inputs."""
from pathlib import Path
import os,subprocess
root=Path(__file__).resolve().parents[1]
required=('WZ_RELEASE_KEYSTORE','WZ_RELEASE_KEY_ALIAS','WZ_RELEASE_STORE_PASSWORD','WZ_RELEASE_KEY_PASSWORD')
if any(not os.environ.get(k) for k in required):raise SystemExit('Set existing WZ_RELEASE_* environment locally; credentials are never source.')
subprocess.run([str(root/('gradlew.bat' if os.name=='nt' else 'gradlew')),':app:assembleRelease','-PwarzoneTelemetryProductionFfa=true','-PwarzoneTelemetryQa=false','-PplayStoreBuild=false','-PdirectDataDownload=true','-PwarzoneMonetisationTest=true','-PwarzoneMonetisationLive=false','--offline','--no-daemon','--console=plain','-x',':app:lintVitalRelease','-x',':app:lintVitalAnalyzeRelease','-x',':app:lintVitalReportRelease'],cwd=root,check=True)
print('Output: app/build/outputs/apk/release/app-release.apk; validate independently before publication.')
