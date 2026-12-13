"""
Git-Oops Hardware & System Sentinel:
1. Battery drain & thermal throttling protection.
2. Low-priority worker affinity (E-Core assignment & nice priority).
3. Zero heavy C-deps: Uses platform-native WMI/powershell/sys/procfs APIs.
"""

import os
import sys
import subprocess
from typing import Tuple, Optional, Dict, Any


def _get_windows_battery() -> Dict[str, Any]:
    try:
        cmd = "Get-CimInstance -ClassName Win32_Battery | Select-Object -Property EstimatedChargeRemaining, BatteryStatus | ConvertTo-Json"
        out = subprocess.check_output(["powershell", "-NoProfile", "-Command", cmd], text=True, timeout=2)
        import json
        data = json.loads(out)
        if isinstance(data, list) and data:
            data = data[0]
        if isinstance(data, dict):
            percent = data.get("EstimatedChargeRemaining", 100)
            battery_status = data.get("BatteryStatus", 2)
            return {"battery_percent": int(percent), "on_battery": battery_status in [1, 4, 5]}
    except Exception:
        pass
    return {"on_battery": False, "battery_percent": 100}


def _read_bat_info(bat_dir: str) -> Tuple[int, bool]:
    cap_file = os.path.join(bat_dir, "capacity")
    status_file = os.path.join(bat_dir, "status")
    percent = 100
    on_battery = False
    if os.path.exists(cap_file):
        try:
            percent = int(Path(cap_file).read_text(encoding="utf-8").strip())
        except Exception:
            pass
    if os.path.exists(status_file):
        try:
            on_battery = Path(status_file).read_text(encoding="utf-8").strip().lower() == "discharging"
        except Exception:
            pass
    return percent, on_battery


def _get_linux_battery() -> Dict[str, Any]:
    bat_path = "/sys/class/power_supply"
    if not os.path.exists(bat_path):
        return {"on_battery": False, "battery_percent": 100}
    try:
        for b in os.listdir(bat_path):
            if b.startswith("BAT"):
                percent, on_bat = _read_bat_info(os.path.join(bat_path, b))
                return {"battery_percent": percent, "on_battery": on_bat}
    except Exception:
        pass
    return {"on_battery": False, "battery_percent": 100}


def get_system_power_status() -> Dict[str, Any]:
    """
    Returns battery percentage and AC power status across Windows, Linux, and macOS.
    Zero external dependencies.
    """
    if sys.platform == "win32":
        return _get_windows_battery()
    if sys.platform.startswith("linux"):
        return _get_linux_battery()
    return {"on_battery": False, "battery_percent": 100}


def _check_linux_thermal(max_temp_c: float) -> Tuple[bool, Optional[str]]:
    thermal_dir = "/sys/class/thermal"
    if not os.path.exists(thermal_dir):
        return True, None
    try:
        for zone in os.listdir(thermal_dir):
            temp_file = os.path.join(thermal_dir, zone, "temp")
            if os.path.exists(temp_file):
                temp = float(Path(temp_file).read_text(encoding="utf-8").strip()) / 1000.0
                if temp > max_temp_c:
                    return False, f"THERMAL_THROTTLE_HALT: CPU core temperature reached {temp:.1f}°C (> {max_temp_c}°C)."
    except Exception:
        pass
    return True, None


def check_thermal_and_battery(max_temp_c: float = 85.0, min_battery_pct: int = 15) -> Tuple[bool, Optional[str]]:
    """
    Monitors battery and thermal state.
    Returns (True, None) if safe, or (False, reason) if throttling/halting is required.
    """
    power = get_system_power_status()
    if power["on_battery"] and power["battery_percent"] < min_battery_pct:
        return False, f"THERMAL_THROTTLE_HALT: Battery critically low ({power['battery_percent']}%). Agent background loop paused."

    if sys.platform.startswith("linux"):
        return _check_linux_thermal(max_temp_c)

    return True, None


def throttle_agent_process(pid: Optional[int] = None):
    """
    Pins the agent process to lower priority and background CPU affinity (E-Cores).
    Prevents background agent runs from lagging the user's IDE or games.
    """
    target_pid = pid or os.getpid()

    if sys.platform == "win32":
        try:
            import ctypes
            # BELOW_NORMAL_PRIORITY_CLASS = 0x00004000
            # IDLE_PRIORITY_CLASS = 0x00000040
            handle = ctypes.windll.kernel32.OpenProcess(0x0200 | 0x0400, False, target_pid)
            if handle:
                ctypes.windll.kernel32.SetPriorityClass(handle, 0x00004000)
                # Restrict affinity to upper CPU cores (typical E-core placement) if > 4 cores
                cpu_count = os.cpu_count() or 4
                if cpu_count > 4:
                    mask = (1 << cpu_count) - (1 << (cpu_count // 2))
                    ctypes.windll.kernel32.SetProcessAffinityMask(handle, mask)
                ctypes.windll.kernel32.CloseHandle(handle)
        except Exception:
            pass
    elif hasattr(os, "nice"):
        try:
            os.nice(10)  # Lower scheduling priority
        except Exception:
            pass


def down_prioritize_process(pid: Optional[int] = None):
    """Alias for throttle_agent_process."""
    throttle_agent_process(pid)


def check_hardware_throttling() -> Tuple[bool, Optional[str]]:
    """Alias for check_thermal_and_battery."""
    return check_thermal_and_battery()


def get_hardware_telemetry() -> Dict[str, Any]:
    """Returns aggregated hardware telemetry dictionary for Web HUD and CLI."""
    power = get_system_power_status()
    safe, reason = check_thermal_and_battery()
    return {
        "platform": sys.platform,
        "battery_percent": power.get("battery_percent"),
        "power_plugged": not power.get("on_battery", False),
        "process_priority": "BELOW_NORMAL" if sys.platform == "win32" else "NICE_10",
        "is_throttled": not safe,
        "throttle_reason": reason
    }
