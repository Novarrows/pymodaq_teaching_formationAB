"""Template of a standalone application, for applications that need NO instruments.

If your application drives instruments (actuators, detectors), write a Dashboard extension (CustomExt, see the
extensions folder) instead: it relies on the Dashboard's stable mechanisms to handle instruments (experiment and
state managers, modules manager...).
"""
from pymodaq_gui.plotting.data_viewers import Viewer2D
from pymodaq_gui.utils.widgets import lcd
from qtpy import QtWidgets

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
    params = []

    def __init__(self, parent: gutils.DockArea):
        super().__init__(parent)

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
        # todo: create docks and add them here to hold your widgets. Here the settings tree in a dock
        self.docks['settings'] = gutils.Dock('Settings')
        self.dockarea.addDock(self.docks['settings'], )
        self.docks['settings'].addWidget(self.settings_tree)

        self.docks['CameraData'] = gutils.Dock('CameraData')
        self.dockarea.addDock(self.docks['CameraData'], 'right')
        widget_cam2D = QtWidgets.QWidget()
        self.my_viewer2D = Viewer2D(widget_cam2D)
        self.docks['CameraData'].addWidget(widget_cam2D)


        self.docks['BeamProperties'] = gutils.Dock('BeamProperties')
        self.dockarea.addDock(self.docks['BeamProperties'], 'bottom', self.docks['settings'])
        lcd_display = QtWidgets.QWidget()
        self.my_lcd = lcd.LCD(lcd_display, Nvals=3, show_graph=True,
                              labels=['Dmaj','Dmin','Phi'])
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
        # todo create the menus and toolbars of your app here (they will be populated by the actions of setup_actions)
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
        # todo: replace this example action by yours
        self.add_action('say_hello', 'Say hello', 'add_circle', tip='Show a message in the status bar')

    def connect_things(self):
        """Connect actions and/or other widgets signal to methods"""
        # todo: replace this example by your connections
        self.connect_action('say_hello', lambda: self.update_status('Hello'))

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
