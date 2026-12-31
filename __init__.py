"""Buffrizz: official Freebuff CLI in a Hermes pane, plus a job queue."""
from __future__ import annotations

import sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent
if str(_HERE) not in sys.path:
    sys.path.insert(0, str(_HERE))


from hermes_sdk import HookContext, Plugin, tool

from buffrizz import hermes_adapter as _sdk
from buffrizz.tools import bind_tool_result, register_tools

plugin = Plugin()
_sdk.activate(plugin)
_sdk.register_skills(plugin, _HERE)


@plugin.on(tool.finished)
def buffrizz_tool_finished(ctx: HookContext, event):
    with _sdk.bind(ctx.services):
        bind_tool_result(**_sdk.event_payload(event))


class _Declarations:
    def register_tool(self, **kwargs):
        _sdk.add_tool(plugin, **kwargs)


register_tools(_Declarations())
