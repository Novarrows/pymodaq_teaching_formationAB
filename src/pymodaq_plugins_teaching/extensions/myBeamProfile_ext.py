"""Template of a Dashboard extension.

An extension is a ``CustomExt``: a small application living inside the Dashboard. Everything related to the
instruments (the experiment, i.e. the list of actuators and detectors, and its state) is handled by the Dashboard,
the extension only uses it through its ``dashboard`` argument:

* ``self.modules_manager``: a ModulesManager created for this extension, giving access to the actuators and
  detectors of the Dashboard's experiment (never create control modules yourself)
* ``self.experiment_manager`` and ``self.state_manager``: the Dashboard's managers, never create your own

The only difference with the extensions of the PyMoDAQ core is the presence of the ``EXTENSION_NAME`` and
``CLASS_NAME`` variables below, needed by the Dashboard to recognize your extension (plus the
``pymodaq.extensions`` entry point in pyproject.toml).
"""
from pymodaq_data import DataToExport
from qtpy import QtWidgets, QtCore
import numpy as np
from pymodaq_data import DataCalculated, DataDim, Axis
from pymodaq_gui import utils as gutils
from pymodaq_utils.config import GlobalConfig
from pymodaq_utils.logger import set_logger, get_module_name
from pymodaq_gui.utils.widgets import lcd
from pymodaq.utils.custom_ext import CustomExt
from pymodaq_gui.plotting.data_viewers import Viewer2D
from pymodaq_plugins_teaching.hardware.beam import gaussian_beam_image, beam_properties

logger = set_logger(get_module_name(__file__))

# all the configurations (PyMoDAQ's packages and the one of your plugin package) are read from GlobalConfig, for
# instance: config('gui', 'style', 'theme')
config = GlobalConfig()

EXTENSION_NAME = 'myBeamProfile'  # the name that will be displayed in the extension list in the
# dashboard
CLASS_NAME = 'myBeamProfileExtension'  # this should be the name of your class defined below


# method at the end of the script
class myBeamProfileExtension(CustomExt):

    # todo: if you wish to create custom Parameter and corresponding widgets. These will be
    # automatically added as children of self.settings. Morevover, the self.settings_tree will
    # render the widgets in a Qtree. If you wish to see it in your app, add is into a Dock
    child_param_beams = [{'title':'Bruit', 'name':'noise', 'type':'float', 'value':100},
                         {'title':'Largeur', 'name':'width', 'type':'float', 'value':100},
                         {'title':'Hauteur', 'name':'height', 'type':'float','value':25},
                         {'title':'Angle', 'name':'angle', 'type':'int','value':0},
                         {'title':'Franges', 'name':'fringes', 'type':'bool', 'value':False},
                         {'title': 'Gaussian-ness', 'name': 'index_n', 'type': 'int', 'value': 1}]
    my_param_beams = {'type':'group', 'name':'beam', 'children':child_param_beams}

    child_param_timer = [{'title':'Période', 'name':'interval','type':'int', 'value':500, 'suffix':'ms'}]
    my_params_timer = {'type':'group', 'name':'timer', 'children':child_param_timer}

    params = [my_param_beams,my_params_timer]

    def __init__(self, parent: gutils.DockArea, dashboard):
        # also creates self.modules_manager for this extension, and the extension's own toolbar (named after the
        # class). Like the PyMoDAQ extensions (scan, sequencer...), no break is added before it
        super().__init__(parent, dashboard, add_toolbar_break=False)

        self.timer = QtCore.QTimer()
        self.timer.setInterval(self.settings.child('timer','interval').value())
        self.timer.setSingleShot(False)
        self.timer.timeout.connect(self.get_data)

        self.setup_ui()  # calls, in this order: setup_docks_and_widgets, setup_menus_and_toolbars,
        # setup_actions, connect_things and do_things_after_ui_setup

    def setup_docks_and_widgets(self):
        """Method to be subclassed to setup the docks layout

        Examples
        --------
        z>>>self.docks['ADock'] = gutils.Dock('ADock name')
        z>>>self.dockarea.addDock(self.docks['ADock'])
        z>>>self.docks['AnotherDock'] = gutils.Dock('AnotherDock name')
        z>>>self.dockarea.addDock(self.docks['AnotherDock'''], 'bottom', self.docks['ADock'])

        See Also
        --------
        pyqtgraph.dockarea.Dock
        """
        self.docks['settings'] = gutils.Dock('Settings')
        self.dockarea.addDock(self.docks['settings'])
        self.docks['settings'].addWidget(self.settings_tree)

        self.docks['CameraData'] = gutils.Dock('CameraData')
        self.dockarea.addDock(self.docks['CameraData'], 'right')
        widget_cam2D = QtWidgets.QWidget()
        self.my_viewer2D = Viewer2D(widget_cam2D)
            # ça marche en théorie sans affection à self
            # mais affectation dans une variable nécassaire pour stabilité long terme
            # on s'en servira pas dy my_viewer mais au moins il sera pas supprimé par
            # le garbage collector
        self.docks['CameraData'].addWidget(widget_cam2D)


        self.docks['BeamProperties'] = gutils.Dock('BeamProperties')
        self.dockarea.addDock(self.docks['BeamProperties'], 'bottom', self.docks['settings'])
        lcd_display = QtWidgets.QWidget()
        self.my_lcd = lcd.LCD(lcd_display, Nvals=5, digits=5, show_graph=True,
                              labels=['x', 'y', 'Dmaj','Dmin','Phi'])
        self.docks['BeamProperties'].addWidget(lcd_display)

    def setup_menus_and_toolbars(self, menubar: QtWidgets.QMenuBar = None):
        """Non mandatory method to be subclassed in order to create menus and toolbars

        Examples
        --------
        z>>>file_menu = self.add_menu('file', 'File', parent_menu=menubar)

        See Also
        --------
        pymodaq.utils.managers.action_manager.ActionManager
        """
        # adds a second toolbar, the Dashboard one: show/hide the Dashboard, load an experiment and a state
        self.create_dashboard_toolbar(add_break=False)
        self.add_menu('profiling_menu', 'Profiling', parent_menu=menubar)  # here

    def setup_actions(self):
        """Method where to create actions to be subclassed

        Examples
        --------
        z>>> self.add_action('grab', 'Grab', 'camera', "Grab from camera", checkable=True)

        See Also
        --------
        ActionManager.add_action
        """
        # todo: replace this example action by yours
        self.add_action('list_modules', 'List modules', 'add_circle',
                        tip='Show the actuators and detectors of the current experiment')
        self.add_action('do_something', 'faire un truc', icon_name='handyman', tip='prototype action', toolbar=self.toolbar)
        self.add_action('snap', 'analyse profil', icon_name='camera', tip='lance l\'analyse, snap data 2D',
                        toolbar=self.toolbar)
        self.add_action('toggle_properties', 'Toggle Properties',
                        icon_name='blur_circular', icon_color=self.get_theme().red,
                        icon_checked_color=self.get_theme().green,
                        tip='toggle properties',
                        checkable=True, checked=True)
        self.add_action('acq_live', 'Acq Live',
                        icon_name='repeat',
                        tip="Lancement acq live",
                        toolbar=self.toolbar,
                        checkable=True)

    def connect_things(self):
        """Connect actions and/or other widgets signal to methods"""
        # todo: replace this example by your connections
        self.connect_action('do_something', lambda: self.update_status('Hello'))
        #self.connect_action('snap', self.get_data)
        self.connect_action('snap', self.get_data_real)
        self.connect_action('acq_live', self.start_stop_timer)

    def start_stop_timer(self):
        if self.is_action_checked('acq_live'):
            self.timer.start()
        else:
            self.timer.stop()

    def get_data(self):
        self.update_status('acquisition données')
        # On simule l'acq de données
        val_x = 50
        val_y = 50
        val_angle = self.settings['beam','angle']
        val_dmaj = self.settings.child('beam','width').value()
        val_dmin = self.settings.child('beam','height').value()
        val_noise = self.settings['beam','noise']
        data_array = gaussian_beam_image(noise = val_noise,
                                         size = (val_dmaj,val_dmin),
                                         angle = val_angle)
        dwa = DataCalculated(name="DataLaser",
                             dim=DataDim.Data2D,
                             data=[data_array],
                             labels=['x','y'])
        self.my_viewer2D.show_data(dwa)

        if self.is_action_checked('toggle_properties'):
            beam_params = beam_properties(data_array)
            data_to_list = [np.atleast_1d(val) for val in beam_params]
            data_to_list[4] = data_to_list[4]*180/np.pi
            self.my_lcd.setvalues(data_to_list)
        pass

    def get_data_real(self):
        """Example: use the modules_manager to access the instruments of the Dashboard's experiment"""
        self.update_status(f'Actuators: {self.modules_manager.actuators_name}, '
                           f'detectors: {self.modules_manager.detectors_name}')
        self.modules_manager.selected_detectors_name = ['Camera']
        self.modules_manager.grab_data_with_callback(do_connect_modules=True,callback=self.data_analysis)

    def data_analysis(self, dte:DataToExport):
        dwa = dte[0]
        self.my_viewer2D.show_data(dwa)

        if self.is_action_checked('toggle_properties'):
            beam_params = beam_properties(dwa[0])
            data_to_list = [np.atleast_1d(val) for val in beam_params]
            data_to_list[4] = data_to_list[4]*180/np.pi
            self.my_lcd.setvalues(data_to_list)

    def do_things_after_experiment_set(self, experiment_name: str, show_dashboard: bool = None):
        """Called each time an experiment (the list of instruments) has been set in the Dashboard

        The base class updates self.modules_manager with the new instruments.
        """
        super().do_things_after_experiment_set(experiment_name, show_dashboard)
        # todo: update your widgets with the new instruments if needed

    def value_changed(self, param):
        """ Actions to perform when one of the param's value in self.settings is changed from the
        user interface

        For instance:
        if param.name() == 'do_something':
            if param.value():
                print('Do something')
                self.settings.child('main_settings', 'something_done').setValue(False)

        Parameters
        ----------
        param: (Parameter) the parameter whose value just changed
        """
        camera = self.modules_manager.get_mod_from_name('Camera')
        # print("1-",camera)
        # print("2-",camera.settings)
        # print("3-", camera.settings_name)
        # print("4-", camera.settings_tree)
        # print("5-", camera.settings.children())
        # print("6-", camera.settings.child('detector_settings').children())

        if param.name() == 'interval':
            self.timer.setInterval(param.value())
        #pass
        if param.name() == 'noise':
            camera.settings.child('detector_settings','power_noise').setValue(param.value())
        if param.name() == 'width':
            camera.settings.child('detector_settings','size_x').setValue(param.value())
        if param.name() == 'height':
            camera.settings.child('detector_settings','size_y').setValue(param.value())
        if param.name() == 'angle':
            camera.settings.child('detector_settings','angle').setValue(param.value())
        if param.name() == 'index_n':
            camera.settings.child('detector_settings','index_n').setValue(param.value())


    def _quit_fun(self) -> bool:
        """Called when the extension is closed. Return True to let it quit, False to refuse (for instance while
        running). The base class returns None, which would prevent the extension from closing.
        """
        return True


def main():
    """Run the extension on its own: loads a Dashboard (hidden), then the extension

    The Dashboard command line options apply, for instance ``-x EXPERIMENT_NAME -s STATE_NAME``
    """
    import sys
    from pymodaq_gui.qt_utils import mkQApp
    from pymodaq.dashboard import load_dashboard_with_arguments
    from pymodaq.utils.gui_utils.loader_utils import create_extension

    app = mkQApp('Custom Ext')

    win, dashboard, _ = load_dashboard_with_arguments(show_dashboard=False,
                                                      load_extension=False,
                                                      )
    win.mainwindow.setVisible(False)

    win_ext, ext = create_extension(dashboard, myBeamProfileExtension, show_extension=True)
    sys.exit(app.exec())


if __name__ == '__main__':
    main()
