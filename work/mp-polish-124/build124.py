"""Compile the local normal demo-ad APK. No tests, lint or device operations."""
from pathlib import Path
import os, re, subprocess

R = Path(__file__).resolve().parents[2]
Q = Path(__file__).resolve().parent
JAVA = Path('C:/Program Files/Android/Android Studio/jbr')
SDK = Path('C:/Users/punke/AppData/Local/Android/Sdk')
PREVIOUS = Path('C:/Users/punke/Downloads/Warzone-2100-Android-0.99.123-Maze-Intelligence-Fix-Test.apk')

def main():
    env = os.environ.copy()
    env.update(JAVA_HOME=str(JAVA), ANDROID_HOME=str(SDK))
    env['PATH'] = str(JAVA/'bin') + os.pathsep + env.get('PATH', '')
    if not env.get('WZ_RELEASE_KEYSTORE'):
        env.update(WZ_RELEASE_KEYSTORE='C:/Users/punke/.android/debug.keystore',
                   WZ_RELEASE_KEY_ALIAS='AndroidDebugKey',
                   WZ_RELEASE_STORE_PASSWORD='android', WZ_RELEASE_KEY_PASSWORD='android')
    assert Path(env['WZ_RELEASE_KEYSTORE']).is_file()
    signer = SDK/'build-tools/36.0.0/apksigner.bat'
    previous = subprocess.run([str(signer),'verify','--print-certs',str(PREVIOUS)],
                              env=env,capture_output=True,text=True,check=True).stdout
    key = subprocess.run([str(JAVA/'bin/keytool.exe'),'-list','-v','-keystore',env['WZ_RELEASE_KEYSTORE'],
                          '-alias',env['WZ_RELEASE_KEY_ALIAS'],'-storepass:env','WZ_RELEASE_STORE_PASSWORD'],
                         env=env,capture_output=True,text=True,check=True).stdout
    expected = re.search(r'Signer #1 certificate SHA-256 digest: ([0-9a-f]+)',previous).group(1)
    actual = re.search(r'SHA256:\s*([A-Fa-f0-9:]+)',key).group(1).replace(':','').lower()
    assert expected == actual, 'Signing identity must match the retained APK'
    files = ['multiplayer/room-ui.js','multiplayer/native-ui-adapter.js','warzone-touch-controls.js','warzone-command-pages.js','warzone/ui/command-wheel.js','warzone/quick-towers.js','warzone/world-build.js']
    for p in files:
        subprocess.run(['node','--check',str(R/'app/src/main/assets'/p)],env=env,check=True)
    command = [str(R/'gradlew.bat'), ':app:assembleRelease', '-PplayStoreBuild=false',
               '-PwarzoneMonetisationTest=true', '-PwarzoneMonetisationLive=false',
               '--offline', '--no-daemon', '--console=plain',
               '-x',':app:lintVitalRelease','-x',':app:lintVitalAnalyzeRelease','-x',':app:lintVitalReportRelease',
               '-Dorg.gradle.jvmargs=-Xmx4g -XX:MaxMetaspaceSize=1g -XX:-HeapDumpOnOutOfMemoryError -Dfile.encoding=UTF-8']
    print('Syntax parsed; retained signing identity matched. Compiling APK without tests/lint.', flush=True)
    with (Q/'build.log').open('w',encoding='utf-8') as log:
        result = subprocess.run(command,cwd=R,env=env,stdout=log,stderr=subprocess.STDOUT)
    if result.returncode:
        print((Q/'build.log').read_text()[-6000:])
        raise SystemExit(result.returncode)
    apk = R/'app/build/outputs/apk/release/app-release.apk'
    cert = subprocess.run([str(signer),'verify','--print-certs',str(apk)],env=env,
                          capture_output=True,text=True,check=True).stdout
    assert re.search(r'Signer #1 certificate SHA-256 digest: ([0-9a-f]+)',cert).group(1) == expected
    print('BUILD SUCCESSFUL; APK signature verified with the retained signing identity.', flush=True)

if __name__ == '__main__': main()
