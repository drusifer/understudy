import asyncio
import tempfile
import unittest
from pathlib import Path

from statemachine import State, StateMachine

from src.machine_runner import RunRecord, run_machine


class OneStep(StateMachine):
    only = State(initial=True)
    done = State(final=True)
    ok = only.to(done)


class MachineRunnerTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.record = RunRecord(Path(directory.name), announce=lambda line: None)

    def run_it(self, stages, **options):
        asyncio.run(run_machine(OneStep(), stages, self.record, **options))

    def test_a_state_with_no_stage_is_named_in_the_error(self):
        with self.assertRaisesRegex(LookupError, "the machine enters state 'only' but no stage is defined for it"):
            self.run_it({})

    def test_a_publish_that_fails_fails_the_run_and_says_where(self):
        def publish():
            raise RuntimeError("disk full")

        async def only():
            return 1

        with self.assertRaisesRegex(RuntimeError, "disk full"):
            self.run_it({"only": only}, publish=publish)
        self.assertEqual((self.record.manifest["status"], self.record.manifest["failed_beat"], self.record.manifest["error"]),
                         ("failed", "publish", "disk full"))


if __name__ == "__main__":
    unittest.main()
