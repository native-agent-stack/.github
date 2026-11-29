# ADR-0047: Promote Noesis, the Mac ecosystem, and AGY convergence

- **Status:** Accepted
- **Date:** 2026-11-29
- **Layer:** Organization governance
- **Evidence Grade:** GitHub default-branch commits and upstream releases
- **GitHub Evidence:** [Noesis upstream map](https://github.com/seathatflowsinourveins/noesis/blob/fffa10b2a87b4d18cac06f4c434167f50096646a/upstream-map.toml), [Mac ecosystem](https://github.com/seathatflowsinourveins/mac-sota-ecosystem/commit/451aab26770f634bfca5e580bfe1667fa8ccab40), [AGY convergence](https://github.com/seathatflowsinourveins/agy-sota-convergence/commit/957be1c4b59e28cf1737bb2d7ff86fa34e0e3ad9)
- **Revisit Trigger:** A peer is archived, its role moves, or Noesis changes its admitted upstreams.

## Context and Problem Statement

ADR-0040 established a two-repository boundary. ADR-0045 and ADR-0046 recorded evidence from additional workspaces. The quant baseline is now archived on GitHub. Its public successor, the Mac workstation ecosystem, and the AGY practice repository each maintain an active main branch with GitHub Actions enabled.

## Decision Outcome

The active tier comprises `.github`, `noesis`, `mac-sota-ecosystem`, and `agy-sota-convergence`. The manifest records the three peer main-branch SHAs. For workspaces with earlier verification results, `evidenceCommitSha` identifies the revision those results cover. The archive retains the original `tier0-quant` baseline SHA and its successor link.

The organization shelf retains 13 pins admitted by Noesis. Noesis rejects the legacy Alpaca adapter, uses the Nautilus IBKR integration, and lists Perspective as a watch. Its dashboard map points to FINOS Workspace and its plugins. The two Noesis-banned analytics packages are excluded from the register.

The workflow standard pins Orca v1.4.282 and AGY CLI 1.5.20. The Orca configuration uses the published setup, archive, and agent startup settings. [Orca configuration at v1.4.282](https://github.com/stablyai/orca/blob/v1.4.282/docs/site/content/docs/model/orca-yaml.mdx) · [AGY CLI release](https://github.com/google-antigravity/antigravity-cli/releases/tag/1.5.20)

## Alternatives Considered

Keeping the three repositories solely in the workspace evidence section would leave consumers of `nextEraActiveTier` pointing at an archived baseline. Replacing historical evidence with current branch heads would attribute earlier checks to unverified revisions.

## Verification Witness

The manifest tests check tier membership, archive continuity, agreement between the active and workspace pins, and removal of the retired register entries. The merge gate checks the retained shelf SHAs against the Markdown register.
