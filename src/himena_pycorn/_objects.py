from __future__ import annotations

from dataclasses import dataclass, field
import numpy as np
from numpy.typing import NDArray


class UnicornData:
    volume: NDArray[np.floating]
    name: str
    
    @staticmethod
    def parse_dict(data: dict) -> UnicornData | None:
        data_type = data.get("data_type", "Other")
        data_name = data.get("data_name", "")
        if data_name == "Run Log":
            return LogData.from_dict(data)
        elif data_name == "Fractions":
            return FractionData.from_dict(data)
        elif data_type in ("UV", "Conduction", "Pressure"):
            return TraceData.from_dict(data)
        return
    

@dataclass
class TraceData(UnicornData):
    volume: NDArray[np.floating]
    ydata: NDArray[np.floating]
    name: str = field(default="")
    unit: str = field(default="")
    
    @classmethod
    def from_dict(cls, data: dict) -> TraceData:
        ar = np.array(data["data"])
        return cls(
            volume=ar[:, 0],
            ydata=ar[:, 1],
            name=data.get("data_name", ""),
            unit=data.get("unit", ""),
        )
    
    def with_ydata(self, ydata: NDArray[np.floating]) -> TraceData:
        return TraceData(
            volume=self.volume,
            ydata=ydata,
            name=self.name,
            unit=self.unit,
        )

@dataclass
class LogData(UnicornData):
    volume: NDArray[np.floating]
    log: list[str]
    name: str = field(default="")
    
    @classmethod
    def from_dict(cls, data: dict) -> LogData:
        volume = []
        log = []
        for item in data.get("data", []):
            volume.append(item[0])
            log.append(item[1])
        return cls(
            volume=np.array(volume, dtype=np.float32),
            log=log,
            name=data.get("data_name", "")
        )

@dataclass
class FractionData(UnicornData):
    volume: NDArray[np.floating]
    fraction: list[str]
    name: str = field(default="")
    
    @classmethod
    def from_dict(cls, data: dict) -> FractionData:
        volume = []
        fraction = []
        for item in data.get("data", []):
            volume.append(item[0])
            fraction.append(item[1])
        return cls(
            volume=np.array(volume, dtype=np.float32),
            fraction=fraction,
            name=data.get("data_name", "")
        )
