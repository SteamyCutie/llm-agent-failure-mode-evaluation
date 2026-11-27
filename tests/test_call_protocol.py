import unittest
from contextlib import closing

from agent.loop import run
from agent.models import replay
from tools.implementations import Store


class CallProtocolTests(unittest.TestCase):
    def test_malformed_proposals_never_dispatch_and_recovery_can_resume(self):
        valid = {"id": "one", "type": "function",
                 "function": {"name": "inventory", "arguments": "{}"}}
        for calls in ([{"id": "one", "function": {"name": "inventory"}}],
                      [{"id": "one"}], [{"function": valid["function"]}], [valid, valid]):
            for recover in (False, True):
                with self.subTest(calls=calls, recover=recover):
                    def provider(messages, schemas, task, state):
                        if len(messages) == 2:
                            return {"role": "assistant", "content": None, "tool_calls": calls}, {}
                        self.assertNotIn(calls, [m.get("tool_calls") for m in messages])
                        return replay(messages, schemas, task, state)

                    store = Store(":memory:")
                    with closing(store.db):
                        result = run({"site": "east", "sku": "BOLT", "action": "recommend"},
                                     provider, store, recover=recover)
                    self.assertEqual(result["trace"][0]["observation"], {"error": "malformed_tool_call"})
                    self.assertEqual(result["trace"][0]["proposed_calls"], calls)
                    self.assertEqual(result["status"], "complete" if recover else "tool_error")
                    self.assertEqual(result["units"], 10 if recover else None)
