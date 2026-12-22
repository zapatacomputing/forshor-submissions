'use strict';

const test = require('node:test');
const assert = require('node:assert/strict');
const submitter = require('./ci/submitter.js');
const notify = require('./ci/notify_submitters.js');

const WEB_ID = 987654321;
const HANDLE = 'web--abcdefgh23';
const GOOD_BRANCH = `submission/web/${HANDLE}/0123456789ab`;

test('ordinary pull requests keep their GitHub author login', () => {
  assert.equal(submitter.WEB_ACCOUNT_ID, 332052457);
  const pr = { user: { id: 42, login: 'alice-solver' }, head: { ref: 'submission/q1/20261221-abcdef' } };
  assert.equal(submitter.submitterOf(pr), 'alice-solver');
  assert.equal(submitter.submitterOf(pr, { webAccountId: WEB_ID }), 'alice-solver');
  assert.equal(submitter.submitterOf(pr, { webAccountId: null }), 'alice-solver');
  assert.equal(submitter.mentionLoginOf(pr, { webAccountId: WEB_ID }), 'alice-solver');
});

test('the configured default WEB_ACCOUNT_ID (jcourtneytemp) resolves its opaque handle without override', () => {
  const pr = { user: { id: 332052457, login: 'jcourtneytemp' }, head: { ref: GOOD_BRANCH } };
  assert.equal(submitter.submitterOf(pr), HANDLE);
  assert.equal(submitter.mentionLoginOf(pr), null);
  assert.throws(() => submitter.assertNotWebAccount(pr), /Legacy table submissions/);
});

test('the configured web-submission account resolves its opaque handle from the head branch', () => {
  const pr = { user: { id: WEB_ID, login: 'forshor-web-relay' }, head: { ref: GOOD_BRANCH } };
  assert.equal(submitter.submitterOf(pr, { webAccountId: WEB_ID }), HANDLE);
  assert.equal(submitter.mentionLoginOf(pr, { webAccountId: WEB_ID }), null);
});

test('a non-web account cannot forge a web handle by copying the branch name', () => {
  const pr = { user: { id: 777, login: 'regular-user' }, head: { ref: GOOD_BRANCH } };
  assert.equal(submitter.submitterOf(pr, { webAccountId: WEB_ID }), 'regular-user');
});

test('when WEB_ACCOUNT_ID is unset (null), no account is trusted as the web-submission account', () => {
  const pr = { user: { id: WEB_ID, login: 'forshor-web-relay' }, head: { ref: GOOD_BRANCH } };
  assert.equal(submitter.submitterOf(pr, { webAccountId: null }), 'forshor-web-relay');
  assert.equal(submitter.isWebAccount(pr.user, null), false);
});

test('the web-submission account is refused when its head branch does not match the web pattern', () => {
  for (const ref of [
    undefined,
    'main',
    'submission/q0/builder-1234',
    `submission/web/${HANDLE}/short`,
    `submission/web/${HANDLE}/0123456789ABCDEF`,
    'submission/web/web--UPPERCASE2/0123456789ab',
    'submission/web/web--0189abcdef/0123456789ab',
    'submission/web/alice/0123456789ab',
    `submission/web/${HANDLE}/0123456789ab/extra`,
  ]) {
    const pr = { user: { id: WEB_ID, login: 'forshor-web-relay' }, head: { ref } };
    assert.throws(() => submitter.submitterOf(pr, { webAccountId: WEB_ID }), /submission\/web\//, String(ref));
  }
});

test('any non-web GitHub login starting with web-- is refused case-insensitively', () => {
  for (const login of ['web--abcdefgh23', 'WEB--anything', 'Web--impersonator']) {
    const pr = { user: { id: 55, login }, head: { ref: 'submission/q0/abc' } };
    assert.throws(() => submitter.submitterOf(pr, { webAccountId: WEB_ID }), /reserved for web submissions/);
    assert.throws(() => submitter.submitterOf(pr, { webAccountId: null }), /reserved for web submissions/);
    assert.equal(submitter.mentionLoginOf(pr, { webAccountId: WEB_ID }), null);
    assert.equal(notify.mention(login), null);
  }
});

test('assertNotWebAccount refuses only the configured web-submission account', () => {
  assert.throws(
    () => submitter.assertNotWebAccount({ user: { id: WEB_ID, login: 'forshor-web-relay' } }, { webAccountId: WEB_ID }),
    /Legacy table submissions/,
  );
  assert.doesNotThrow(() => submitter.assertNotWebAccount({ user: { id: 42, login: 'alice' } }, { webAccountId: WEB_ID }));
  assert.doesNotThrow(() => submitter.assertNotWebAccount({ user: { id: WEB_ID, login: 'forshor-web-relay' } }, { webAccountId: null }));
});
