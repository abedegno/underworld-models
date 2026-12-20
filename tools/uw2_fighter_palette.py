"""Unpack fighter voxels and build the local CR30 RGB-to-palette index table from a UW2 installation."""
import argparse
import gzip
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

from uwmodels.game import main_palette


def lookup(palette):
    # Skip transparency, transfer colours and reserved slots. Red varies fastest.
    blue, green, red = np.indices((32, 32, 32)).reshape(3, -1)
    rgb = np.column_stack((red, green, blue)) * 255 / 31
    indices = cKDTree(palette[1:249]).query(rgb)[1] + 1
    return indices.astype(np.uint8).tobytes()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("uw2", type=Path, help="UW2 folder containing DATA/PALS.DAT")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1] / "port/uw2/CR30"
    table = lookup(main_palette(args.uw2))
    for mesh in sorted(root.glob("*/0-smooth.glb")):
        voxels = mesh.with_name("motion.vox")
        data = gzip.decompress(mesh.with_name("motion.vox.gz").read_bytes())
        if not data.startswith(b"UWVX\x01"):
            raise ValueError(f"Invalid voxel data for {mesh.parent.name}")
        voxels.write_bytes(data)
        target = mesh.with_name("colours.lut")
        target.write_bytes(table)
        print(target)
