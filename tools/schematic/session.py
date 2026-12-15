"""Loaded at the start of each kicad_script call while the schematic is being drawn.

run(name)   executes one script of this folder in the session
build(name) draws one sheet as a draft, lists what the file check finds and shows KiCad's plot of it
edit(name, [(old, new), ...]) changes a script, each `old` text exactly once
"""
from pathlib import Path

SCRIPTS = Path.cwd() / "tools" / "schematic"


def run(script_name):
    exec(compile((SCRIPTS / script_name).read_text(encoding="utf-8"), script_name, "exec"), globals())


def edit(script_name, replacements):
    path = SCRIPTS / script_name
    source = path.read_text(encoding="utf-8")
    for old, new in replacements:
        if source.count(old) != 1:
            raise RuntimeError(f"{script_name}: expected one match for {old[:60]!r}, found {source.count(old)}")
        source = source.replace(old, new)
    path.write_text(source, encoding="utf-8")


def build(script_name, crop=(10, 10, 290, 180), scale=7, show=True):
    run("builder.py")
    run(script_name)
    text({"sheet": S.title, "parts": result["parts"], "loose": result["loose"], "labelOnly": result["labelOnly"]})
    if show:
        image(picture_of(result["draft"], scale=scale, crop=crop))
