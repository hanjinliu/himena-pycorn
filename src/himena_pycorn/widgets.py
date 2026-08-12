from qtpy import QtWidgets as QtW, QtCore
from superqt import QToggleSwitch
from cmap import Color
import matplotlib.pyplot as plt
from matplotlib.ticker import AutoMinorLocator
from himena import WidgetDataModel
from himena.plugins import validate_protocol, register_widget_class
from himena_builtins.qt.plot._canvas import QMatplotlibCanvasBase
from himena_pycorn import _objects as _o


class QUnicornDataWidget(QtW.QWidget):
    def __init__(self):
        super().__init__()
        hlayout = QtW.QHBoxLayout(self)

        self._switches = QtW.QListWidget()
        self._switches.setMinimumWidth(150)
        self._canvas = QMatplotlibCanvasBase()
        self._logs = QtW.QTableWidget()
        self._logs.setEditTriggers(QtW.QAbstractItemView.EditTrigger.NoEditTriggers)
        self._logs.setColumnCount(2)
        self._logs.setHorizontalHeaderLabels(["Volume", "Log"])
        self._logs.horizontalHeader().setStretchLastSection(True)
        self._logs.horizontalHeader().setFixedHeight(20)
        self._logs.verticalHeader().setVisible(False)
        self._logs.verticalHeader().setDefaultSectionSize(20)
        self._objects: list[_o.UnicornData] = []

        widget_right = QtW.QSplitter(QtCore.Qt.Orientation.Vertical)
        widget_right.addWidget(self._canvas)
        widget_right.addWidget(self._logs)

        hlayout.addWidget(self._switches)
        hlayout.addWidget(widget_right)

        backend_old = plt.get_backend()
        plt.switch_backend("qt5agg")
        try:
            fig, axes = plt.subplots()
            self._canvas._init_canvas(fig)
        finally:
            plt.switch_backend(backend_old)

    @validate_protocol
    def update_model(self, model: WidgetDataModel):
        self._objects = [v for v in model.value if isinstance(v, _o.UnicornData)]
        ax = self._canvas.figure.axes[0]
        ax.cla()
        self._switches.clear()
        ax.set_xlabel("Volume (mL)")
        ax.grid(True, alpha=0.5)
        ax.xaxis.set_minor_locator(AutoMinorLocator())
        ax.yaxis.set_minor_locator(AutoMinorLocator())
        ydata_max = 1.0
        for obj in self._objects:
            item = QtW.QListWidgetItem()
            switch = QToggleSwitch()
            switch.setObjectName("switch")
            switch.setText(obj.name)
            checked = obj.name.startswith("UV ") or obj.name in ("Cond", "Fractions")
            switch.setChecked(checked)

            artists = []
            if isinstance(obj, _o.TraceData):
                artists = ax.plot(obj.volume, obj.ydata, lw=1)
                ydata_max = max(ydata_max, obj.ydata.max())
                self._switches.addItem(item)
                self._switches.setItemWidget(item, switch)
                switch.setStyleSheet(
                    f"QToggleSwitch#switch {{ qproperty-onColor: {_to_hex_color(artists[0].get_color())}; }}"
                )
            elif isinstance(obj, _o.FractionData):
                for vol, frac in zip(obj.volume, obj.fraction):
                    vl = ax.axvline(
                        vol, ymin=0, ymax=0.05, color="red", alpha=0.5, lw=1
                    )
                    txt = ax.text(
                        vol,
                        0.02,
                        frac,
                        color="red",
                        alpha=0.5,
                        rotation=90,
                        fontsize=8,
                        transform=ax.get_xaxis_transform(),
                        ha="left",
                        va="bottom",
                        clip_on=True,
                    )
                    artists.extend([vl, txt])
                self._switches.addItem(item)
                self._switches.setItemWidget(item, switch)
                switch.setStyleSheet("QToggleSwitch#switch { qproperty-onColor: red; }")
            elif isinstance(obj, _o.LogData):
                self._logs.setRowCount(len(obj.volume))
                for i, (vol, log) in enumerate(zip(obj.volume, obj.log)):
                    self._logs.setItem(i, 0, QtW.QTableWidgetItem(str(vol)))
                    self._logs.setItem(i, 1, QtW.QTableWidgetItem(str(log)))

            if artists:
                cb = _make_switch_cb(artists, ax)
                switch.toggled.connect(cb)
                if not checked:
                    cb(False)

        eps = 0.03
        ax.set_ylim(-ydata_max * eps, ydata_max * (1 + eps))

    @validate_protocol
    def to_model(self) -> WidgetDataModel:
        return WidgetDataModel(
            value=self._objects.copy(),
            type="UNICORN",
        )

    @validate_protocol
    def size_hint(self):
        return 800, 600

    @validate_protocol
    def control_widget(self):
        return self._canvas.control_widget()

    @validate_protocol
    def widget_added_callback(self):
        self._canvas.figure.tight_layout()
        self._canvas.figure.canvas.draw()


def _make_switch_cb(artists, ax):
    def cb(state):
        for artist in artists:
            artist.set_visible(state)
        ax.figure.canvas.draw_idle()

    return cb


def _to_hex_color(color):
    c = Color(color)
    return c.hex


register_widget_class("UNICORN", QUnicornDataWidget)
