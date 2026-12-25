'use strict';

// Re-run a failed or cancelled submission verification without a person's
// account starting it. A re-run keeps the original run's actor (the
// participant) and the PR author stays the submitter; this workflow makes the
// repository's own token the triggering actor. It never reopens a PR, never
// pushes, and refuses anything that is not the latest failed/cancelled
// verification of a still-open PR at the same head.
const { REPOSITORY_ID, VERIFY, STALE_BASE } = require('./submission_admission.js');
const { retrying } = require('./github_retry.js');
const REPOSITORY = 'zapatacomputing/forshor-submissions';
const RESTARTABLE = new Set(['failure', 'cancelled', 'timed_out']);

const SHA = /^[a-f0-9]{40}$/;
// A re-run keeps the original run's workflow file and verifier checkout: besides the verification-identity inputs (verification_identity.py INPUTS) these are the
// files the frozen run reads from its base commit that decide its limits.
const FROZEN_RUN_PATHS = ['.github/workflows/table-generation-submission.yml', '.github/actions'];
const under = (path, roots) => roots.some(root => path === root || path.startsWith(`${root}/`));

/** Paths under `roots` that differ (content, mode or presence) between two commits: the same entries `git ls-tree -r` fingerprints in verification_identity.py. */
async function changedBetween(github, repo, baseSha, mainSha, roots) {
  if (baseSha === mainSha) return [];
  const entries = async sha => {
    const { data } = await github.rest.git.getTree({ ...repo, tree_sha: sha, recursive: 'true' });
    if (data.truncated) throw new Error(`The file list of ${sha.slice(0, 8)} is too large to compare; not restarting`);
    return new Map(data.tree.filter(e => e.type !== 'tree' && under(e.path, roots)).map(e => [e.path, `${e.mode} ${e.sha}`]));
  };
  const [before, after] = [await entries(baseSha), await entries(mainSha)];
  return [...new Set([...before.keys(), ...after.keys()])].filter(p => before.get(p) !== after.get(p)).sort();
}

async function restart({ github: client, context, core, runId, dryRun = false, inputs, allowStale = false }) {
  const github = retrying(client, core);
  const repo = { owner: context.repo.owner, repo: context.repo.repo };
  if (`${repo.owner}/${repo.repo}` !== REPOSITORY || context.payload.repository?.id !== REPOSITORY_ID) {
    throw new Error('Restart is only valid in the company submission repository');
  }
  if (context.eventName !== 'workflow_dispatch' || context.ref !== 'refs/heads/main') throw new Error('Restart must run trusted main code');
  if (!/^[1-9][0-9]{0,15}$/.test(String(runId))) throw new Error('run_id must be a workflow run number');
  const id = Number(runId);

  const run = (await github.rest.actions.getWorkflowRun({ ...repo, run_id: id })).data;
  if (run.repository?.id !== REPOSITORY_ID || run.path !== VERIFY || run.event !== 'pull_request') {
    throw new Error(`Run ${id} is not a Policy submission verification of a pull request`);
  }
  if (run.status !== 'completed' || !RESTARTABLE.has(run.conclusion)) {
    throw new Error(`Run ${id} is ${run.status}/${run.conclusion}; only a completed failed or cancelled run can be restarted`);
  }

  // Fork PRs have an empty run.pull_requests, so find the PR by its exact head.
  const open = await github.paginate(github.rest.pulls.list, { ...repo, state: 'open', base: 'main', per_page: 100 });
  const prs = open.filter((p) => p.head.sha === run.head_sha && p.head.ref === run.head_branch
    && (p.head.repo?.id ?? null) === (run.head_repository?.id ?? null));
  if (prs.length !== 1) throw new Error(`Expected exactly one open PR at head ${run.head_sha.slice(0, 8)} (${run.head_branch}); found ${prs.length}. A closed PR or a newer push is not restarted.`);
  const pr = prs[0];

  const siblings = await github.paginate(github.rest.actions.listWorkflowRuns, { ...repo, workflow_id: run.workflow_id,
    head_sha: run.head_sha, event: 'pull_request', per_page: 100 });
  const newer = siblings.filter((r) => r.id > run.id && r.head_branch === run.head_branch);
  if (newer.length) throw new Error(`Run ${id} is not the latest verification of this head; newer: ${newer.map((r) => r.html_url).join(', ')}`);

  // The run's base commit is the one the pull request recorded when the run was created (pr.base.sha is not moved by later pushes to main); the
  // verifier checkout and the workflow file are frozen at it. If main's verification inputs have moved, the re-run would verify against the old rules and the
  // publisher would then refuse its result as stale (publication.js `archive`), or it would repeat the old limits: refuse before using a slot.
  if (!Array.isArray(inputs) || !inputs.length || !inputs.every(p => typeof p === 'string' && p)) throw new Error('The verification inputs list is required');
  const baseSha = pr.base?.sha, mainSha = context.sha;
  if (!SHA.test(baseSha || '') || !SHA.test(mainSha || '')) throw new Error(`Run ${id}: cannot tell which base commit it started from; not restarting`);
  const moved = await changedBetween(github, repo, baseSha, mainSha, [...inputs, ...FROZEN_RUN_PATHS]);
  const inputsMoved = moved.filter(p => under(p, inputs)), workflowMoved = moved.filter(p => !under(p, inputs));
  // Only a moved verification input makes the result unpublishable. A change to the workflow file or the actions alone does not alter the identity, so the re-run
  // is still publishable (the usual recovery after a pure runner fault): warn that it repeats the old limits, and refuse only on an input change.
  if (workflowMoved.length && !inputsMoved.length && !allowStale) {
    core.warning?.(`Run ${id}: ${workflowMoved.length} workflow file(s) changed on main since base ${baseSha.slice(0, 8)} (${workflowMoved.slice(0, 8).join(', ')}); the re-run keeps the old workflow and its limits.`);
  }
  if (inputsMoved.length && !allowStale) {
    const list = inputsMoved.slice(0, 8).join(', ');
    throw new Error(`Run ${id} started from base ${baseSha.slice(0, 8)}; main is ${mainSha.slice(0, 8)} and ${inputsMoved.length} verification input(s) changed since `
      + `(${list}). A re-run reuses the old rules and its result could not be published (stale verification). `
      + `Tell ${pr.user.login}: ${STALE_BASE} Or re-run with allow_stale_base (a ForShor-Rust policy is then verified again under main's rules when it is published).`);
  }
  const note = `Run ${id} (attempt ${run.run_attempt}, ${run.conclusion}) for PR #${pr.number} by ${pr.user.login} at ${run.head_sha.slice(0, 8)}.`;
  if (dryRun) {
    core.notice(`Dry run: would restart. ${note}`);
    await core.summary.addHeading('Restart (dry run)').addRaw(`${note}\n\nNothing was re-run.\n`).write();
    return { restarted: false, pr: pr.number };
  }
  await github.rest.actions.reRunWorkflow({ ...repo, run_id: id });
  core.notice(`Restarted. ${note}`);
  await core.summary.addHeading('Restart').addRaw(`${note}\n\nRe-run by the repository token; the submitter stays ${pr.user.login}.\n`).write();
  return { restarted: true, pr: pr.number };
}

module.exports = { restart, RESTARTABLE, changedBetween };
