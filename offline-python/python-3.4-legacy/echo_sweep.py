"""Python 3.4 compatible, one-reflector GPS L1 carrier experiment."""
from __future__ import print_function
import csv
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


def main():
    wavelength = 299792458.0 / 1575420000.0
    height = 1.2
    elevation = np.linspace(5, 85, 321)
    phase = np.pi - 4 * np.pi * height * np.sin(np.deg2rad(elevation)) / wavelength
    root = Path(__file__).resolve().parent
    with (root / "echo-sweep.csv").open("w", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["ground_rejection_dB", "elevation_deg", "range_error_mm"])
        for rejection in (0, 6, 12):
            voltage = 0.35 * 10 ** (-rejection / 20.0)
            error = 1000 * wavelength * np.angle(1 + voltage * np.exp(1j * phase)) / (2 * np.pi)
            bound = 1000 * wavelength * np.arcsin(voltage) / (2 * np.pi)
            assert max(abs(error)) <= bound + 1e-10
            writer.writerows((rejection, el, value) for el, value in zip(elevation, error))
            plt.plot(elevation, error, label="{} dB".format(rejection))
            print("{} dB: RMS {:.4f} mm".format(rejection, np.sqrt(np.mean(error ** 2))))
    plt.xlabel("Satellite elevation (degrees)")
    plt.ylabel("Single-channel carrier range error (mm)")
    plt.title("GPS L1 over a level reflector, antenna height 1.2 m")
    plt.legend()
    plt.tight_layout()
    plt.savefig(str(root / "echo-sweep.png"))
    plt.close()


if __name__ == "__main__":
    main()
