import numpy as np
from pymodaq_data import DataCalculated

from pymodaq_utils.utils import ThreadCommand
from pymodaq_data.data import DataToExport, Axis
from pymodaq_gui.parameter import Parameter
import laserbeamsize as lbs
from pymodaq.control_modules.viewer_utility_classes import DAQ_Viewer_base, comon_parameters, main
from pymodaq.utils.data import DataFromPlugins
from pymodaq_plugins_mockexamples.daq_viewer_plugins.plugins_2D.daq_2Dviewer_BSCamera import DAQ_2DViewer_BSCamera

from pymodaq_plugins_teaching.hardware.beam import beam_properties
from qtpy.QtCore import QThread, QTimer, Slot, QRectF

class DAQ_2DViewer_BeamProfiler(DAQ_2DViewer_BSCamera):
    """ Instrument plugin class for a 2D viewer.
    
    This object inherits all functionalities to communicate with PyMoDAQ’s DAQ_Viewer module through inheritance via
    DAQ_Viewer_base. It makes a bridge between the DAQ_Viewer module and the Python wrapper of a particular instrument.    Attributes:
    -----------
    controller: object
        The particular object that allow the communication with the hardware, in general a python wrapper around the
         hardware library."""
    live_mode_available = False
    def grab_data(self, Naverage=1, **kwargs):
        """Start a grab from the detector

        Parameters
        ----------
        Naverage: int
            Number of hardware averaging (if hardware averaging is possible, self.hardware_averaging should be set to
            True in class preamble and you should code this implementation)
        kwargs: dict
            others optionals arguments
        """
        dte = self.average_data(Naverage)
        dwa = dte[0]
        data_array = dwa[0]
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
        dte.append(dwa_xy)
        dte.append(dwa_majmin)
        dte.append(dwa_phi)
        self.dte_signal.emit(dte)

if __name__ == '__main__':
    main(__file__)
