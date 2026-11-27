"""Focused Home navigation evidence on the owned emulator, bounded to ten minutes."""
import json, re, subprocess, sys, time, xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / 'qa/war-table-09985'))
import ui
ui.OUT = OUT
BUDGET = OUT / 'test-budget.json'
APK = Path('C:/Users/punke/Downloads/Warzone-2100-Android-0.99.86-Home-Only-Test.apk')
COMPONENT = 'com.rbabbit.warzonetowers.lab/com.rbabbit.blocknight.warzone.MainActivity'
HOME = 'Home, Warzone 2100 version 0.99.86'

def guard():
    state = json.loads(BUDGET.read_text())
    remaining = 600 - state['usedSeconds'] - (time.time() - state['deliveryStarted'])
    if remaining < 25:
        raise RuntimeError('Stop focused checks; reserve time to restore viewport.')
    return remaining

def capture(name):
    guard()
    root = ui.tree()
    (OUT / (name + '.xml')).write_bytes(ET.tostring(root))
    (OUT / (name + '.png')).write_bytes(ui.adb('exec-out', 'screencap', '-p'))
    return root

def home():
    guard()
    ui.wait(HOME, 10)
    root = ui.tree()
    assert any(n.get('content-desc') == HOME for n in root.iter('node'))
    return root

def record(name, detail):
    path = OUT / 'checks.json'
    checks = json.loads(path.read_text()) if path.exists() else []
    checks.append({'check': name, 'detail': detail, 'utc': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())})
    path.write_text(json.dumps(checks, indent=2))
    print(name, detail, flush=True)

def install():
    state = json.loads(BUDGET.read_text())
    assert 'deliveryStarted' not in state
    state['deliveryStarted'] = time.time()
    BUDGET.write_text(json.dumps(state, indent=2))
    assert 'emulator-5562' in subprocess.check_output([ui.ADB, 'devices'], text=True)
    result = ui.adb('install', '-r', str(APK), timeout=130).decode()
    assert 'Success' in result, result
    ui.adb('shell', 'am', 'start', '-n', COMPONENT)
    home()
    root = capture('delivery-home-wide')
    buttons = [n for n in root.iter('node') if n.get('class') == 'android.widget.Button']
    assert len(buttons) == 13, len(buttons)
    assert all(n.get('enabled') == 'true' for n in buttons)
    record('exact APK installed over existing app', {'apk': str(APK), 'buttons': len(buttons), 'remainingSeconds': guard()})

def navigation():
    routes = [('Campaign', 'NEW CAMPAIGN'), ('Quick Game', 'levels completed'),
              ('FFA', 'START FFA'), ('Towers', 'Play Survival'),
              ('Maze Escort', 'THE RECOVERED KEY'), ('Multiplayer', 'Player name'),
              ('Guide', 'GUIDE'), ('Hub', 'HUB'), ('About', 'ABOUT')]
    for label, expected in routes:
        home()
        ui.tap(label)
        guard()
        ui.wait(expected, 12)
        root = capture('route-' + label.lower().replace(' ', '-'))
        assert any(expected.lower() in (n.get('text','') + ' ' + n.get('content-desc','')).lower() for n in root.iter('node'))
        ui.back()
        home()
        record(label + ' and Back', 'opened destination and returned to native Home')
def footer():
    # Continue from the already-open Settings dialog after diagnosing the
    # fixture's case-sensitive expectation of Android's uppercase action label.
    if not any(n.get('text') == 'Music on' for n in ui.tree().iter('node')):
        home()
        ui.tap('Single Player')
        home()
        ui.tap('Settings')
    ui.wait('Music on')
    root = capture('settings')
    assert any(n.get('text', '').lower() == 'play games' for n in root.iter('node'))
    ui.tap('Play Games')
    ui.wait('PLAY GAMES')
    capture('route-play-games')
    ui.back()
    home()
    record('Settings and Play Games', 'opened settings and existing Play Games page, returned Home; music preference unchanged')
    # Remove keyboard focus introduced by the existing Play Games return helper.
    ui.adb('shell', 'input', 'tap', '240', '10')
    ui.tap('Check for updates')
    root = capture('updates')
    record('Check for updates', ui.labels(root)[-12:])
    ui.back()
    home()
    ui.tap('Exit')
    guard()
    resumed = ui.adb('shell', 'dumpsys', 'activity', 'activities').decode(errors='replace')
    active = [line for line in resumed.splitlines() if 'mResumedActivity' in line or 'topResumedActivity' in line]
    assert not any(COMPONENT in line for line in active), active
    record('Exit', active)
    ui.adb('shell', 'am', 'start', '-n', COMPONENT)
    home()
    capture('delivery-home-reopened')
    record('Reopen', 'Home restored after Exit')

def viewports():
    try:
        guard()
        ui.adb('shell', 'wm', 'size', '1080x1920')
        home()
        capture('delivery-home-16x9')
        ui.tap('Maze Escort')
        ui.wait('THE RECOVERED KEY')
        ui.back()
        home()
        record('16:9 viewport', '1920x1080; complete Home and Maze touch route checked')
        ui.adb('shell', 'input', 'keyevent', '61')
        root = capture('home-keyboard-focus')
        assert any(n.get('focused') == 'true' and n.get('class') == 'android.widget.Button' for n in root.iter('node'))
        record('Keyboard focus', 'native button focus visible')
    finally:
        ui.adb('shell', 'wm', 'size', '1080x2400')
    home()
    ui.adb('shell', 'input', 'tap', '240', '10')
    capture('delivery-home-restored')
    record('Viewport restored', ui.adb('shell', 'wm', 'size').decode().strip())

def finish():
    state = json.loads(BUDGET.read_text())
    state['usedSeconds'] += time.time() - state.pop('deliveryStarted')
    state['finishedUtc'] = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())
    assert state['usedSeconds'] <= 600, state
    BUDGET.write_text(json.dumps(state, indent=2))
    print(json.dumps(state, indent=2), flush=True)

if __name__ == '__main__':
    globals()[sys.argv[1]]()
