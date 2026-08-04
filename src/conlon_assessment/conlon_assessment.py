# -*- coding: utf-8 -*-
"""
Created on Mon Aug  3 19:25:58 2026

@author: RC

Target file for `uv run ...`. Manages report rendering and exporting.
"""





# ================================ LIBRARIES ================================ #

import sys
#import numpy  as np
#import pandas as pd
#import matplotlib.pyplot as plt
from pathlib import Path

import nbformat
from ipykernel.kernelspec import install as install_kernelspec
from nbclient import execute
from nbconvert import HTMLExporter

try:
    from . import RileysLibrary as rc   # run as `uv run ...`
except ImportError:
    import RileysLibrary as rc          # run as singleton (in IDE)
#

ROOT            = Path(__file__).resolve().parent
PROJECT_TOP     = Path(__file__).resolve().parents[2]
NOTEBOOK_PATH   = ROOT / "report.ipynb"
HTML_PATH       = PROJECT_TOP / "report.html"
KERNEL_NAME     = "assessment-kernel"

# =========================================================================== #





# ================================ FUNCTIONS ================================ #
def _ensure_kernel_registered() -> None:
    """ Idempotent: registers a kernelspec for this venv's own interpreter.
    """
    install_kernelspec(
        prefix=sys.prefix, 
        kernel_name=KERNEL_NAME, 
        display_name=KERNEL_NAME
        )
####
def render_report() -> None:
    """ Execute report.ipynb and export the result as report.html to top-level
        dir.
    """
    _ensure_kernel_registered()
    nb = nbformat.read(NOTEBOOK_PATH, as_version=4)
    executed_nb = execute(nb, cwd=str(ROOT), kernel_name=KERNEL_NAME, timeout=600)

    html_exporter = HTMLExporter(template_name="lab")
    body, _ = html_exporter.from_notebook_node(executed_nb)
    HTML_PATH.write_text(body, encoding="utf-8")
####
def main () :
    #   Initialize console log
    sessionLog = rc.logger()
    sessionLog.print(__doc__)
    
    #   Deliver the package
    render_report()
    
#   end 
# =========================================================================== #





# =================================== MAIN ================================== #
if __name__ == "__main__" :
    main()
    
#   endif
# =========================================================================== #




