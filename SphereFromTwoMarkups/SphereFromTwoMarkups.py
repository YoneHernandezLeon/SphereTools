import logging
import os
from typing import Annotated

import vtk

import slicer
from slicer.i18n import tr as _
from slicer.i18n import translate
from slicer.ScriptedLoadableModule import *
from slicer.util import VTKObservationMixin
from slicer.parameterNodeWrapper import (
    parameterNodeWrapper,
    WithinRange,
)

from slicer import vtkMRMLScalarVolumeNode
from slicer import vtkMRMLMarkupsFiducialNode
from slicer import vtkMRMLModelNode


#
# SphereFromTwoMarkups
#


class SphereFromTwoMarkups(ScriptedLoadableModule):
    """Uses ScriptedLoadableModule base class, available at:
    https://github.com/Slicer/Slicer/blob/main/Base/Python/slicer/ScriptedLoadableModule.py
    """

    def __init__(self, parent):
        ScriptedLoadableModule.__init__(self, parent)
        self.parent.title = _("SphereFromTwoMarkups")  # TODO: make this more human readable by adding spaces
        # TODO: set categories (folders where the module shows up in the module selector)
        self.parent.categories = [translate("qSlicerAbstractCoreModule", "Examples")]
        self.parent.dependencies = []  # TODO: add here list of module names that this module requires
        self.parent.contributors = ["John Doe (AnyWare Corp.)"]  # TODO: replace with "Firstname Lastname (Organization)"
        # TODO: update with short description of the module and a link to online module documentation
        # _() function marks text as translatable to other languages
        self.parent.helpText = _("""
This is an example of scripted loadable module bundled in an extension.
See more information in <a href="https://github.com/organization/projectname#SphereFromTwoMarkups">module documentation</a>.
""")
        # TODO: replace with organization, grant and thanks
        self.parent.acknowledgementText = _("""
This file was originally developed by Jean-Christophe Fillion-Robin, Kitware Inc., Andras Lasso, PerkLab,
and Steve Pieper, Isomics, Inc. and was partially funded by NIH grant 3P41RR013218-12S1.
""")

        # Additional initialization step after application startup is complete
        slicer.app.connect("startupCompleted()", registerSampleData)


#
# Register sample data sets in Sample Data module
#


def registerSampleData():
    """Add data sets to Sample Data module."""
    # It is always recommended to provide sample data for users to make it easy to try the module,
    # but if no sample data is available then this method (and associated startupCompeted signal connection) can be removed.

    import SampleData

    iconsPath = os.path.join(os.path.dirname(__file__), "Resources/Icons")

    # To ensure that the source code repository remains small (can be downloaded and installed quickly)
    # it is recommended to store data sets that are larger than a few MB in a Github release.

    # SphereFromTwoMarkups1
    SampleData.SampleDataLogic.registerCustomSampleDataSource(
        # Category and sample name displayed in Sample Data module
        category="SphereFromTwoMarkups",
        sampleName="SphereFromTwoMarkups1",
        # Thumbnail should have size of approximately 260x280 pixels and stored in Resources/Icons folder.
        # It can be created by Screen Capture module, "Capture all views" option enabled, "Number of images" set to "Single".
        thumbnailFileName=os.path.join(iconsPath, "SphereFromTwoMarkups1.png"),
        # Download URL and target file name
        uris="https://github.com/Slicer/SlicerTestingData/releases/download/SHA256/998cb522173839c78657f4bc0ea907cea09fd04e44601f17c82ea27927937b95",
        fileNames="SphereFromTwoMarkups1.nrrd",
        # Checksum to ensure file integrity. Can be computed by this command:
        #  import hashlib; print(hashlib.sha256(open(filename, "rb").read()).hexdigest())
        checksums="SHA256:998cb522173839c78657f4bc0ea907cea09fd04e44601f17c82ea27927937b95",
        # This node name will be used when the data set is loaded
        nodeNames="SphereFromTwoMarkups1",
    )

    # SphereFromTwoMarkups2
    SampleData.SampleDataLogic.registerCustomSampleDataSource(
        # Category and sample name displayed in Sample Data module
        category="SphereFromTwoMarkups",
        sampleName="SphereFromTwoMarkups2",
        thumbnailFileName=os.path.join(iconsPath, "SphereFromTwoMarkups2.png"),
        # Download URL and target file name
        uris="https://github.com/Slicer/SlicerTestingData/releases/download/SHA256/1a64f3f422eb3d1c9b093d1a18da354b13bcf307907c66317e2463ee530b7a97",
        fileNames="SphereFromTwoMarkups2.nrrd",
        checksums="SHA256:1a64f3f422eb3d1c9b093d1a18da354b13bcf307907c66317e2463ee530b7a97",
        # This node name will be used when the data set is loaded
        nodeNames="SphereFromTwoMarkups2",
    )


#
# SphereFromTwoMarkupsParameterNode
#


@parameterNodeWrapper
class SphereFromTwoMarkupsParameterNode:
    """
    The parameters needed by module.

    inputMarkups - The markup points to generate the sphere
    outputModel - The generated sphere
    opacity - The level of opacity of the sphere.
    autoUpdate - Update the sphere when markups or opacity change.
    """

    inputMarkups: vtkMRMLMarkupsFiducialNode
    outputModel: vtkMRMLModelNode
    opacity: Annotated[float, WithinRange(0.0, 1.0)] = 0.5
    autoUpdate: bool = False

#
# SphereFromTwoMarkupsWidget
#


class SphereFromTwoMarkupsWidget(ScriptedLoadableModuleWidget, VTKObservationMixin):
    """Uses ScriptedLoadableModuleWidget base class, available at:
    https://github.com/Slicer/Slicer/blob/main/Base/Python/slicer/ScriptedLoadableModule.py
    """

    def __init__(self, parent=None) -> None:
        """Called when the user opens the module the first time and the widget is initialized."""
        ScriptedLoadableModuleWidget.__init__(self, parent)
        VTKObservationMixin.__init__(self)  # needed for parameter node observation
        self.logic = None
        self._parameterNode = None
        self._parameterNodeGuiTag = None
        self.observedMarkupNode = None
        self._markupsObserverTag = None

    def setup(self) -> None:
        """Called when the user opens the module the first time and the widget is initialized."""
        ScriptedLoadableModuleWidget.setup(self)

        # Load widget from .ui file (created by Qt Designer).
        # Additional widgets can be instantiated manually and added to self.layout.
        uiWidget = slicer.util.loadUI(self.resourcePath("UI/SphereFromTwoMarkups.ui"))
        self.layout.addWidget(uiWidget)
        self.ui = slicer.util.childWidgetVariables(uiWidget)

        # Set scene in MRML widgets. Make sure that in Qt designer the top-level qMRMLWidget's
        # "mrmlSceneChanged(vtkMRMLScene*)" signal in is connected to each MRML widget's.
        # "setMRMLScene(vtkMRMLScene*)" slot.
        uiWidget.setMRMLScene(slicer.mrmlScene)

        # Create logic class. Logic implements all computations that should be possible to run
        # in batch mode, without a graphical user interface.
        self.logic = SphereFromTwoMarkupsLogic()

        # Connections

        # These connections ensure that we update parameter node when scene is closed
        self.addObserver(slicer.mrmlScene, slicer.mrmlScene.StartCloseEvent, self.onSceneStartClose)
        self.addObserver(slicer.mrmlScene, slicer.mrmlScene.EndCloseEvent, self.onSceneEndClose)

        # Buttons
        self.ui.applyButton.connect("clicked(bool)", self.onApplyButton)
        
        # CheckBoxes
        self.ui.autoUpdateCheckBox.connect("toggled(bool)", self.onEnableAutoUpdate)
        
        # Sliders
        self.ui.opacitySliderWidget.valueChanged.connect(self.onOpacityChanged)

        # Make sure parameter node is initialized (needed for module reload)
        self.initializeParameterNode()

    def cleanup(self) -> None:
        """Called when the application closes and the module widget is destroyed."""
        self.removeObservers()

    def enter(self) -> None:
        """Called each time the user opens this module."""
        # Make sure parameter node exists and observed
        self.initializeParameterNode()

    def exit(self) -> None:
        """Called each time the user opens a different module."""
        # Do not react to parameter node changes (GUI will be updated when the user enters into the module)
        if self._parameterNode:
            self._parameterNode.disconnectGui(self._parameterNodeGuiTag)
            self._parameterNodeGuiTag = None
            self.removeObserver(self._parameterNode, vtk.vtkCommand.ModifiedEvent, self._checkCanApply)

    def onSceneStartClose(self, caller, event) -> None:
        """Called just before the scene is closed."""
        # Parameter node will be reset, do not use it anymore
        self.setParameterNode(None)

    def onSceneEndClose(self, caller, event) -> None:
        """Called just after the scene is closed."""
        # If this module is shown while the scene is closed then recreate a new parameter node immediately
        if self.parent.isEntered:
            self.initializeParameterNode()

    def initializeParameterNode(self) -> None:
        """Ensure parameter node exists and observed."""
        # Parameter node stores all user choices in parameter values, node selections, etc.
        # so that when the scene is saved and reloaded, these settings are restored.

        self.setParameterNode(self.logic.getParameterNode())

        # Select default input nodes if nothing is selected yet to save a few clicks for the user
        if not self._parameterNode.inputMarkups:
            firstMarkupsFinudialNode = slicer.mrmlScene.GetFirstNodeByClass("vtkMRMLMarkupsFiducialNode")
            if firstMarkupsFinudialNode:
                self._parameterNode.inputMarkups = firstMarkupsFinudialNode

    def setParameterNode(self, inputParameterNode: SphereFromTwoMarkupsParameterNode | None) -> None:
        """
        Set and observe parameter node.
        Observation is needed because when the parameter node is changed then the GUI must be updated immediately.
        """

        if self._parameterNode:
            self._parameterNode.disconnectGui(self._parameterNodeGuiTag)
            self.removeObserver(self._parameterNode, vtk.vtkCommand.ModifiedEvent, self._checkCanApply)
        self._parameterNode = inputParameterNode
        if self._parameterNode:
            # Note: in the .ui file, a Qt dynamic property called "SlicerParameterName" is set on each
            # ui element that needs connection.
            self._parameterNodeGuiTag = self._parameterNode.connectGui(self.ui)
            self.addObserver(self._parameterNode, vtk.vtkCommand.ModifiedEvent, self._checkCanApply)
            self._checkCanApply()

    def _checkCanApply(self, caller=None, event=None) -> None:
        if self._parameterNode and self._parameterNode.inputMarkups:
            self.ui.applyButton.toolTip = _("Generate sphere")
            self.ui.applyButton.enabled = True
        else:
            self.ui.applyButton.toolTip = _("Select input markups list")
            self.ui.applyButton.enabled = False

    def onApplyButton(self) -> None:
        """Run processing when user clicks "Apply" button."""
        with slicer.util.tryWithErrorDisplay(_("Failed to compute results."), waitCursor=True):
            # Compute output
            self.logic.process(self.ui.inputSelector.currentNode(), self.ui.outputSelector.currentNode(), self.ui.opacitySliderWidget.value)

            self.ui.outputSelector.setCurrentNode(self.logic.sphere)

    def onEnableAutoUpdate(self, autoUpdate):
        if self._markupsObserverTag:
            self.observedMarkupNode.RemoveObserver(self._markupsObserverTag)
            self.observedMarkupNode = None
            self._markupsObserverTag = None
        if autoUpdate and self.ui.inputSelector.currentNode():
            self.observedMarkupNode = self.ui.inputSelector.currentNode()
            self._markupsObserverTag = self.observedMarkupNode.AddObserver(
                slicer.vtkMRMLMarkupsNode.PointModifiedEvent, self.onMarkupsUpdated)
            
            output_model = self.ui.outputSelector.currentNode()
            inputNode = self.ui.inputSelector.currentNode()

            if output_model is not None and self.hasExactlyTwoMarkups(inputNode):
                self.onApplyButton()
    
    def onOpacityChanged(self, value):
        if not self.ui.autoUpdateCheckBox.checked:
            return

        output_model = self.ui.outputSelector.currentNode()

        if output_model is None:
            return

        display_node = output_model.GetDisplayNode()
        if display_node is None:
            return

        display_node.SetOpacity(value)
        display_node.Modified()

    def onMarkupsUpdated(self, caller=None, event=None):
        self.onApplyButton()

    def hasExactlyTwoMarkups(self, markupsNode):
        return markupsNode is not None and markupsNode.GetNumberOfControlPoints == 2
#
# SphereFromTwoMarkupsLogic
#


class SphereFromTwoMarkupsLogic(ScriptedLoadableModuleLogic):
    """This class should implement all the actual
    computation done by your module.  The interface
    should be such that other python code can import
    this class and make use of the functionality without
    requiring an instance of the Widget.
    Uses ScriptedLoadableModuleLogic base class, available at:
    https://github.com/Slicer/Slicer/blob/main/Base/Python/slicer/ScriptedLoadableModule.py
    """

    def __init__(self) -> None:
        """Called when the logic class is instantiated. Can be used for initializing member variables."""
        ScriptedLoadableModuleLogic.__init__(self)

    def getParameterNode(self):
        return SphereFromTwoMarkupsParameterNode(super().getParameterNode())

    def generateSphereFromMarkups(self, markupsNode, outputModel=None, opacity=0.5):
        
        import math
        
        # Init variables
        firstMarkup = [0.0, 0.0, 0.0]
        secondMarkup = [0.0, 0.0, 0.0]
        
        # Get markups positions
        markupsNode.GetNthControlPointPositionWorld(0, firstMarkup)
        markupsNode.GetNthControlPointPositionWorld(1, secondMarkup)
        
        # Get center and radius of sphere
        center = [
            (firstMarkup[0] + secondMarkup[0]) / 2,
            (firstMarkup[1] + secondMarkup[1]) / 2,
            (firstMarkup[2] + secondMarkup[2]) / 2
        ]
        
        radius = math.sqrt(
            (firstMarkup[0] - secondMarkup[0]) ** 2 +
            (firstMarkup[1] - secondMarkup[1]) ** 2 +
            (firstMarkup[2] - secondMarkup[2]) ** 2
        ) / 2
        
        # Generate the sphere using calculated center and radius
        sphere = vtk.vtkSphereSource()
        sphere.SetRadius(radius)
        sphere.SetCenter(center)
        sphere.SetThetaResolution(40)
        sphere.SetPhiResolution(40)
        sphere.Update()
        
        if outputModel is None:
            outputModel = slicer.mrmlScene.AddNewNodeByClass(
                "vtkMRMLModelNode", "SphereModel"
            )

        # Show the sphere in Slicer3D
        outputModel.SetAndObservePolyData(sphere.GetOutput())
        
        outputModel.CreateDefaultDisplayNodes()

        outputModel.GetDisplayNode().SetVisibility(True)
        outputModel.GetDisplayNode().SetVisibility2D(True)
        outputModel.GetDisplayNode().SetOpacity(opacity)
        
        return outputModel

    def process(self,
                inputMarkups: vtkMRMLMarkupsFiducialNode,
                outputModel: vtkMRMLModelNode,
                opacity: float) -> None:
        """
        Run the processing algorithm.
        Can be used without GUI widget.
        :param inputMarkups: markups to generate the sphere
        :param outputVolume: generated sphere model
        :param imageThreshold: values above/below this threshold will be set to 0
        """

        if not inputMarkups:
            raise ValueError("Input is invalid")
    
        if inputMarkups.GetNumberOfControlPoints() != 2:
            raise ValueError("Exactly 2 control points are required")

        import time

        startTime = time.time()
        logging.info("Processing started")

        self.sphere = self.generateSphereFromMarkups(inputMarkups, outputModel, opacity)

        stopTime = time.time()
        logging.info(f"Processing completed in {stopTime-startTime:.2f} seconds")


#
# SphereFromTwoMarkupsTest
#


class SphereFromTwoMarkupsTest(ScriptedLoadableModuleTest):
    """
    This is the test case for your scripted module.
    Uses ScriptedLoadableModuleTest base class, available at:
    https://github.com/Slicer/Slicer/blob/main/Base/Python/slicer/ScriptedLoadableModule.py
    """

    def setUp(self):
        """Do whatever is needed to reset the state - typically a scene clear will be enough."""
        slicer.mrmlScene.Clear()

    def runTest(self):
        """Run as few or as many tests as needed here."""
        self.setUp()
        self.test_SphereFromTwoMarkups1()

    def test_SphereFromTwoMarkups1(self):
        """Ideally you should have several levels of tests.  At the lowest level
        tests should exercise the functionality of the logic with different inputs
        (both valid and invalid).  At higher levels your tests should emulate the
        way the user would interact with your code and confirm that it still works
        the way you intended.
        One of the most important features of the tests is that it should alert other
        developers when their changes will have an impact on the behavior of your
        module.  For example, if a developer removes a feature that you depend on,
        your test should break so they know that the feature is needed.
        """

        self.delayDisplay("Starting the test")

        # Get/create input data

        import SampleData

        registerSampleData()
        inputMarkups = SampleData.downloadSample("SphereFromTwoMarkups1")
        self.delayDisplay("Loaded test data set")

        inputScalarRange = inputMarkups.GetImageData().GetScalarRange()
        self.assertEqual(inputScalarRange[0], 0)
        self.assertEqual(inputScalarRange[1], 695)

        outputVolume = slicer.mrmlScene.AddNewNodeByClass("vtkMRMLScalarVolumeNode")
        threshold = 100

        # Test the module logic

        logic = SphereFromTwoMarkupsLogic()

        # Test algorithm with non-inverted threshold
        logic.process(inputMarkups, outputVolume, threshold, True)
        outputScalarRange = outputVolume.GetImageData().GetScalarRange()
        self.assertEqual(outputScalarRange[0], inputScalarRange[0])
        self.assertEqual(outputScalarRange[1], threshold)

        # Test algorithm with inverted threshold
        logic.process(inputMarkups, outputVolume, threshold, False)
        outputScalarRange = outputVolume.GetImageData().GetScalarRange()
        self.assertEqual(outputScalarRange[0], inputScalarRange[0])
        self.assertEqual(outputScalarRange[1], inputScalarRange[1])

        self.delayDisplay("Test passed")
