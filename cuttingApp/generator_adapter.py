"""
generator_adapter.py

Bridge between the app (main.py) and the G-code generator scripts.

The generator scripts keep their settings in ALL_CAPS module-level
variables, and their generate_gcode() function reads those directly and
returns (gcode, stats).

For every job, this adapter:
  1. Reloads the generator script, so nothing left over from a previous
     job leaks into the next one.
  2. Overwrites the variables passed in from the app.
  3. Calls the script's generate_gcode() and saves the G-code to disk.
  4. Returns the stats dict so the app can show it in the log.
"""

import importlib
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

# Script file names, without the ".py"
CIRCLE_SCRIPT = "circleGen8_1"
RECT_SCRIPT = "rectGen1_1"


def generate_gcode_circles(values: dict, output_path: str) -> dict:
    """
    Generate a G-code file for circles.

    values: dict mapping script variable name -> new value
    output_path: full path to the .gcode file to write

    Returns the script's `stats` dict.
    """
    return _generate(CIRCLE_SCRIPT, values, output_path)


def generate_gcode_rects(values: dict, output_path: str) -> dict:
    """
    Generate a G-code file for rectangles.

    Same arguments and return value as generate_gcode_circles().
    """
    return _generate(RECT_SCRIPT, values, output_path)


def _generate(script_name: str, values: dict, output_path: str) -> dict:
    # Imported here rather than at the top of the file, so a missing or
    # broken script only affects its own shape, not the whole app.
    generator = importlib.import_module(script_name)
    importlib.reload(generator)  # always start from the script's defaults

    for name, value in values.items():
        if not hasattr(generator, name):
            raise ValueError(
                f"'{name}' is not a variable in {script_name}. Check the "
                f"spelling in the app configuration against the ALL_CAPS "
                f"variable names in that script."
            )
        setattr(generator, name, value)

    gcode, stats = generator.generate_gcode()

    with open(output_path, "w") as f:
        f.write(gcode)

    return stats