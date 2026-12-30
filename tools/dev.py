#!/usr/bin/env python3
"""One entry point for testing, simulating, building and flashing TamaPoke.

    python tools/dev.py test              unit, web and emulator tests
    python tools/dev.py sim [SCRIPT...]   emulator scripts, with screenshots
    python tools/dev.py build             compile the release firmware
    python tools/dev.py backup [--port P] copy the board's whole flash to the PC
    python tools/dev.py flash  [--port P] build, back up, then write (save is kept)
    python tools/dev.py restore FILE      write a backup back to the board

Tools are found in $TAMAPOKE_TOOLS (default ~/tp-arduino), then on PATH.
Setup: docs/DEVELOPING.md
"""
import argparse, datetime, glob, os, shutil, struct, subprocess, sys, zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EMU = ROOT / "tools" / "emu"
OUT = EMU / "out"
TOOLS = Path(os.environ.get("TAMAPOKE_TOOLS", Path.home() / "tp-arduino"))
BACKUPS = Path(os.environ.get("TAMAPOKE_BACKUPS", Path.home() / "tamapoke-backups"))
FQBN = ("esp32:esp32:esp32s3:CDCOnBoot=cdc,FlashSize=16M,PSRAM=opi,"
        "PartitionScheme=app3M_fat9M_16MB")
FLASH_SIZE = 16 * 1024 * 1024
EXE = ".exe" if os.name == "nt" else ""


def find(name, *patterns):
    for pattern in patterns:
        hits = sorted(glob.glob(str(TOOLS / pattern), recursive=True))
        if hits:
            return hits[-1]
    hit = shutil.which(name)
    if not hit:
        sys.exit(f"{name} not found. See docs/DEVELOPING.md")
    return hit


def run(cmd, **kw):
    subprocess.run([str(c) for c in cmd], check=True, **kw)


def cxx():
    if os.environ.get("CXX"):
        return [os.environ["CXX"]]
    zig = glob.glob(str(TOOLS / "zig" / "ziglang" / ("zig" + EXE)))
    if zig:
        return [zig[0], "c++"]
    return [find("c++")]


def compile_cpp(out, sources, flags):
    OUT.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ)
    env.setdefault("ZIG_LOCAL_CACHE_DIR", str(TOOLS / "zigcache"))
    env.setdefault("ZIG_GLOBAL_CACHE_DIR", str(TOOLS / "zigcache"))
    run([*cxx(), "-std=c++17", *flags, *sources, "-o", out], env=env)


# ---------- emulator ----------

def unpack_sprites():
    """web/*.pak -> out/mons: 'TPAK', count, (name, size) index, then the blobs."""
    mons = OUT / "mons"
    mons.mkdir(parents=True, exist_ok=True)
    for pak in ("sprites.pak", "sprites-gen3-update.pak"):
        data = (ROOT / "web" / pak).read_bytes()
        assert data[:4] == b"TPAK", pak
        count, pos, index = struct.unpack_from("<H", data, 4)[0], 6, []
        for _ in range(count):
            n = data[pos]
            name = data[pos + 1:pos + 1 + n].decode()
            pos += 1 + n
            index.append((Path(name).name, struct.unpack_from("<I", data, pos)[0]))
            pos += 4
        for name, size in index:
            (mons / name).write_bytes(data[pos:pos + size])
            pos += size
    return mons


def ppm_to_png(ppm):
    data = ppm.read_bytes()
    pixels = data[data.index(b"255\n") + 4:]
    size = 466
    raw = b"".join(b"\0" + pixels[y * size * 3:(y + 1) * size * 3] for y in range(size))

    def chunk(kind, body):
        return struct.pack(">I", len(body)) + kind + body + struct.pack(">I", zlib.crc32(kind + body))

    ppm.with_suffix(".png").write_bytes(
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 2, 0, 0, 0))
        + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b""))
    ppm.unlink()


def build_sim():
    OUT.mkdir(parents=True, exist_ok=True)
    ino = ROOT / "TamaPoke.ino"
    run([sys.executable, EMU / "genproto.py", ino], cwd=OUT)
    (OUT / "sketch.cpp").write_text(
        f'#include "prelude.h"\n#include "proto.h"\n#include "{ino.as_posix()}"\n', encoding="utf-8")
    exe = OUT / ("sim" + EXE)
    sources = [OUT / "sketch.cpp", EMU / "host_impl.cpp", EMU / "font.cpp", EMU / "main.cpp"]
    sources += [ROOT / f for f in ("pet.cpp", "moveset.cpp", "i18n.cpp", "battle.cpp", "species_chirp.cpp", "thumb_format.cpp")]
    compile_cpp(exe, sources, ["-O1", "-w", "-DTAMAPOKE_GEN3_RELEASE",
                               f"-I{OUT}", f"-I{EMU}", f"-I{ROOT}"])
    return exe


def sim(scripts):
    exe, mons = build_sim(), unpack_sprites()
    shots = OUT / "shots"
    shots.mkdir(exist_ok=True)
    failed = []
    for script in scripts or sorted((EMU / "scripts").glob("*.txt")):
        script = Path(script).resolve()
        # strip trailing "# comments"
        text = "\n".join(l.split("#")[0].rstrip() for l in script.read_text(encoding="utf-8").splitlines())
        result = subprocess.run([str(exe)], input=text + "\n", text=True, capture_output=True,
                                cwd=shots, env={**os.environ, "EMU_SPRITES": mons.as_posix()})
        notes = [l for l in (result.stdout + result.stderr).splitlines()
                 if l.startswith(("FAIL", "STATE", "line ", "unknown"))]
        print(f"{'ok  ' if result.returncode == 0 else 'FAIL'} {script.name}", *notes, sep="\n     ")
        if result.returncode:
            failed.append(script.name)
    for ppm in shots.glob("*.ppm"):
        ppm_to_png(ppm)
    print(f"screenshots: {shots}")
    if failed:
        sys.exit("emulator scripts failed: " + ", ".join(failed))


# ---------- tests ----------

def test():
    flags = ["-Wall", "-Wextra", f"-I{ROOT / 'tests' / 'stubs'}", f"-I{ROOT}"]
    suites = {
        "pet_tests": ["tests/pet_tests.cpp", "pet.cpp", "moveset.cpp", "species_chirp.cpp", "thumb_format.cpp", "tests/audio_stub.cpp"],
        "battle_tests": ["tests/battle_tests.cpp", "battle.cpp", "moveset.cpp"],
    }
    for name, sources in suites.items():
        exe = OUT / (name + EXE)
        compile_cpp(exe, [ROOT / s for s in sources], flags)
        run([exe])
    run([find("node", "node/*/node" + EXE), ROOT / "tests" / "web_serial_tests.mjs"], cwd=ROOT / "tests")
    sim([])


# ---------- firmware and board ----------

def build():
    out = TOOLS / "build"
    cmd = [find("arduino-cli", "bin/arduino-cli" + EXE)]
    if (TOOLS / "cli.yaml").exists():
        cmd += ["--config-file", TOOLS / "cli.yaml"]
    run([*cmd, "compile", "--fqbn", FQBN, "--build-property",
         "compiler.cpp.extra_flags=-DTAMAPOKE_GEN3_RELEASE", "--build-path", out, ROOT])
    return out


def esptool(port, *args):
    exe = find("esptool", "data/packages/esp32/tools/esptool_py/*/esptool" + EXE)
    run([exe, "--chip", "esp32s3", *(["--port", port] if port else []), *args])


def read_flash(port, part, chunk=0x40000):
    """Read in pieces: one long read over USB-JTAG can stop partway on Windows.
    A piece that fails in the fast (stub) mode is retried, then read without it."""
    data = b""
    for offset in range(0, FLASH_SIZE, chunk):
        for attempt, extra in enumerate(([], [], ["--no-stub"])):
            try:
                esptool(port, *extra, "read-flash", hex(offset), hex(chunk), part)
                break
            except subprocess.CalledProcessError:
                if attempt == 2:
                    sys.exit(f"Could not read flash at {offset:#x}, nothing was written")
        piece = part.read_bytes()
        if len(piece) != chunk:
            sys.exit(f"Short read at {offset:#x}, nothing was written")
        data += piece
        print(f"backup: {len(data) * 100 // FLASH_SIZE}%", flush=True)
    part.unlink()
    return data


def backup(port):
    BACKUPS.mkdir(parents=True, exist_ok=True)
    path = BACKUPS / f"flash-{datetime.datetime.now():%Y%m%d-%H%M%S}.bin"
    data = read_flash(port, path.with_suffix(".part"))
    path.write_bytes(data)
    if len(data) != FLASH_SIZE or data.count(0xFF) == FLASH_SIZE:
        sys.exit(f"Backup is incomplete or blank, nothing was written: {path}")
    print(f"Backup verified: {path}")


def flash(port):
    out = build()
    # Only these four parts. The save (NVS at 0x9000) is not touched; never
    # write TamaPoke.ino.merged.bin, which would overwrite it with blanks.
    parts = [(0x0, "TamaPoke.ino.bootloader.bin"), (0x8000, "TamaPoke.ino.partitions.bin"),
             (0xE000, "boot_app0.bin"), (0x10000, "TamaPoke.ino.bin")]
    args = [a for offset, name in parts for a in (hex(offset), out / name)]
    backup(port)  # exits on failure, so nothing is written without it
    esptool(port, "write-flash", *args)


def restore(port, path):
    path = Path(path)
    if path.stat().st_size != FLASH_SIZE:
        sys.exit("Not a full 16 MB flash backup")
    backup(port)
    esptool(port, "write-flash", "0x0", path)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=["test", "sim", "build", "backup", "flash", "restore"])
    parser.add_argument("files", nargs="*")
    parser.add_argument("--port")
    a = parser.parse_args()
    if a.command == "test": test()
    elif a.command == "sim": sim(a.files)
    elif a.command == "build": print(build())
    elif a.command == "backup": backup(a.port)
    elif a.command == "flash": flash(a.port)
    elif len(a.files) == 1: restore(a.port, a.files[0])
    else: sys.exit("restore needs one backup file")


if __name__ == "__main__":
    main()
