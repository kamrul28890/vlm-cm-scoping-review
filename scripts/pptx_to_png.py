# -*- coding: utf-8 -*-
"""Export slide 1 of a .pptx to PNG at a chosen width, via PowerPoint COM.

PowerPoint is the renderer that will actually be used to edit the figure, so
exporting through it guarantees the PNG matches what the author sees - a
matplotlib twin of the layout would drift the moment either side is touched.

Usage: python scripts/pptx_to_png.py <in.pptx> <out.png> [dpi]
"""
import os
import sys


def export(pptx_path, png_path, dpi=300):
    import win32com.client

    pptx_path = os.path.abspath(pptx_path)
    png_path = os.path.abspath(png_path)
    if not os.path.exists(pptx_path):
        raise SystemExit(f"no such file: {pptx_path}")

    from pptx import Presentation
    prs = Presentation(pptx_path)
    w_in = prs.slide_width / 914400
    h_in = prs.slide_height / 914400
    px_w, px_h = int(round(w_in * dpi)), int(round(h_in * dpi))

    app = win32com.client.Dispatch("PowerPoint.Application")
    deck = None
    try:
        # WithWindow=False keeps the app headless; ReadOnly avoids lock files.
        deck = app.Presentations.Open(pptx_path, ReadOnly=True, WithWindow=False)
        deck.Slides(1).Export(png_path, "PNG", px_w, px_h)
    finally:
        if deck is not None:
            deck.Close()
        app.Quit()

    if not os.path.exists(png_path):
        raise SystemExit("PowerPoint returned without writing the PNG")
    print(f"{png_path}  {px_w}x{px_h}px  ({w_in:.2f}x{h_in:.2f} in @ {dpi} dpi)")


if __name__ == "__main__":
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    export(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 300)
