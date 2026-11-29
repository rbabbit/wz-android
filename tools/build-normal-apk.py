"""Build only the signed normal/updater APK using private existing-key inputs."""
from pathlib import Path
import argparse, getpass, os, subprocess
from multiplayer_ipv6 import ensure_android_ipv6
from quiet_engine_errors import ensure_quiet_errors

ROOT=Path(__file__).resolve().parents[1]
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--keystore',required=True)
    parser.add_argument('--alias',default='AndroidDebugKey')
    parser.add_argument('--java-home',required=True)
    parser.add_argument('--android-sdk',required=True)
    parser.add_argument('--online',action='store_true')
    parser.add_argument('--small',action='store_true',help='Build the direct APK with verified startup data downloads; never used for Play.')
    ads=parser.add_mutually_exclusive_group()
    ads.add_argument('--test-ads',action='store_true',help='Enable map gates with Google demo ad IDs.')
    ads.add_argument('--live-ads',action='store_true',help='Enable live ads without changing the normal APK/update channel.')
    parser.add_argument('--admob-app-id',default=os.environ.get('WZ_ADMOB_APP_ID',''))
    parser.add_argument('--admob-rewarded-unit',default=os.environ.get('WZ_ADMOB_REWARDED_UNIT',''))
    args=parser.parse_args()
    ensure_android_ipv6(ROOT)
    ensure_quiet_errors(ROOT)
    if args.live_ads and not (args.admob_app_id and args.admob_rewarded_unit):
        parser.error('--live-ads requires --admob-app-id and --admob-rewarded-unit (or WZ_ADMOB_* environment values).')
    assert Path(args.keystore).is_file()
    assert (Path(args.java_home)/'bin/java.exe').is_file()
    assert Path(args.android_sdk).is_dir()
    env=os.environ.copy()
    env.update(JAVA_HOME=str(Path(args.java_home).resolve()),ANDROID_HOME=str(Path(args.android_sdk).resolve()),
               WZ_RELEASE_KEYSTORE=str(Path(args.keystore).resolve()),WZ_RELEASE_KEY_ALIAS=args.alias)
    env['WZ_RELEASE_STORE_PASSWORD']=env.get('WZ_RELEASE_STORE_PASSWORD') or getpass.getpass('Keystore password: ')
    env['WZ_RELEASE_KEY_PASSWORD']=env.get('WZ_RELEASE_KEY_PASSWORD') or env['WZ_RELEASE_STORE_PASSWORD']
    env['PATH']=str(Path(args.java_home)/'bin')+os.pathsep+env.get('PATH','')
    command=[str(ROOT/'gradlew.bat'),':app:clean',':app:assembleRelease','-PplayStoreBuild=false','-PdirectDataDownload='+str(args.small).lower(),
             '-PwarzoneMonetisationTest='+str(args.test_ads).lower(),
             '-PwarzoneMonetisationLive='+str(args.live_ads).lower(),'--no-daemon','--console=plain',
             '-Dorg.gradle.jvmargs=-Xmx4g -XX:MaxMetaspaceSize=1g -XX:-HeapDumpOnOutOfMemoryError -Dfile.encoding=UTF-8']
    if args.live_ads:
        command+=['-PwarzoneAdMobAppId='+args.admob_app_id,'-PwarzoneAdMobRewardedUnit='+args.admob_rewarded_unit]
    if not args.online: command.append('--offline')
    raise SystemExit(subprocess.run(command,cwd=ROOT,env=env).returncode)
if __name__=='__main__': main()
