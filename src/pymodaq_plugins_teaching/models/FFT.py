import numpy as np

from pymodaq.extensions.data_mixer.model import DataMixerModel  # np will be used in method eval of the formula

from pymodaq_data.data import DataToExport, DataWithAxes
from pymodaq.utils.data import DataFromPlugins, Axis
from pymodaq_gui.parameter import Parameter

from pymodaq.extensions.data_mixer.parser import (
    extract_data_names, split_formulae, replace_names_in_formula)

from pymodaq_data import DataCalculated, DataDim
from pymodaq_data.data import DataToExport


class DataMixerModel_FFT(DataMixerModel):
    def process_dte(self, dte: DataToExport):
        dte_processed = DataToExport('computed')
        data_array = dte[0][0]
        #premier crochet on rentre dans le data with axis
        #deuxième crochet on récupère l'array dans le dwa

        array_fft = np.fft.rfft(data_array)
        n = data_array.size
        timestep = 1
        data_axis = np.fft.rfftfreq(n, d=timestep)

        my_axis = Axis('FFT (energy), (1/ev)', data=data_axis, index=0)
        dwa = DataCalculated(data=[np.atleast_1d(array_fft)], labels=['FFT'], name='fft', axes=[my_axis])
        dte_processed.append(np.abs(dwa)) #abs ar signal fft complexe et on veut juste la norme
        return dte_processed
