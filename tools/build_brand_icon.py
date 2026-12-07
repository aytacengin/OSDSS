"""Render the original OSDSS vector as PNG and a multi-resolution Windows ICO."""
from pathlib import Path
import os
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
from PySide6.QtCore import Qt
from PySide6.QtGui import QImage, QPainter
from PySide6.QtSvg import QSvgRenderer
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
def main():
    folder = ROOT / "assets/branding"
    renderer = QSvgRenderer(str(folder / "osdss.svg"))
    if not renderer.isValid():
        raise RuntimeError("Invalid OSDSS vector")
    image = QImage(1024, 1024, QImage.Format.Format_ARGB32)
    image.fill(Qt.GlobalColor.transparent)
    painter = QPainter(image)
    renderer.render(painter)
    painter.end()
    if not image.save(str(folder / "osdss.png")):
        raise RuntimeError("Cannot save OSDSS icon")
    with Image.open(folder / "osdss.png") as rendered:
        rendered.save(folder / "osdss.ico", sizes=[(n,n) for n in (16,20,24,32,40,48,64,128,256)])

if __name__ == "__main__":
    main()
