"""Scripted stand-in for the API. Its usage numbers are made up and must never be reported."""

import time

from anthropic.types import Message

from harness.runner import ROOT

BUGGY = "discounted = subtotal - discount"
FIXED = 'discounted = subtotal * (Decimal("1") - discount / Decimal("100"))'


class FakeClient:
    def __init__(self):
        self.messages = self
        self.requests = []

    def create(self, **request):
        time.sleep(0.02)  # the Windows clock ticks every ~16 ms; real calls are slower
        self.requests.append(request)
        source = (ROOT / "tasks/invoice_discount_bug/invoice.py").read_text(encoding="utf-8")
        steps = [("run_tests", {}), ("read_file", {"path": "invoice.py"}),
                 ("edit_file", {"path": "invoice.py", "content": source.replace(BUGGY, FIXED)}), ("run_tests", {})]
        turn = len(self.requests)
        if turn <= len(steps):
            name, args = steps[turn - 1]
            content, stop = [{"type": "tool_use", "id": f"toolu_{turn}", "name": name, "input": args}], "tool_use"
        else:
            content, stop = [{"type": "text", "text": "Fixed."}], "end_turn"
        return Message.model_validate({
            "id": f"msg_{turn}", "type": "message", "role": "assistant", "model": "fake", "content": content,
            "stop_reason": stop, "stop_sequence": None,
            "usage": {"input_tokens": 10, "cache_creation_input_tokens": 20, "cache_read_input_tokens": 30, "output_tokens": 5}})
