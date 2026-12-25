'use strict';

// After a PhaseProduct entry is published, re-run the publications that were deferred because they take it as their input
// (pr_publication.js `resumeWaiting`). It never reports on a pull request itself; failures are warnings.
const { resumeWaiting } = require('./pr_publication.js');

module.exports = { resumeWaiting };
