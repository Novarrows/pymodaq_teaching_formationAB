"""Template of a standalone application, for applications that need NO instruments.

If your application drives instruments (actuators, detectors), write a Dashboard extension (CustomExt, see the
extensions folder) instead: it relies on the Dashboard's stable mechanisms to handle instruments (experiment and
state managers, modules manager...).
"""
import numpy as np
from docutils.languages.en import labels
from numpy.ma.core import angle
from pymodaq_data import DataCalculated, DataDim, Axis
from pymodaq_gui.plotting.data_viewers import Viewer2D
from pymodaq_gui.utils.widgets import lcd
from qtpy import QtWidgets, QtCore
from pymodaq_plugins_teaching.hardware.beam import gaussian_beam_image, beam_properties
from pymodaq_gui import utils as gutils
from pymodaq_gui.utils.shared_ui import SharedUI
from pymodaq_gui.utils.widgets.window import make_window
from pymodaq_utils.config import GlobalConfig
from pymodaq_utils.logger import set_logger, get_module_name

logger = set_logger(get_module_name(__file__))

# all the configurations (PyMoDAQ's packages and the one of your plugin package) are read from GlobalConfig, for
# instance: config('gui', 'style', 'theme')
config = GlobalConfig()


class CustomApp_beam_app(gutils.CustomApp):

    # todo: if you wish to create custom Parameter and corresponding widgets. These will be
    # automatically added as children of self.settings. Morevover, the self.settings_tree will
    # render the widgets in a Qtree. If you wish to see it in your app, add is into a Dock
    child_param_beams = [{'title':'Bruit', 'name':'noise', 'type':'float', 'value':100},
                         {'title':'Largeur', 'name':'width', 'type':'float', 'value':100},
                         {'title':'Hauteur', 'name':'height', 'type':'float','value':25},
                         {'title':'Angle', 'name':'angle', 'type':'int','value':0}]
    my_param_beams = {'type':'group', 'name':'beam', 'children':child_param_beams}

    child_param_timer = [{'title':'Période', 'name':'interval','type':'int', 'value':500, 'suffix':'ms'}]
    my_params_timer = {'type':'group', 'name':'timer', 'children':child_param_timer}
    params = [my_param_beams,my_params_timer]

    def __init__(self, parent: gutils.DockArea):
        super().__init__(parent)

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
        self.dockarea.addDock(self.docks['settings'], )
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

        It is called before setup_actions: only create the (empty) menus and toolbars here, the actions are created
        afterwards in setup_actions where they can be put in them, for instance:

        Examples
        --------
        z>>> self.add_menu('file', 'File', parent_menu=menubar)  # here
        z>>> self.add_toolbar('main', 'Main toolbar', self.mainwindow)  # here
        z>>> self.add_action('save', 'Save', 'save_as', "Save current data", menu='file', toolbar='main')  # in setup_actions

        See Also
        --------
        pymodaq_gui.managers.action_manager.ActionManager
        """
        self.add_menu('profiling_menu', 'Profiling', parent_menu=menubar)  # here
        pass

    def setup_actions(self):
        """Method where to create actions to be subclassed

        Examples
        --------
        z>>> self.add_action('quit', 'Quit', 'close', "Quit program")
        z>>> self.add_action('grab', 'Grab', 'camera', "Grab from camera", checkable=True)
        z>>> self.add_action('load', 'Load', 'file_open', "Load target file (.h5, .png, .jpg) or data from camera"
            , checkable=False)
        z>>> self.add_action('save', 'Save', 'save_as', "Save current data", checkable=False)

        See Also
        --------
        ActionManager.add_action
        """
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
        self.connect_action('do_something', lambda: self.update_status('Hello'))
        self.connect_action('snap', self.get_data)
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
        if param.name() == 'interval':
            self.timer.setInterval(param.value())
        pass


def main():
    from pymodaq_gui.qt_utils import mkQApp
    app = mkQApp('CustomApp')

    win, area = make_window(title='CustomApp')

    prog = CustomApp_beam_app(area)
    shared_ui = SharedUI(win)  # menus File, View, Tools, Help and the Quit action
    shared_ui.affect_application(prog)

    app.exec()


if __name__ == '__main__':
    main()
