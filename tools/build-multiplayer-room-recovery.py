"""Relink the active multiplayer engine with local room and input fixes."""

from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import re
import runpy


ROOT = Path(__file__).resolve().parents[1]
CACHE = Path('/home/punkech/wz-mp-070')
RECIPE = ROOT / 'vendor/native-frame-timing-179/raw/multiplayer/build.json'
SOURCES = {
    'multiint.cpp': ROOT / 'vendor/native-122/source/multiplayer/src/multiint.cpp',
    'quickjs_backend.cpp': ROOT / 'vendor/native-structure-clearance-154/source/multiplayer/quickjs_backend.cpp',
}
OUTPUT = ROOT / 'work/multiplayer-box-selection'
LIVE = ROOT / 'app/src/main/assets/multiplayer'
BUILD = runpy.run_path(str(ROOT / 'tools/build-native-selection-089.py'))
INTEGRATE = runpy.run_path(str(ROOT / 'tools/integrate-native-runtime.py'))


def relink():
    OUTPUT.mkdir(parents=True, exist_ok=True)
    env = BUILD['environment'](CACHE)

    def compile_object(entry):
        name, source = entry
        replacement = OUTPUT / (name + '.o')
        _, compile_command = BUILD['compile_command'](CACHE, 'src/' + name, source, replacement)
        if name == 'quickjs_backend.cpp':
            includes = ['vendor/native-093/source/common', 'vendor/native-091/source/common',
                        'vendor/native-patrol/source', 'vendor/native-structure-clearance-154',
                        'vendor/native-health-menu-146', 'vendor/native-090/source/common']
            compile_command[1:1] = [flag for path in includes for flag in ('-iquote', str(ROOT / path))]
        BUILD['execute'](compile_command, CACHE, env, OUTPUT / (name + '.log'))
        return name, replacement, compile_command

    with ThreadPoolExecutor(max_workers=2) as pool:
        products = list(pool.map(compile_object, SOURCES.items()))

    command = json.loads(RECIPE.read_text())['isolatedCommand']
    for name, replacement, _ in products:
        owners = [i for i, value in enumerate(command) if value.endswith('/' + name + '.o')]
        if len(owners) != 1:
            raise RuntimeError('Expected one active multiplayer object for ' + name)
        command[owners[0]] = str(replacement)
    command[command.index('-o') + 1] = str(OUTPUT / 'warzone2100.html')
    for i, value in enumerate(command):
        if value.startswith('/mnt/c/timerApp/') and not Path(value).exists() and '/vendor/' in value:
            retained = ROOT / 'vendor' / value.split('/vendor/', 1)[1]
            if retained.is_file():
                command[i] = str(retained)
    BUILD['execute'](command, CACHE, env, OUTPUT / 'link.log')
    (OUTPUT / 'build.json').write_text(json.dumps({
        'compileCommands': {name: cmd for name, _, cmd in products}, 'isolatedCommand': command,
        'baseline': RECIPE.relative_to(ROOT).as_posix(),
    }, indent=2))


def retrofit():
    live_js = LIVE / 'warzone2100.js'
    baseline = live_js.read_text()
    raw = (OUTPUT / 'warzone2100.js').read_text()
    parse_package = INTEGRATE['package_call']
    old_package = parse_package(baseline)
    package_start, package_end, _, _ = parse_package(raw)
    result = raw[:package_start] + old_package[2] + raw[package_end:]

    directory = r'Module\["FS_createPath"\]\("[^"\\]*","[^"\\]*",true,true\);'
    existing = set(re.findall(directory, result))
    missing = [entry for entry in re.findall(directory, baseline) if entry not in existing]
    if missing:
        end = list(re.finditer(directory, result))[-1].end()
        result = result[:end] + ''.join(missing) + result[end:]
    remote = r'var REMOTE_PACKAGE_BASE="[^"\\]+";'
    result = re.sub(remote, lambda _: re.search(remote, baseline)[0], result, count=1)
    retained_output = re.search(r'var out=console\.log\.bind\(console\);.*?var wasmBinary;', baseline, re.S)[0]
    stock_output = 'var out=console.log.bind(console);var err=console.error.bind(console);var wasmBinary;'
    unwired_socket = 'if(flags&32){return-2}'
    if result.count(stock_output) != 1 or result.count(unwired_socket) != 1:
        raise RuntimeError('Unexpected native output or socket hooks')
    result = result.replace(stock_output, retained_output, 1).replace(unwired_socket, 'flags&=~32;', 1)

    # Keep the active worker imports, transport, and onRuntimeInitialized callback.
    worker, found, _ = baseline.partition('\n')
    if not found or "importScripts('socket-bridge.js','lobby-http.js')" not in worker:
        raise RuntimeError('Missing active multiplayer worker imports')
    result = worker + '\n' + runpy.run_path(str(ROOT / 'tools/multiplayer_ipv6.py'))['patch_loader'](result)
    def startup_bounds(script):
        start = script.index('preMain();')
        return start, script.index('readyPromiseResolve?.(Module);', start)
    old_start, old_end = startup_bounds(baseline)
    new_start, new_end = startup_bounds(result)
    result = result[:new_start] + baseline[old_start:old_end] + result[new_end:]
    if parse_package(result)[2] != old_package[2] or INTEGRATE['module_exports'](baseline) - INTEGRATE['module_exports'](result):
        raise RuntimeError('Multiplayer package table or existing exports changed')
    if result.count('wz_js_mp_join_redirect') < 2:
        raise RuntimeError('Multiplayer redirect event is missing')

    quiet = runpy.run_path(str(ROOT / 'tools/quiet_engine_errors.py'))
    wasm = (OUTPUT / 'warzone2100.wasm').read_bytes()
    if (wasm.count(quiet['FORMAT']) != 1 or b'The room command expired before it was sent.' not in wasm
            or b'selection-no-longer-current' not in wasm):
        raise RuntimeError('Multiplayer diagnostic format, room deadline or box-selection guard is missing')
    live_js.write_text(result, newline='\n')
    (LIVE / 'warzone2100.wasm').write_bytes(wasm.replace(quiet['FORMAT'], quiet['QUIET'], 1))


if __name__ == '__main__':
    relink()
    retrofit()
