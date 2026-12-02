import numpy as np

from pymodaq.extensions.data_mixer.model import DataMixerModel, np  # np will be used in method eval of the formula

from pymodaq_utils.math_utils import gauss1D, my_moment

from pymodaq_data.data import DataToExport, DataWithAxes
from pymodaq_gui.parameter import Parameter

from pymodaq.extensions.data_mixer.parser import (
    extract_data_names, split_formulae, replace_names_in_formula)
from pymodaq_plugins_teaching.hardware.beam import beam_properties
from pymodaq_data import DataCalculated, DataDim
from pymodaq_data.data import DataToExport
from scipy.signal import find_peaks



class DataMixerModelBeamProperty(DataMixerModel):
    params = [{'title':'Display xy', 'name':'display_xy','type':'bool','value':True},
              {'title': 'Display minmaj', 'name':'display_minmaj','type':'bool','value':True},
              {'title': 'Display phi', 'name': 'display_phi', 'type': 'bool', 'value': True}]

    def process_dte(self, dte: DataToExport):
        dte_processed = DataToExport('computed')
        dte_2D = dte.get_data_from_dim(DataDim.Data2D)
        if len(dte_2D)>0 :
        #if True:
            data_array = dte[0][0]
            #premier crochet on rentre dans le data with axis
            #deuxième crochet on récupère l'array dans le dwa
            x, y, d_major, d_minor, phi = beam_properties(data_array)

            dwa_xy = DataCalculated(data=[np.atleast_1d(x), np.atleast_1d(y)],
                                    labels=['x', 'y'],
                                    name='beam_center', units='m')
            dwa_majmin = DataCalculated(data=[np.atleast_1d(d_major), np.atleast_1d(d_minor)],
                                        labels=['d_major', 'd_minor'],
                                        name='beam_dim', units='m')
            dwa_phi = DataCalculated(data=[np.atleast_1d(phi*180/np.pi)],
                                     labels=['phi'],
                                     name='beam_angle', units='deg')
            if self.settings.child('display_xy').value() :
                dte_processed.append(dwa_xy)
            if self.settings.child('display_minmaj').value() :
                dte_processed.append(dwa_majmin)
            if self.settings.child('display_phi').value() :
                dte_processed.append(dwa_phi)
        return dte_processed
