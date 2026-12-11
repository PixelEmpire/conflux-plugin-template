"""Where the user is working: the current pipeline context (project / shot or asset / department / task)."""


def current_context():
    """The current core.context.PipelineContext, or None when nothing is selected (or outside the Conflux app)."""
    try:
        from core import app_state
        return app_state.get_pipeline_context()
    except Exception:
        return None


def current_context_label():
    """e.g. "ALPHA / SEQ_010 / SH010 / Lighting / light", or "no context selected"."""
    context = current_context()
    return context.label() if context is not None else "no context selected"


def current_user_id(conflux):
    """The signed-in user's id, or None (no login, or a headless process)."""
    try:
        return conflux.user_manager.get_current_user_id() if conflux.user_manager is not None else None
    except Exception:
        return None
