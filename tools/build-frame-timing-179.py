"""Correct elapsed browser-frame accounting in the retained resize-enabled engines."""
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import runpy
import shlex
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "vendor/native-frame-timing-179"
VENDOR = ROOT / "vendor"
BUILD = runpy.run_path(str(ROOT / "tools/build-native-selection-089.py"))
CACHES = {
    "offline": Path("/home/punkech/wz-blueprint-20261107"),
    "multiplayer": Path("/home/punkech/wz-mp-070"),
}
RECIPES = {
    "shared": (VENDOR / "native-unit-collision-165/raw/shared/build.json", "offline"),
    "towers": (VENDOR / "native-unit-collision-165/raw/towers/build.json", "offline"),
    "maze": (VENDOR / "native-unit-collision-165/raw/maze/build.json", "offline"),
    "multiplayer": (VENDOR / "native-truck-size-157/raw/multiplayer/build.json", "multiplayer"),
}
ARCHIVE = "lib/sdl/libsdl-backend.a"
OBJECT = "lib/sdl/CMakeFiles/sdl-backend.dir/main_sdl.cpp.o"
OLD = "wz_emscripten_did_finish_render(lastLoopReturn - wzGetTicks());"
FIXED = "// Browser rendering time elapsed since the previous native frame returned.\n\t\twz_emscripten_did_finish_render(wzGetTicks() - lastLoopReturn);"


def compile_backend(family):
    cache = CACHES[family]
    out = OUT / "source" / family
    out.mkdir(parents=True, exist_ok=True)
    source_path = cache / "source/lib/sdl/main_sdl.cpp"
    source = source_path.read_text()
    assert source.count(OLD) == 1
    patched = out / source_path.name
    patched.write_text(source.replace(OLD, FIXED))
    obj = out / "main_sdl.cpp.o"
    commands = BUILD["run"](["ninja", "-C", str(cache / "build"), "-t", "commands", OBJECT])
    command = shlex.split(commands.splitlines()[-1])
    for key, val in (("-o", obj), ("-MF", obj.with_suffix(".o.d")), ("-MT", obj), ("-c", patched)):
        command[command.index(key)+1] = str(val)
    command[1:1] = ["-iquote", str(source_path.parent)]
    env = BUILD["environment"](cache)
    BUILD["execute"](command, cache, env, out / "compile.log")
    archive = out / "libsdl-backend.a"
    shutil.copy2(cache / "build" / ARCHIVE, archive)
    ar = cache / "emsdk/upstream/emscripten/emar"
    subprocess.run([str(ar), "rs", str(archive), str(obj)], env=env, check=True)
    members = subprocess.check_output([str(ar), "t", str(archive)], env=env, text=True).splitlines()
    assert members.count(obj.name) == 1
    print(f"Compiled {family} browser clock correction", flush=True)
    return archive


def link_engine(variant, backend):
    recipe, family = RECIPES[variant]
    out = OUT / "raw" / variant
    out.mkdir(parents=True, exist_ok=True)
    command = json.loads(recipe.read_text())["isolatedCommand"][:]
    assert command.count(ARCHIVE) == 1
    command[command.index(ARCHIVE)] = str(backend[family])
    command[command.index("-o")+1] = str(out / "warzone2100.html")
    env = BUILD["environment"](CACHES[family])
    BUILD["execute"](command, CACHES[family], env, out / "link.log")
    (out / "build.json").write_text(json.dumps({
        "isolatedCommand": command,
        "baseline": recipe.relative_to(ROOT).as_posix(),
        "replacement": str(backend[family]),
    }, indent=2))
    print(f"Linked {variant}", flush=True)


if __name__ == "__main__":
    with ThreadPoolExecutor(max_workers=2) as pool:
        backends = dict(zip(CACHES, pool.map(compile_backend, CACHES)))
        list(pool.map(lambda variant: link_engine(variant, backends), RECIPES))
