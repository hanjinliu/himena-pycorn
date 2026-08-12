from himena.types import WidgetDataModel, Parametric
from himena.plugins import register_function, configure_gui
import numpy as np
from himena_pycorn import _objects


@register_function(
    menus=["tools/unicorn"],
    types=["UNICORN"],
    title="Re-zero",
    keybindings=["Ctrl+0"],
)
def rezero(model: WidgetDataModel) -> Parametric:
    """Subtract baseline from UV traces at a given volume (mL)."""

    @configure_gui(vol={"label": "Volume (mL)"})
    def _run(vol: float = 1.0):
        out = []
        for obj in model.value:
            if isinstance(obj, _objects.UnicornData):
                if isinstance(obj, _objects.TraceData) and obj.name.startswith("UV "):
                    ivol = np.argmin(np.abs(obj.volume - vol))
                    obj_new = obj.with_ydata(obj.ydata - obj.ydata[ivol])
                else:
                    obj_new = obj
                out.append(obj_new)
        return WidgetDataModel(
            value=out,
            type=model.type,
            update_inplace=True,
        )

    return _run
