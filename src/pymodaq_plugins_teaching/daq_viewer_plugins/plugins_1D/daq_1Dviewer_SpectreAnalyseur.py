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
        data_raw = self.controller.grab_spectrum()
        my_axis = Axis('Longueur onde', units='nm', data=self.controller.get_wavelength_axis(), index=0)
        data_plugin = DataFromPlugins(name='Spectre_full', data=[data_raw], labels=['Spectre'], axes=[my_axis])
        data_plugin2 = data_plugin.vsig[500:550]
        data_plugin2.name = 'Spectre_zoom'
        self.dte_signal.emit(DataToExport(name='all_spectre', data=[data_plugin, data_plugin2]))


if __name__ == '__main__':
    main(__file__)