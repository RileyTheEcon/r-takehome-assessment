# -*- coding: utf-8 -*-
"""
Created on Mon Aug  3 19:36:53 2026

@author: RC

   This is an abbreviated version of a library I have been working on.
The library is still in the middle of an overhaul to get it in-line with 
CONDA-FORGE/PIP standards, so instead of trying to point `uv` at a moving 
target, I made this to copy any of the bits I plan on using here.
"""





# ================================ LIBRARIES ================================ #

# import os
# import json
# import time
from pathlib import Path

# import numpy  as np
import pandas as pd
# import matplotlib.pyplot as plt

# =========================================================================== #





# ================================ CLASS-OBJ ================================ #
class logger :
    def __init__ (
            self,
            writeTo = 'log/',
            newFile = False,
            ) :
        # Import library
        import logging

        # Make logging dir if it doesn't already exist
        Path(writeTo).mkdir(parents=True,exist_ok=True)

        # Append to today's file unless a fresh one is requested; if no file
        # exists yet for today, both modes create it
        filePath = f'{writeTo}{pd.Timestamp("today"):%Y-%m-%d}.txt'
        fileMode = 'w' if newFile else 'a'

        # Establish basic log config regular memory dumps
        # `force=True` re-applies this config on every init, so re-instantiating
        # `logger` mid-session (e.g. with newFile=True) actually takes effect
        # instead of being a silent no-op against the first init's handlers
        logging.basicConfig(
            level=logging.INFO,
            format="%(message)s",
            handlers=[
                logging.FileHandler(filePath, mode=fileMode),
                logging.StreamHandler()  # also prints to console
            ],
            force=True,
        )

        # Create logging object
        self.log = logging.getLogger()
        
    #   end __init__
    #
    def print(self, *args, sep=' '):
        # Print text to user, save to log, dump memory
        message = sep.join(str(a) for a in args)
        self.log.info(
            f'[{pd.Timestamp("today"):%Y-%m-%d %H:%M:%S}] ' + message
        )
    #   end print
    #
#   end logger
####
# =========================================================================== #





# ================================ FUNCTIONS ================================ #


def main () :
    #   Initialize console log
    pass

#   end 
# =========================================================================== #





# =================================== MAIN ================================== #
if __name__ == "__main__" :
    main()
    
#   endif
# =========================================================================== #







