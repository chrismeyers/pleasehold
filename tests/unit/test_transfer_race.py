import io
import threading
import unittest
from unittest.mock import patch

import pleasehold


class TestTransferRace(unittest.TestCase):
    def test_tick_waiting_to_print_is_cancelled_on_transfer(self):
        holding = pleasehold.hold(delay=0.01)
        lock = holding._loading_lock
        waiting = threading.Event()

        class ObservedLock:
            def __enter__(self):
                waiting.set()
                lock.acquire()

            def __exit__(self, *args):
                lock.release()

        holding._loading_lock = ObservedLock()
        output = io.StringIO()
        with patch('sys.stdout', output), patch('sys.__stdout__', output):
            transfer = pleasehold.transfer(holding)
            # Pause after the worker has reached the lock but before it can
            # print. This reproduces the race without guessing sleep times.
            with lock:
                holding.start()
                try:
                    self.assertTrue(waiting.wait(2))
                finally:
                    transfer.start()
            try:
                holding._loading_thread.join(2)
                self.assertFalse(holding._loading_thread.is_alive())
                self.assertEqual(output.getvalue(), 'begin\n')
            finally:
                transfer.end()
                holding.end()
