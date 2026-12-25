'use strict';
const assert = require('node:assert/strict');
const { test } = require('node:test');
const { restart } = require('./ci/restart_submission.js');
const { REPOSITORY_ID, VERIFY } = require('./ci/submission_admission.js');
const HEAD = 'a'.repeat(40), BRANCH = 'submission/q1/x', FORK = 777, MAIN = '5b41e23c367cdf5d64fde87a7d3f7393615a35d6';
const INPUTS = ['TableGeneration', 'lean-toolchain', 'scripts/policy_verifier.py', 'evaluation/tree_route', 'evaluation/export_v2', 'evaluation/intake_v2.py'];

function rig(over = {}) {
  const run = { id: 50, workflow_id: 100, path: VERIFY, event: 'pull_request', status: 'completed', conclusion: 'failure',
    run_attempt: 1, head_sha: HEAD, head_branch: BRANCH, head_repository: { id: FORK }, repository: { id: REPOSITORY_ID },
    html_url: 'https://github.com/r/50', ...over.run };
  // The run's base is main's tip unless a test says otherwise: the same base means nothing to compare (no tree is fetched).
  const pr = { number: 9, user: { login: 'participant' }, head: { sha: HEAD, ref: BRANCH, repo: { id: FORK } }, base: { sha: MAIN }, ...over.pr };
  const calls = [], notices = [], warnings = [], trees = [];
  const summary = { addHeading() { return this; }, addRaw() { return this; }, async write() {} };
  const github = { // as octokit does: a search-style response ({ workflow_runs }) is flattened to its array before any mapper sees it
    paginate: async (f, p, map) => { const r = await f(p); const items = Array.isArray(r) ? r : r.data.workflow_runs; return map ? map({ data: items }) : items; }, rest: {
    actions: {
      getWorkflowRun: async () => ({ data: run }),
      listWorkflowRuns: async () => ({ data: { workflow_runs: over.siblings || [run] } }),
      reRunWorkflow: async (p) => { calls.push(p); },
    },
    pulls: { list: async () => over.prs || [pr] },
    git: { getTree: async (p) => { trees.push(p.tree_sha); return { data: { tree: over.treeOf[p.tree_sha], truncated: Boolean(over.truncated) } }; } },
  } };
  const context = { eventName: 'workflow_dispatch', ref: 'refs/heads/main', repo: { owner: 'zapatacomputing', repo: 'forshor-submissions' },
    sha: MAIN, payload: { repository: { id: REPOSITORY_ID } }, ...over.context };
  return { github, context, core: { summary, notice: (m) => notices.push(m), warning: (m) => warnings.push(m) }, calls, notices, warnings, trees };
}
const go = (r, extra = {}) => restart({ github: r.github, context: r.context, core: r.core, runId: '50', inputs: INPUTS, ...extra });

test('re-runs the latest failed run of an open PR at the same head', async () => {
  const r = rig();
  assert.deepEqual(await go(r), { restarted: true, pr: 9 });
  assert.deepEqual(r.calls, [{ owner: 'zapatacomputing', repo: 'forshor-submissions', run_id: 50 }]);
});
test('cancelled and timed-out runs are restartable', async () => {
  for (const conclusion of ['cancelled', 'timed_out']) { const r = rig({ run: { conclusion } }); assert.equal((await go(r)).restarted, true); }
});
test('a dry run checks everything and re-runs nothing', async () => {
  const r = rig();
  assert.deepEqual(await go(r, { dryRun: true }), { restarted: false, pr: 9 });
  assert.equal(r.calls.length, 0);
});
test('refuses a run that is not a completed failure', async () => {
  for (const run of [{ conclusion: 'success' }, { status: 'in_progress', conclusion: null }, { conclusion: 'skipped' }]) {
    const r = rig({ run }); await assert.rejects(go(r), /only a completed failed or cancelled run/); assert.equal(r.calls.length, 0);
  }
});
test('refuses another workflow, another event, or another repository', async () => {
  for (const run of [{ path: '.github/workflows/other.yml' }, { event: 'workflow_dispatch' }, { repository: { id: 1 } }]) {
    const r = rig({ run }); await assert.rejects(go(r), /not a Policy submission verification/); assert.equal(r.calls.length, 0);
  }
});
test('refuses when the PR is closed, pushed past the run, or from another head repository', async () => {
  for (const o of [{ prs: [] }, { pr: { head: { sha: 'b'.repeat(40), ref: BRANCH, repo: { id: FORK } } } },
    { pr: { head: { sha: HEAD, ref: BRANCH, repo: { id: 1 } } } }, { pr: { head: { sha: HEAD, ref: 'other', repo: { id: FORK } } } }]) {
    const r = rig(o); await assert.rejects(go(r), /exactly one open PR/); assert.equal(r.calls.length, 0);
  }
});
test('refuses when a newer verification of the same head exists', async () => {
  const newer = { id: 60, head_branch: BRANCH, html_url: 'https://github.com/r/60' };
  const r = rig({ siblings: [{ id: 50, head_branch: BRANCH }, newer] });
  await assert.rejects(go(r), /not the latest verification/); assert.equal(r.calls.length, 0);
});
test('only trusted main code in the company repository may run it', async () => {
  for (const [context, message] of [[{ eventName: 'pull_request' }, /trusted main/], [{ ref: 'refs/heads/x' }, /trusted main/],
    [{ payload: { repository: { id: 2 } } }, /company submission repository/], [{ repo: { owner: 'x', repo: 'y' } }, /company submission repository/]]) {
    const r = rig({ context }); await assert.rejects(go(r), message); assert.equal(r.calls.length, 0);
  }
});
test('run_id must be a plain run number', async () => {
  for (const bad of ['', '0', '12abc', '5 0', '-1', '1e3', '../x']) {
    const r = rig(); await assert.rejects(go(r, { runId: bad }), /workflow run number/); assert.equal(r.calls.length, 0);
  }
});

// ---- A run whose base predates a change to a verification input is not re-run (it would repeat the old rules and the publisher would refuse its result).
// The trees are a reduced copy of a base commit and a newer main.
const OLD = '3b90346b992009fc26ef84aa95bf9326db15639d';
const blob = (path, sha) => ({ path, type: 'blob', mode: '100644', sha });
const WF = '.github/workflows/table-generation-submission.yml';
const TREE = (over = {}) => [blob('lean-toolchain', '1'), blob('evaluation/tree_route/lean_modules.py', over.lean || 'old'), blob('docs/POLICY_CI.md', over.docs || 'd1'),
  blob(WF, over.wf || 'w1'), blob('.github/workflows/other.yml', over.other || 'o1')];
const stale = (oldTree, newTree, extra = {}) => rig({ pr: { base: { sha: OLD } }, treeOf: { [OLD]: oldTree, [MAIN]: newTree }, ...extra });

test('a run whose base predates a changed verification input is refused with no re-run, and the message says what to do', async () => {
  const r = stale(TREE(), TREE({ lean: 'new', wf: 'w2' }));
  await assert.rejects(go(r), /started from base 3b90346b; main is 5b41e23c and 1 verification input\(s\) changed .*evaluation\/tree_route\/lean_modules\.py.*could not be published.*open a new submission pull request from the current main.*keeps the old base.*allow_stale_base/s);
  assert.equal(r.calls.length, 0);
});
test('a dry run applies the same refusal (it exists to predict the real run)', async () => {
  const r = stale(TREE(), TREE({ lean: 'new' }));
  await assert.rejects(go(r, { dryRun: true }), /open a new submission pull request/); assert.equal(r.calls.length, 0);
});
test('only the verification workflow changed (the identity is unchanged, the result is publishable): the re-run goes ahead with a warning', async () => {
  const r = stale(TREE(), TREE({ wf: 'w2' }));
  assert.equal((await go(r)).restarted, true); assert.equal(r.calls.length, 1);
  assert.equal(r.warnings.length, 1); assert.match(r.warnings[0], /1 workflow file\(s\) changed .*keeps the old workflow and its limits/);
});
test('an input changed and changed back (equal content on both sides) is not a difference', async () => {
  const r = stale(TREE(), TREE()); assert.deepEqual(await go(r), { restarted: true, pr: 9 });
});
test('control: the same base as main fetches no tree and the re-run goes ahead', async () => {
  const r = rig(); assert.equal((await go(r)).restarted, true); assert.equal(r.trees.length, 0);
});
test('control: base behind main but only docs and unrelated workflows changed: the re-run goes ahead', async () => {
  const r = stale(TREE(), TREE({ docs: 'd2', other: 'o2' })); assert.equal((await go(r)).restarted, true);
});
test('allowStale lets a maintainer re-run anyway', async () => {
  const r = stale(TREE(), TREE({ lean: 'new' })); assert.equal((await go(r, { allowStale: true })).restarted, true); assert.equal(r.calls.length, 1);
});
test('fails closed on an unknown base, a truncated tree listing and a missing inputs list', async () => {
  for (const [r, extra, message] of [[rig({ pr: { base: undefined } }), {}, /cannot tell which base commit/], [stale(TREE(), TREE(), { truncated: true }), {}, /too large to compare/],
    [rig(), { inputs: undefined }, /inputs list is required/], [rig(), { inputs: [] }, /inputs list is required/]]) {
    await assert.rejects(go(r, extra), message); assert.equal(r.calls.length, 0);
  }
});
