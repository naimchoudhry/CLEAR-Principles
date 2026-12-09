---
kind: process
ticket: PROC-4
approved_by: Naim Choudhry, 9 December 2026
---
Why: the workflow's deployment step, `actions/deploy-pages`, has failed three times with "No artifacts named
"github-pages" were found for this workflow run", straight after the step before it had uploaded that artifact:
once earlier on 6 December 2026, then on 6854bae (run 10, 6 December 2026) and on f297858 (run 16, 7 December
2026). Each time the evidence had passed, and the same commit deployed minutes later with nothing changed: the
first time by re-running the failed job, the other two by a fresh run. So the fault is in the timing between the
upload and the deployment, not in the repository. Each failure needed the owner's sign-in to put right, and the
last two left a failed run on main.

What this changes, in `.github/workflows/site.yml` only:
- The deployment step may fail once without failing the job (`continue-on-error`).
- If it fails, the job waits 60 seconds and tries the deployment once more, in the same run and with the same
  artifact. A second failure fails the job, as a first one did before.
- The environment's URL comes from whichever attempt deployed.

Left as they are:
- The audit job. The evidence still has to pass before anything is published, and a failed deployment is never
  hidden: the first failure still shows on the run as an error note, and two failures still fail it.
- The upload step. The artifact is uploaded once, so the second try can't meet the "Multiple artifacts named
  github-pages" error that re-running the failed job from the run's page gave on 6 December 2026.
- Clauses, contract, evidence, reports and approvals. No fingerprint covers `.github/`, so none goes stale.

Not yet shown:
- That the second try works when the first fails. The fault can't be made to happen on demand, so only the path
  where the first try succeeds can be tested now. Run 11 (6 December 2026) failed on a fresh run with "Deployment
  failed, try again later", and the run after it passed four minutes later, so 60 seconds may prove too short. If
  both tries fail, lengthen the wait with a new delta.
