from pymodaq_plugins_teaching.daq_viewer_plugins.plugins_0D.daq_0Dviewer_PhotodiodeMonochromator import DAQ_0DViewer_PhotodiodeMonochromator
from pymodaq_data.data import DataToExport, Axis
from pymodaq.utils.data import DataFromPlugins
from pymodaq.control_modules.viewer_utility_classes import main
from pymodaq_plugins_teaching.hardware.spectrometer import Spectrometer

class DAQ_1DViewer_SpectreAnalyseur(DAQ_0DViewer_PhotodiodeMonochromator):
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
        # synchrone version (blocking function)
        data_raw = self.controller._get_data_1D()
        my_axis = Axis('myaxis', units='nm', data=self.controller.get_wavelength_axis(), index=0)
        data_plugin = DataFromPlugins(name='raw_diode_spectra', data=[data_raw], dim='Data1D', labels=['intensity'], axes=[my_axis])
        self.dte_signal.emit(DataToExport(name='diode_spectra', data=[data_plugin]))


if __name__ == '__main__':
    main(__file__)