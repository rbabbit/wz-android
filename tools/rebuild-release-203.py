"""Rebuild203direct release using local Android SDK and signing environment."""
from pathlib import Path
import os,subprocess
ROOT=Path(__file__).resolve().parents[1]
required=('WZ_RELEASE_KEYSTORE','WZ_RELEASE_KEY_ALIAS','WZ_RELEASE_KEY_PASSWORD','WZ_RELEASE_STORE_PASSWORD')
if any(not os.environ.get(k) for k in required):
    raise SystemExit('Configure the existing WZ_RELEASE_* signing environment locally; never commit credentials.')
gradle=ROOT/('gradlew.bat' if os.name=='nt' else 'gradlew')
subprocess.run([str(gradle),':app:assembleRelease','-PplayStoreBuild=false','-PdirectDataDownload=true',
 '-PwarzoneMonetisationTest=true','-PwarzoneMonetisationLive=false','--offline','--no-daemon','--console=plain',
 '-x',':app:lintVitalRelease','-x',':app:lintVitalAnalyzeRelease','-x',':app:lintVitalReportRelease'],cwd=ROOT,check=True)
print('Build output: app/build/outputs/apk/release/app-release.apk')
print('The rebuilt APK is not assumed byte-identical to the retained signed release; verify separately.')
