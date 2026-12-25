"""The ForShor-Rust publish step: a rejection that is not a verdict is deferred with nothing archived, a pull request that moved on is not
published, a re-verification is requested from intake, and a request too large to send plain is compressed (or is our failure)."""
import gzip
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import publish_policy  # noqa: E402  (puts evaluation/ on the path)
import publish  # noqa: E402
import rust_preflight  # noqa: E402

HEAD = 'a' * 40


class RustPublishStep(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.previous = Path.cwd()
        os.chdir(self.temp.name)
        self.metadata = {'kind': 'rust-policy', 'headSha': HEAD, 'githubLogin': 'contributor', 'pullRequest': 12, 'runId': '123',
                         'evaluationKey': 'b' * 64, 'policyDigest': 'c' * 64}
        Path('artifacts').mkdir()
        Path('artifacts/verification.json').write_text(json.dumps({'sourceText': '{}', 'sourceFormat': 'policy.json'}))
        self.env = {'PUBLISHER_URL': 'https://publisher.example', 'PUBLISHER_TOKEN': 'test-only', 'FORSHOR_RUST_BIN': '/bin/true'}

    def tearDown(self):
        os.chdir(self.previous)
        self.temp.cleanup()

    def run_main(self, outcome=None, head=HEAD, metadata=None):
        Path('evaluation-metadata.json').write_text(json.dumps(metadata or self.metadata))
        with patch.dict(os.environ, self.env), patch('sys.argv', ['publish_policy.py', '--rust']), \
                patch.object(rust_preflight, 'preflight_outcome', return_value=outcome) as pre, \
                patch.object(publish_policy, 'pull_head', return_value=head), \
                patch.object(publish_policy, 'rust_entry_catalog', return_value=None), patch('subprocess.run') as run:
            run.return_value.returncode = 0
            code = publish_policy.main()
        return code, pre, run

    def result(self):
        return json.loads(Path('publication-result.json').read_text())

    def test_a_waiting_design_is_deferred_not_refused(self):
        code, _, run = self.run_main({'kind': 'dependency', 'reason': 'x (R:pp-input-unknown)', 'waitsFor': 'e' * 40})
        self.assertEqual(code, 1)
        run.assert_not_called()
        self.assertEqual(self.result(), {'failed': True, 'stage': 'publisher', 'deferred': 'dependency', 'error': 'x (R:pp-input-unknown)',
                                         'waitsFor': 'e' * 40})

    def test_deploy_skew_is_our_failure_not_a_refusal(self):
        code, _, run = self.run_main({'kind': 'publisher', 'reason': 'Request failed validation: priced.0.panel: unrecognized_keys'})
        self.assertEqual(code, 1)
        run.assert_not_called()
        self.assertNotIn('refused', self.result())
        self.assertEqual(self.result()['deferred'], 'contract')

    def test_a_rule_refusal_is_still_a_refusal(self):
        self.run_main({'kind': 'verdict', 'reason': 'no (R:pp-input-policy)'})
        self.assertEqual(self.result(), {'refused': True, 'stage': 'publisher', 'reason': 'no (R:pp-input-policy)'})

    def test_a_pull_request_that_moved_on_is_not_published(self):
        code, pre, run = self.run_main(head='f' * 40)
        self.assertEqual(code, 1)
        pre.assert_not_called()
        run.assert_not_called()
        self.assertTrue(self.result()['superseded'])

    def test_intake_is_asked_to_verify_again_and_to_recheck_the_head(self):
        _, pre, run = self.run_main(metadata={**self.metadata, 'reverify': True})
        self.assertTrue(pre.call_args.kwargs['reverify'])
        args = run.call_args.args[0]
        self.assertIn('--reverify', args)
        self.assertEqual(args[args.index('--head-check-pull') + 1], '12')
        _, pre, run = self.run_main()
        self.assertFalse(pre.call_args.kwargs['reverify'])
        self.assertNotIn('--reverify', run.call_args.args[0])

    def test_an_unreadable_head_is_left_to_the_next_check(self):
        self.assertTrue(publish_policy.head_is_current(self.metadata, fetch=lambda url: (_ for _ in ()).throw(OSError('down'))))
        self.assertFalse(publish_policy.head_is_current(self.metadata, fetch=lambda url: {'head': {'sha': 'f' * 40}}))
        self.assertTrue(publish_policy.head_is_current(self.metadata, fetch=lambda url: {'head': {'sha': HEAD}}))


class LargeRequests(unittest.TestCase):
    """G20: every source intake accepts can be published: a body above the publisher's plain limit is sent gzip-compressed."""

    def setUp(self):
        publish._ENCODINGS.clear()

    def capture(self, release):
        sent = []

        class Response:
            def __init__(self, body): self.body = body
            def __enter__(self): return self
            def __exit__(self, *a): return False
            def read(self, *a): return self.body

        def urlopen(request, timeout=None):
            if request.full_url.endswith('/v2/release'):
                return Response(json.dumps(release).encode())
            sent.append(request)
            return Response(b'{"ok": true}')
        return sent, urlopen

    def test_a_large_request_is_compressed_when_the_publisher_takes_it(self):
        sent, urlopen = self.capture({'publisherCommit': 'x', 'requestEncodings': ['gzip']})
        payload = {'pad': 'x' * (publish.PLAIN_BODY_LIMIT + 10)}
        with patch('urllib.request.urlopen', urlopen):
            self.assertEqual(publish.request_json('https://p.example/v2/publish', 't', payload), {'ok': True})
        self.assertEqual(sent[0].get_header('Content-encoding'), 'gzip')
        self.assertEqual(json.loads(gzip.decompress(sent[0].data)), payload)
        self.assertLess(len(sent[0].data), publish.PLAIN_BODY_LIMIT)

    def test_a_small_request_is_sent_plain(self):
        sent, urlopen = self.capture({})
        with patch('urllib.request.urlopen', urlopen):
            publish.request_json('https://p.example/v2/publish', 't', {'a': 1})
        self.assertIsNone(sent[0].get_header('Content-encoding'))

    def test_a_publisher_without_compression_cannot_take_it_and_that_is_ours(self):
        sent, urlopen = self.capture({'publisherCommit': 'x'})
        with patch('urllib.request.urlopen', urlopen), self.assertRaises(publish.RequestTooLarge):
            publish.request_json('https://p.example/v2/check', 't', {'pad': 'x' * (publish.PLAIN_BODY_LIMIT + 10)})
        self.assertEqual(sent, [])
        self.assertFalse(issubclass(publish.RequestTooLarge, publish.PublisherRejected))


if __name__ == '__main__':
    unittest.main()
