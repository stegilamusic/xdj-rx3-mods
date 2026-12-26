# SPDX-License-Identifier: MPL-2.0
"""Lay the image out, not encrypted, where the test console expects it: stage.py CONSOLE [module,module...]"""
import pathlib, shutil, sys
sys.dont_write_bytecode = True
root = pathlib.Path(__file__).resolve().parents[2]
chroot = pathlib.Path(sys.argv[1])
wanted = sys.argv[2].split(',') if len(sys.argv) > 2 and sys.argv[2] else None
sys.path.insert(0, str(root))
from app.runtime import build as b
defs = b.discover_patches(root, "1.20")
ids = wanted or [d.patch_id for d in defs]
sel = b.resolve_patches(defs, ids)
staging = chroot / "mnt/iso"
if staging.exists():
    shutil.rmtree(staging)
modules = staging / "modules"; modules.mkdir(parents=True)
shutil.copy2(root / "mod/autoexec.sh", staging / "autoexec.sh")
(staging / "toolkit-version").write_text("dev\n")
(staging / "lib").mkdir()
for n in ("module-api.sh", "safe-mode.sh"):
    shutil.copy2(root / "mod/lib" / n, staging / "lib" / n)
(modules / "compatibility").mkdir()
shutil.copy2(root / "mod/compatibility.sh", modules / "compatibility/module.sh")
for p in sel:
    d = modules / p.runtime_directory; d.mkdir(parents=True, exist_ok=True)
    for f in p.files:
        w = d / f.target; w.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(p.directory / f.source, w); w.chmod(0o755 if f.executable else 0o644)
    if p.arm_hook:
        out = d / p.arm_hook.target
        b.compile_arm_hook(p.directory / p.arm_hook.source, out,
                           sources=tuple(p.directory.parent / u for u in p.arm_hook.sources))
(modules / "index").write_text("".join(f"{i}\n" for i in ["compatibility"] + [p.runtime_directory for p in sel]))
(modules / "utility").write_text("".join(f"{p.patch_id}|{l}|{int('core' in b.required_closure(sel,[p.patch_id]))}\n" for p, l in b._utility_rows(sel)))
(modules / "settings").write_text(b.settings_index(sel))
print("selected:", " ".join(p.patch_id for p in sel))
