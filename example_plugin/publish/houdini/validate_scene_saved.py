"""
A publish check only used in Houdini (it's in the houdini/ folder): warns when the scene has unsaved changes, since
the published scene file wouldn't match what the artist sees.

Import the DCC's module (hou, bpy, nuke) inside process(), never at the top of the file.
"""

from publishing.pipeline import PublishWarning, Validator


class ValidateHoudiniSceneSaved(Validator):
    label = "Scene saved (Example Plugin)"
    order = 21
    product_types = ["workfile"]

    def process(self, context, instance=None):
        import hou
        if hou.hipFile.hasUnsavedChanges():
            raise PublishWarning("The scene has unsaved changes: save it so the published file matches")
