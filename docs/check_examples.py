"""Compare the documentation with the source. Standard library only; the package is not imported."""
import ast
import importlib.util
import json
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
errors = []


def text(name):
    return (ROOT / name).read_text(encoding="utf-8")


def same(what, documented, code):
    if documented != code:
        errors.append(f"{what}: documented {documented!r}, code {code!r}")


def value(node):
    if isinstance(node, ast.Constant):
        return node.value
    if isinstance(node, ast.Call) and getattr(node.func, "id", "") == "expanduser":
        return node.args[0].value
    return None


def class_info(source, name):
    cls = next(n for n in ast.parse(source).body if isinstance(n, ast.ClassDef) and n.name == name)
    fields = {n.target.id: value(n.value) for n in cls.body if isinstance(n, ast.AnnAssign)}
    methods = {n.name: ", ".join(a.arg for a in n.args.args if a.arg != "self")
               for n in cls.body if isinstance(n, ast.FunctionDef)}
    return fields, methods


def cell(v):
    return json.dumps(v) if isinstance(v, bool) else str(v)


fields, methods = class_info(text("ovos_microphone_plugin_files/__init__.py"), "FilesMicrophone")
own = {k: cell(v) for k, v in fields.items() if not k.startswith("_") and k != "current_file"}

# Base fields: from the installed ovos-plugin-manager, else from the asserts of the unit tests.
spec = importlib.util.find_spec("ovos_plugin_manager")
base, base_methods = {}, set()
if spec:
    template = Path(spec.origin).parent / "templates" / "microphone.py"
    raw, base_methods = class_info(template.read_text(encoding="utf-8"), "Microphone")
    base = {k: cell(v) for k, v in raw.items()}
else:
    base = dict(re.findall(r"assertEqual\(mic\.(sample_\w+), (\d+)\)", text("test/test_microphone.py")))

readme = text("README.md")
table = dict(re.findall(r"^\| `(\w+)` \| `([^`]*)` \|", readme, re.M))
for key, default in {**base, **own}.items():
    same(f"default of {key}", table.get(key), default)
extra = set(table) - set(own) - set(base)
if spec:
    same("keys that no class has", sorted(extra), [])
else:
    print(f"NOT COMPARED (ovos-plugin-manager not installed): {sorted(extra)}")
print(f"compared {len(set(table) - extra)} of {len(table)} configuration keys")

project = tomllib.loads(text("pyproject.toml"))["project"]
entry_points = list(project["entry-points"]["opm.microphone"])
pages = ["README.md", "AGENTS.md"] + sorted(f"docs/{p.name}" for p in (ROOT / "docs").glob("*.md"))

blocks = 0
for page in pages:
    body = text(page)
    for block in re.findall(r"```json\n(.*?)```", body, re.S):
        mic = json.loads(block)["listener"]["microphone"]
        blocks += 1
        same(f"{page} module", [mic["module"]], entry_points)
        inner = [k for k in mic if k != "module"]
        same(f"{page} block name", inner, entry_points)
        for key in mic.get(mic["module"], {}):
            same(f"{page} key {key} is in the table", key in table, True)
    for package in re.findall(r"uv pip install --prerelease=allow (\S+)\n", body):
        same(f"{page} package", package, project["name"])
    for folder in re.findall(r"~/\w+", body):
        if folder != "~/":
            same(f"{page} folder", folder, own["files_folder"])
print(f"compared {blocks} configuration block(s) with the entry point {entry_points}")

bound = re.search(r"ovos-plugin-manager\S*<([\d.]+)", " ".join(project["dependencies"])).group(1)
same("upper bound of ovos-plugin-manager", re.search(r"`ovos-plugin-manager` below ([\d.]*\d)", readme).group(1), bound)

audio = text("docs/audio-files.md")
if spec:
    size, width, channels, rate = (int(base[k]) for k in ("chunk_size", "sample_width", "sample_channels",
                                                          "sample_rate"))
    same("chunk bytes", re.search(r"chunks of (\d+) bytes", audio).group(1), str(size))
    same("chunk seconds", re.search(r"one chunk is ([\d.]+) seconds", audio).group(1),
         str(size // (width * channels) / rate))
    same("sample rate", set(re.findall(r"(\d+) Hz", audio + readme)) - {""}, {str(rate)})
message = re.search(r"the plugin logs `([^`]+)`", audio).group(1)
same("log message is in the code", message in text("ovos_microphone_plugin_files/__init__.py"), True)

python = text("docs/python.md")
documented = dict(re.findall(r"^\| `(\w+)\(([^)]*)\)", python, re.M))
same("documented methods and parameters", documented, methods)
for code in re.findall(r"```python\n(.*?)```", python, re.S):
    compile(code, "docs/python.md", "exec")
    for name in re.findall(r"\bmic\.(\w+)", code):
        same(f"mic.{name} exists", name in methods or name in fields or name in base_methods, True)
    for name in re.findall(r"from ovos_microphone_plugin_files import (\w+)", code):
        same("imported class", name, "FilesMicrophone")
print(f"compared {len(documented)} methods and the Python example (compiled, not run)")

for error in errors:
    print("DIFFERENCE", error)
print(f"differences: {len(errors)}")
sys.exit(1 if errors else 0)
