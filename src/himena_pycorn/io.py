from __future__ import annotations
from pathlib import Path
import zipfile

from himena import WidgetDataModel
from himena.plugins import register_reader_plugin
import pycorn
from himena_pycorn import _objects

@register_reader_plugin
def read_zip(path: Path):
    path = Path(path)
    if path.suffix == ".zip":
        f = pycorn.pc_uni6(path)
        f.load()
        f.xml_parse()
        f.clean_up()
        objs: list[_objects.UnicornData] = []
        for data in f.values():
            if obj := _objects.UnicornData.parse_dict(data):
                objs.append(obj)
        return WidgetDataModel(
            value=objs,
            type="UNICORN",
        )
    raise NotImplementedError(f"Unsupported file type: {path.suffix}")

@read_zip.define_matcher
def _(path: Path):
    if path.suffix == ".zip":
        try:
            with zipfile.ZipFile(path, 'r') as zf:
                if "Chrom.1.Xml" in zf.namelist():
                    return "UNICORN"
        except:
            pass
    return None
