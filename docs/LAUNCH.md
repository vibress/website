# Website launch runbook

Status: **candidate verified; public deployment not authorized or activated**.

## Verified evidence (2026-12-01)

Website PR #1 head `0116b284ee9dbc7be9d0c6397e874a4cd55f159f`, run
[46704708159](https://github.com/vibress/website/actions/runs/46704708159):
static and browser jobs passed; all 32 locale/theme/width/prefix cases passed.
Chrome 158.0.8127.36. Eight screenshots (Arabic/English, light/dark,
390px/1440px) were inspected visually; no obvious clipping or overlapping
elements observed. This is not a comprehensive usability or WCAG audit.

Downloaded screenshot artifact 15518345272 SHA-256
`575507c8e3b1deebb18147eb6dceff5a225cc32df9ff7192fab99678c18be02d`.
Static artifact 15515659799 SHA-256
`ced356c0bdc489704a324821bea184bf2f3384b1e440ce226d473696d2008ec9`.
Both matched the published Actions digests. The seven public file Git blob
hashes matched the exact reviewed head; the eighth entry was empty .nojekyll.
These artifacts are review evidence, not inputs to a privileged deployment.
The new workflow requires a fresh check against the selected accepted source.

The following head (008a3a98d808c020998f9858ffe418d9eb2045c4) also passed
static and Chromium QA in run 46705601790. The expanded cross-browser and
admission tests are new; do not claim them verified until their own CI passes.
Run `python3 -B tests/test_publish_gate.py` for synthetic admission checks.
No Pages dispatch or production deployment has been exercised.

## Proposed GitHub Pages deployment (disabled by default)

The manual-only workflow .github/workflows/pages.yml is a prepared publication
path. It must not be activated until the owner has approved the public site,
repository license, and hosting choice. It rejects missing activation,
unprotected refs, other repositories/branches and incorrect expected SHA.
The read-only admission script also requires the independently configured
repository WEBSITE_APPROVED_SHA to match both the input and actual run SHA.
The final environment-gated step additionally requires the environment's
WEBSITE_ENVIRONMENT_APPROVED_SHA to match the same revision.
It runs the existing static and browser checks using a reusable workflow
(the proposed expanded matrix covers Chrome, Firefox and WebKit),
then stages only the public allowlist from the exact source revision. Only
the final deployment job receives Pages and OIDC write permissions. It uses
the same run's Pages artifact and the github-pages environment.
Action refs are pinned to commit SHAs resolved from the official v4 tags.
No automatic publication on push, PR or completion of other workflows.

Before activation:

1. Review and merge the approved website PR; verify CI for the actual main
   commit and complete manual accessibility/launch review. Confirm license.
2. In repository Settings, protect main and verify actual enforcement,
   including required checks/review and restrictions on bypass.
3. Create and verify the github-pages environment with deployment limited
   to main, required authorized reviewer(s) where supported, prevent
   self-review and disable administrator bypass where available. Verify plan
   support; if the required protections cannot be enforced, stop and choose
   another reviewed hosting path. A named environment or ref protection
   flag alone is not proof of the actual rules.
4. In Settings > Pages, choose GitHub Actions as the publishing source.
   Do not select the whole source branch as the public document root.
5. Only after these checks and explicit launch approval, configure repository
   Actions variables WEBSITE_APPROVED_SHA (exact approved main SHA) and
   WEBSITE_PUBLISH_ENABLED (true). Configure WEBSITE_ENVIRONMENT_APPROVED_SHA
   in github-pages to the same exact SHA. Do not define the environment pin
   at repository or organization scope; do not shadow the repository
   variables at environment scope. Restrict settings changes to authorized
   operators. Run Publish reviewed website manually from main with the same
   SHA, and inspect the actual source and protected environment approval.
   Variables are operator-controlled pins, not proof of identity or live
   revocation. Values may be resolved at different workflow stages; cancel
   pending or in-flight runs if approval changes. These checks do not replace
   required human review or protection settings.
6. Verify the actual published URL (expected project URL:
   https://vibress.github.io/website/), HTTPS, English/Arabic navigation,
   assets, links and status. Record the source SHA and deployment result.
   Add the verified website URL to the organization profile only after
   successful launch.

For a custom domain, confirm ownership and verify the domain in GitHub first,
then configure DNS and Pages according to official guidance. Keep HTTPS
enforcement enabled; do not create wildcard DNS. No domain is assumed or
configured here.

To suspend future deployment, disable WEBSITE_PUBLISH_ENABLED, clear both
approved SHA pins, and cancel
pending/in-flight deployments via GitHub. Disabling the switch does not
unpublish the existing site or guarantee cancellation of an in-flight write.
For rollback, prepare a reviewed revert on main, re-run checks and manually
deploy the approved revert SHA; never bypass the gate or rewrite main.

Official references:
- https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site
- https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages
- https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site/verifying-your-custom-domain-for-github-pages

The website launch is separate from Core, Studio, LMS and OCI production
release approval. Do not advertise a GHCR install command or production
certification until the applicable engineering and release gates pass.
