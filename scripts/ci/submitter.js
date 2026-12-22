'use strict';

// Trusted-main code only: resolve the attributed submitter handle for a pull request.
//
// Ordinary pull requests keep their GitHub author login verbatim, except that handles starting
// with `web--` are reserved for the web submission lane and cannot be claimed by another account.
//
// Pull requests opened by the dedicated web-submission machine-user account (identified strictly
// by numeric GitHub user ID, never by login string or PR metadata) carry an opaque handle in
// their head branch name: `submission/web/<web-handle>/<12-hex>`. The typed display name never
// enters git, the PR, or this repository.
//
// Dedicated outside-org web-submission account (`jcourtneytemp`, type User, no org/repo role).
// Verified via `gh api users/jcourtneytemp --jq .id`.
const WEB_ACCOUNT_ID = 332052457;

const WEB_HANDLE_PREFIX = 'web--';
const WEB_HANDLE_PATTERN = /^web--[a-z2-7]{10}$/;
const WEB_BRANCH_PATTERN = /^submission\/web\/(web--[a-z2-7]{10})\/[0-9a-f]{12}$/;

function isWebHandle(login) {
  return typeof login === 'string' && login.toLowerCase().startsWith(WEB_HANDLE_PREFIX);
}

function isWebAccount(user, webAccountId = WEB_ACCOUNT_ID) {
  return Number.isSafeInteger(webAccountId) && webAccountId > 0
    && user !== null && typeof user === 'object'
    && Number(user.id) === webAccountId;
}

/**
 * Return the trusted submitter handle for `pull`:
 * - For the configured web-submission machine-user account: the opaque `web--<10 chars>` handle
 *   parsed from `pull.head.ref`, refusing any other branch name.
 * - For every other account: `pull.user.login`, refusing logins starting with `web--`.
 */
function submitterOf(pull, { webAccountId = WEB_ACCOUNT_ID } = {}) {
  const login = pull?.user?.login;
  if (typeof login !== 'string' || !login) {
    throw new Error('Pull request author login is missing');
  }
  if (isWebAccount(pull.user, webAccountId)) {
    const ref = pull.head?.ref;
    const match = typeof ref === 'string' ? WEB_BRANCH_PATTERN.exec(ref) : null;
    if (!match || !WEB_HANDLE_PATTERN.test(match[1])) {
      throw new Error('Web submission account pull requests must use a submission/web/<web-handle>/<12-hex> head branch');
    }
    return match[1];
  }
  if (isWebHandle(login)) {
    throw new Error('GitHub logins starting with web-- are reserved for web submissions');
  }
  return login;
}

/** Refuse legacy table-generator submissions from the web-submission account. */
function assertNotWebAccount(pull, { webAccountId = WEB_ACCOUNT_ID } = {}) {
  if (isWebAccount(pull?.user, webAccountId)) {
    throw new Error('Legacy table submissions are not accepted from the web submission account');
  }
}

/** Author login for GitHub `@` mentions, or null for the web-submission account or a web handle. */
function mentionLoginOf(pull, { webAccountId = WEB_ACCOUNT_ID } = {}) {
  if (isWebAccount(pull?.user, webAccountId)) return null;
  const login = pull?.user?.login;
  if (typeof login !== 'string' || !login || isWebHandle(login)) return null;
  return login;
}

module.exports = {
  WEB_ACCOUNT_ID,
  WEB_HANDLE_PREFIX,
  WEB_HANDLE_PATTERN,
  WEB_BRANCH_PATTERN,
  isWebHandle,
  isWebAccount,
  submitterOf,
  assertNotWebAccount,
  mentionLoginOf,
};
