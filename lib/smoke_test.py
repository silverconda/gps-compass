"""Run with the bundle's installed Python, on Windows."""
import os
from io import BytesIO

os.environ["QT_QPA_PLATFORM"] = "offscreen"

import matplotlib
matplotlib.use("Agg")
from matplotlib import pyplot as plt
import numpy as np
import pandas as pd
from PIL import Image
from scipy.sparse import csr_matrix
from scipy.sparse.linalg import spsolve
from PyQt5 import QtWidgets
from docx import Document
import pymupdf
import skrf

assert np.allclose(spsolve(csr_matrix([[2.0]]), [4.0]), [2.0])
assert pd.Series([1, 3]).mean() == 2
fig, ax = plt.subplots()
ax.plot([0, 1], [0, 1])
buf = BytesIO()
fig.savefig(buf, format="png")
buf.seek(0)
Image.open(buf).verify()
plt.close(fig)
assert skrf.Frequency(1, 2, 2, unit="ghz").npoints == 2
Document().save(BytesIO())
with pymupdf.open() as pdf:
    pdf.new_page()
    assert pdf.tobytes().startswith(b"%PDF")
app = QtWidgets.QApplication([])
assert QtWidgets.QLabel("L1").text() == "L1"
print("Passed numerical, plotting, image, RF, document, PDF and Qt checks.")
