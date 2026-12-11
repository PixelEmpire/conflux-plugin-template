"""
Publish plugins: checks and steps that run when anyone publishes (conflux.add_publish_plugins(folder)).

The folder holds publish plugin files, either directly (used in every host) or split into common/ (every host) and
one folder per host (houdini/, blender/, ...). Each file defines classes based on publishing.pipeline's Collector,
Validator, Extractor or Integrator; Conflux finds them by their base class. See publish/ in this plugin and
docs/PUBLISHING.md.
"""


def register(conflux):
    conflux.add_publish_plugins("publish")  # relative to the plugin's folder
