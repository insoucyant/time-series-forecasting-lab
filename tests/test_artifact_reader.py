"""Tests for experiment artifact retrieval."""
# Imports
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest 

from ts_forecasting_lab.evaluation.runner import (
    EvaluationResults,
)

from ts_forecasting_lab.tracking.artifact_reader import (
    ExperimentArtifacts,
    load_experiment_artifacts,
)





#***********************************************************
""" Category A: Successful Retrieval """
""" Does the reader return the expected objects and data? """
#***********************************************************



#***********************************************************
""" Category B: Filesystem and identifier validation """
""" Does the reader reject missing files and invalid locations? """
#***********************************************************



#***********************************************************
""" Category C: Data Integrity """
""" Does the reader detect inconsistent or malformed stored information? """
#***********************************************************


#***********************************************************
""" Category D: Round-trip Integration """
""" Can we write an experiment and reconstruct it correctly? """
#***********************************************************