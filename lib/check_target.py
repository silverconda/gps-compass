import platform
import struct
import sys
import sysconfig

valid = (
    sys.platform == "win32"
    and sys.implementation.name == "cpython"
    and sys.version_info[:2] == (3, 14)
    and struct.calcsize("P") == 8
    and sysconfig.get_platform().lower() == "win-amd64"
    and not sysconfig.get_config_var("Py_GIL_DISABLED")
)
if not valid:
    sys.exit("Please select the standard Windows x64 CPython 3.14 interpreter.")
print(platform.python_version(), sysconfig.get_platform(), sys.executable)
