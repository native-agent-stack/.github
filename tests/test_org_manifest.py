from __future__ import annotations

import json
import os
import posixpath
import re
import subprocess
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts import check_upstream_drift, merge_gate


class TestOrgControlPlane(unittest.TestCase):
    def test_next_era_manifest_invariants_and_active_repo_boundary(self) -> None:
        m = json.loads(
            (ROOT / "ECOSYSTEM_ORG_MANIFEST.json").read_text(encoding="utf-8")
        )
        self.assertEqual(m["schemaVersion"], "4.0.0")
        self.assertEqual(m["organization"], "native-agent-stack")
        self.assertEqual(m["studyWallDate"], "2026-10-15")
        self.assertLessEqual(m["executionFirewall"]["maxInitialStopPctAdr0022"], 2.0)
        self.assertTrue(m["executionFirewall"]["liveCapitalHardRefused"])

        repos = m["repositories"]
        active = repos["nextEraActiveTier"]
        archived = repos["archivedLegacyTier"]
        wpe = m["workspacePracticeEcosystem"]

        promoted = {"noesis", "mac-sota-ecosystem", "agy-sota-convergence"}
        self.assertEqual(set(active), {".github", *promoted})
        self.assertTrue(set(active).isdisjoint(archived))
        for name, repo in active.items():
            owner = (
                "native-agent-stack" if name == ".github" else "seathatflowsinourveins"
            )
            self.assertEqual(repo["url"], f"https://github.com/{owner}/{name}")
            self.assertEqual(repo["visibility"], "public")
            self.assertIs(repo["actionsEnabled"], True)
            if name in promoted:
                self.assertRegex(repo["commitSha"], r"^[0-9a-f]{40}$")
                self.assertEqual(repo["commitSha"], wpe[name]["commitSha"])
        baseline = archived["tier0-quant"]
        self.assertEqual(baseline["visibility"], "archived_private")
        self.assertEqual(baseline["supersededOnGithubBy"], active["noesis"]["url"])
        self.assertEqual(baseline["baselineSha"], wpe["tier0-quant"]["baselineSha"])
        self.assertEqual(len(archived), 22)
        for name, meta in archived.items():
            self.assertTrue(meta.get("archived"), msg=f"{name} must have archived=true")
            self.assertFalse(
                meta.get("actionsEnabled", True), msg=f"{name} must disable actions"
            )

        frp = m["fullResolutionBackbonePolicy"]
        self.assertTrue(frp["fullResolutionVerified"])
        self.assertFalse(frp["allowSilentFallback"])
        self.assertEqual(frp["residualFallbacksCount"], 0)
        self.assertEqual(frp["requiredEnginesCount"], 9)
        self.assertTrue(frp["rtx4090CudaRequired"])

        tlg = m["terminalLandscapeGovernance"]
        self.assertTrue(
            set(tlg["paperOnlySanctionedPorts"]).isdisjoint(
                set(tlg["liveProtectedRefusedPorts"])
            )
        )
        self.assertTrue(tlg["publicCiOnlyApiSecretFirewall"])

        chart = tlg["chartAssetDualProvenance"]
        self.assertEqual(chart["upstreamShelfPinVersion"], "5.3.0")
        self.assertEqual(chart["upstreamShelfCommitPrefix"], "c29c51e1")
        self.assertEqual(chart["cooledUpstreamCandidateVersion"], "5.4.0")
        self.assertEqual(chart["cooledUpstreamCandidateCommitPrefix"], "09f8159f")

        self.assertIn("2.36.0", m["peerHarnesses"]["P0_antigravity"])
        self.assertIn("CLI 1.6.0", m["peerHarnesses"]["P0_antigravity"])
        self.assertIn("skillevaluator 1.4.0", m["peerHarnesses"]["P0_antigravity"])
        self.assertNotIn("P3_deepseek_harness", m["peerHarnesses"])
        p4_orca = m["peerHarnesses"]["P4_orca_cockpit"]
        self.assertIn("v1.4.314", p4_orca)
        self.assertIn("18 local Mac repos", p4_orca)
        self.assertNotIn("sota-research-convergence", p4_orca)
        self.assertNotIn("tier0-quant", p4_orca)

    def test_adr_catalog_and_merge_gate_pass(self) -> None:
        r = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "merge_gate.py")],
            check=False,
            capture_output=True,
            text=True,
        )
        self.assertEqual(r.returncode, 0, msg=r.stderr or r.stdout)

    def test_scheduled_ci_and_reusable_gates_fail_closed(self) -> None:
        ci_txt = (ROOT / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")
        self.assertIn("schedule:", ci_txt)
        self.assertIn("gitleaks dir --redact", ci_txt)
        self.assertIn("gitleaks git --redact", ci_txt)
        self.assertNotIn("gitleaks detect --no-git", ci_txt)
        self.assertIn("--strict-collection --offline", ci_txt)
        self.assertIn("merge_gate.py --agy-policy", ci_txt)
        self.assertIn("check_upstream_drift.py --check-parity", ci_txt)
        self.assertIn(
            "94b33791f48cd54ab35ad673a443a5c001d3e6d87effeaba9899070b700d45f3", ci_txt
        )

        sota_gate_txt = (
            ROOT / ".github" / "workflows" / "reusable-sota-gate.yml"
        ).read_text(encoding="utf-8")
        self.assertIn(
            "actions/setup-python@6d4fd22b20465ccc0f7354476588e8df7c9ca0e0",
            sota_gate_txt,
        )
        self.assertIn("python-version: ${{ inputs.python-version }}", sota_gate_txt)
        self.assertIn('if [ "$CHECKS_RUN" -lt 4 ]', sota_gate_txt)
        self.assertIn("Ran [1-9][0-9]* tests? in ", sota_gate_txt)
        self.assertIn("grep -Eq '^OK$'", sota_gate_txt)
        self.assertIn("missing architecture_catalog.py", sota_gate_txt)
        self.assertIn("missing scripts/merge_gate.py", sota_gate_txt)

        maint_txt = (
            ROOT / ".github" / "workflows" / "reusable-sota-lane-maintenance.yml"
        ).read_text(encoding="utf-8")
        self.assertNotIn('echo "Maintaining SOTA lane-kind=${{ inputs.', maint_txt)
        self.assertIn('if [ "$CHECKS_RUN" -lt 4 ]', maint_txt)
        self.assertIn("Ran [1-9][0-9]* tests? in ", maint_txt)
        self.assertIn("grep -Eq '^OK$'", maint_txt)
        self.assertIn("missing architecture_catalog.py", maint_txt)
        self.assertIn("missing scripts/merge_gate.py", maint_txt)
        self.assertIn("gitleaks git --redact", maint_txt)
        self.assertIn("gitleaks dir --redact", maint_txt)

    def test_upstream_md_free_of_retired_wrappers_and_updated_pins(self) -> None:
        upstream_txt = (ROOT / "UPSTREAM.md").read_text(encoding="utf-8")
        for retired in (
            "oh-my-claudecode",
            "oh-my-codex",
            "oh-my-openagent",
            "oh-my-pi",
            "agent-orchestrator",
            "antigravity-sdk",
            "beads",
            "hcom",
            "RD-Agent",
        ):
            self.assertNotIn(retired, upstream_txt)
        with (ROOT / "upstream-map.toml").open("rb") as source:
            shelf = tomllib.load(source)["shelf_pins"]
        for retired in (
            "quantstats",
            "vectorbt",
            "nautilus-alpaca",
            "ib_async",
            "perspective",
        ):
            self.assertNotIn(retired, shelf)
            self.assertNotIn(f"| `{retired}` |", upstream_txt)
        self.assertNotIn("| `openbb-workspace-backend` |", upstream_txt)
        self.assertIn("| `orca` | `v1.4.314` | MIT |", upstream_txt)
        self.assertIn("| `agy` | `1.6.0` | Proprietary |", upstream_txt)
        self.assertIn("| `zensical` | `v0.1.4` | MIT |", upstream_txt)
        self.assertIn(
            "| `actions/setup-python` | `6d4fd22b20465ccc0f7354476588e8df7c9ca0e0` | MIT |",
            upstream_txt,
        )

        catalog_bytes = (ROOT / "docs" / "adr" / "CATALOG.md").read_bytes()
        self.assertNotIn(
            b"\r", catalog_bytes, msg="docs/adr/CATALOG.md must use LF line endings"
        )

    def test_archived_repos_retain_distinct_immutable_shas(self) -> None:
        m = json.loads(
            (ROOT / "ECOSYSTEM_ORG_MANIFEST.json").read_text(encoding="utf-8")
        )
        baseline_sha = m["workspacePracticeEcosystem"]["tier0-quant"]["baselineSha"]
        self.assertEqual(baseline_sha, "8737f2ac31f0320b42eb45bed80ca2e2720ce152")
        archived = m["repositories"]["archivedLegacyTier"]
        shas: list[str] = []
        for name, meta in archived.items():
            sha = str(meta.get("baselineSha", ""))
            self.assertRegex(
                sha, r"^[0-9a-f]{40}$", msg=f"{name} missing 40-char baselineSha"
            )
            shas.append(sha)
        self.assertEqual(
            len(set(shas)),
            len(shas),
            msg="Archived repos must have distinct final SHAs",
        )

    def test_workspace_practice_ecosystem_and_adr0045_parity(self) -> None:
        m = json.loads(
            (ROOT / "ECOSYSTEM_ORG_MANIFEST.json").read_text(encoding="utf-8")
        )
        self.assertGreaterEqual(int(m["adrGovernance"]["adrCount"]), 46)
        adr45 = (
            ROOT
            / "docs"
            / "adr"
            / "ADR-0045-sota-agy-practice-ecosystem-and-github-workflow-convergence.md"
        )
        self.assertTrue(adr45.is_file(), msg="ADR-0045 must exist")
        adr46 = (
            ROOT
            / "docs"
            / "adr"
            / "ADR-0046-wave3-multi-runtime-cognitive-stack-trading-incentives-options-design-and-org-sync.md"
        )
        self.assertTrue(adr46.is_file(), msg="ADR-0046 must exist")

        profile_txt = (ROOT / "profile" / "README.md").read_text(encoding="utf-8")
        self.assertIn("`47` MADR 4.0 ADRs", profile_txt)
        self.assertIn("workspacePracticeEcosystem", profile_txt)
        self.assertIn("v3.3.13", profile_txt)
        self.assertIn("td-studio", profile_txt)
        self.assertIn("ADR-0006", profile_txt)

        wpe = m.get("workspacePracticeEcosystem")
        self.assertIsInstance(wpe, dict)
        agy = wpe["agy-sota-convergence"]
        self.assertEqual(
            agy["url"], "https://github.com/seathatflowsinourveins/agy-sota-convergence"
        )
        self.assertEqual(agy["visibility"], "public")
        self.assertEqual(agy["version"], "3.4.6")
        self.assertEqual(agy["commitSha"], "d4340680d3a5a6bebf821a4a8ccce162cf95bd3a")
        self.assertEqual(
            agy["manifestSha256"],
            "8adac2f6bac27a04eb293a6ec2a1ac7eea34b047bdf3773e505374c794729dfa",
        )
        self.assertEqual(
            agy["manifestFileSha256"],
            "3abe4af4e9f686857d29cbee1b8df1440696c825cb8d85da5b15db5e132ff972",
        )
        self.assertIn("50509676290", agy["liveCiRuns"]["sotaConvergenceGates"])
        self.assertIn("50509675938", agy["liveCiRuns"]["sotaDocsPortalBuild"])
        self.assertEqual(
            agy["wave24Sentinels"]["commitSha"],
            "79942842763a9f0ced12e4bbd50dedcac01c3071",
        )
        self.assertEqual(agy["wave24Sentinels"]["dirty"], 0)
        self.assertEqual(agy["wave24Sentinels"]["noesisTerminals"], 4)
        self.assertEqual(agy["wave24Sentinels"]["orphanedCount"], 0)
        self.assertEqual(agy["trackedFiles"], 114)
        self.assertEqual(agy["manifestGates"], "18/18")
        self.assertEqual(agy["checkScriptGates"], "15/15")
        self.assertTrue(agy["checkScriptReadOnlySandboxSafe"])
        self.assertEqual(agy["unittestCount"], 272)
        self.assertEqual(agy["cycle4XerjEcosystemAuditStatus"], "PASS")
        self.assertEqual(agy["cycle2AdversarialGateStatus"], "PASS_WITH_FINDINGS")
        self.assertEqual(
            agy["cycle2AdversarialGateRunId"], "537fb7c3-edbc-4f67-8dd4-3333143517bf"
        )
        self.assertEqual(agy["upstreamSpdxWinners"], "65/65")
        self.assertEqual(agy["skillEvaluatorTier1"], "4/4 Grade A 100.0/100")
        self.assertEqual(agy["zensicalPortalPages"], 25)
        plugin_pack = agy["agyPluginPack"]
        self.assertEqual(plugin_pack["path"], "plugins/agy-sota-practice")
        self.assertEqual(plugin_pack["files"], 27)
        self.assertFalse(plugin_pack["optInHooksEnabled"])
        self.assertFalse(plugin_pack["idleRulesAgentsMd"])
        self.assertEqual(plugin_pack["byteParitySyncedFiles"], "8/8")

        self.assertEqual(wpe["noesis"]["visibility"], "public")
        mac = wpe["mac-sota-ecosystem"]
        self.assertEqual(mac["visibility"], "public")
        self.assertEqual(mac["commitSha"], "8f77af102c0d0e14afd903d30426e430aaa9be71")
        self.assertIn("50519769991", mac["liveCiRuns"]["ci"])
        self.assertTrue(mac["shaPinningRequired"])
        self.assertEqual(
            wpe["noesis"]["commitSha"], "64cc0380d2064622d594e5c30cc5ee0cd681f8c6"
        )
        active = m["repositories"]["nextEraActiveTier"]
        for peer in ("noesis", "mac-sota-ecosystem", "agy-sota-convergence"):
            self.assertEqual(active[peer]["commitSha"], wpe[peer]["commitSha"])
        self.assertEqual(
            wpe["noesis"]["riskPySha256"],
            "ad8071dcd4196c4c529c02107114ebfdda6692bc9d7c220031f1b19ea3e4d847",
        )
        self.assertIn("50532797368", wpe["noesis"]["liveCiRuns"]["pushOnMain"])
        self.assertIn("50532797438", wpe["noesis"]["liveCiRuns"]["tier0SotaSecurity"])
        self.assertIn("inspect_scout", wpe["noesis"]["dec2026StarredReposConvergence"])
        self.assertIn("orca-plugins", wpe["noesis"]["dec2026StarredReposConvergence"])
        cr = wpe["compounding-research"]
        self.assertEqual(cr["visibility"], "public")
        self.assertEqual(cr["commitSha"], "83404715ca1e371786ef33ce8ac48eb0c55a8107")
        self.assertEqual(cr["adrCount"], 10)
        self.assertEqual(cr["checkScriptGates"], "13/13")
        self.assertEqual(cr["pytestSummary"], "416 passed, 6 skipped, 0 deselected")
        self.assertIn("46624720778", cr["liveCiRuns"]["convergenceGovernanceCi"])
        self.assertIn("46624721567", cr["liveCiRuns"]["tier0CrossOrgSecurityGate"])
        wj = wpe["waveJNoesisAtelierSeal"]
        self.assertEqual(
            wj["controlPlane"]["commitSha"], "9e5390cc65b294e32a94866ca22e39387bade854"
        )
        for sha in [
            *wj["repositories"].values(),
            wj["airGappedLocalVaults"]["ai-systems-lab"],
            wj["airGappedLocalVaults"]["systems-design-lab"],
            wj["airGappedLocalVaults"]["Personal/studio"],
        ]:
            self.assertRegex(sha, r"^[0-9a-f]{40}$")
        src = wpe["sota-research-convergence"]
        self.assertEqual(src["visibility"], "archived_private")
        self.assertEqual(src["commitSha"], "3f4f7fb3ef8e40eb654991a1269d9a17c85e6e5f")
        self.assertIn("83404715", src["role"])
        self.assertEqual(
            src["manifestSha256"],
            "844bf8f2d33954387f2fb35994dee6061d534a3806a1d077577cae6eb912c3a0",
        )
        self.assertEqual(src["adrCount"], 8)
        self.assertEqual(src["activeWinners"], 52)
        self.assertEqual(src["srcLoc"], 1197)
        self.assertEqual(src["pytestCount"], 395)
        self.assertEqual(src["marimoNotebooksStrict"], "3/3")
        self.assertEqual(src["invariantTestsCount"], 14)
        self.assertTrue(src["checkScriptReadOnlySandboxSafe"])
        self.assertEqual(src["codexAuditRunId"], "14e272f7-27e0-4ce9-9f71-a1b4d37de079")
        td = wpe["td-studio"]
        self.assertEqual(td["visibility"], "local_private")
        self.assertEqual(td["commitSha"], "b7b5ed443c83372cc7ba2512f5f8267fe9f88dc7")
        self.assertEqual(
            td["wipCheckpointSha"], "81221cd8a9a09f2472e75a35297bc9955a139738"
        )
        self.assertEqual(td["skillsCount"], 23)
        self.assertEqual(td["offlineTests"], "409 + 179")
        self.assertEqual(td["cleanWorktreePytestPassed"], 444)
        self.assertTrue(td["cbmIndexed"])
        self.assertEqual(td["cbmNodes"], 8883)
        self.assertEqual(td["cbmEdges"], 25489)
        self.assertEqual(
            td["codexSentinelAutomationId"], "7fedd4da-74c4-4bef-b8a6-f4f8bd110ed6"
        )
        self.assertEqual(
            td["codexSentinelRunId"], "ff323b01-7640-4846-9449-9b14e9e8cdfb"
        )
        self.assertEqual(
            td["structuredChatLeadSessionId"], "2bd81276-eb8b-4245-963e-55195dd47283"
        )
        self.assertEqual(td["staleWorktreesPruned"], 14)
        self.assertEqual(
            wpe["siblingHardenedLabs"],
            {
                "ai-systems-lab": "38b4097a4def202c49d1db21a6fb97e7c3afdd3a",
                "systems-design-lab": "91731793c4c468818f9949f3693badf8b81f6cdb",
                "Personal/studio": "fbb862c5616119dfdf75ec722cc66c996d63ba9e",
                "td-studio": "b7b5ed443c83372cc7ba2512f5f8267fe9f88dc7",
            },
        )
        ro_proof = wpe["siblingHardenedLabsRoProof"]
        self.assertEqual(
            ro_proof["ai-systems-lab"]["commitSha"],
            "a668a0f6cd06f7f7694627db0d0add6567f70e34",
        )
        self.assertEqual(
            ro_proof["ai-systems-lab"]["codexSentinelRun2Id"],
            "83472691-e988-49bc-a417-fd14a60fda54",
        )
        self.assertEqual(ro_proof["ai-systems-lab"]["roCheckRc"], 0)
        self.assertEqual(ro_proof["ai-systems-lab"]["zizmorRc"], 0)
        self.assertEqual(ro_proof["ai-systems-lab"]["actionlintRc"], 0)
        self.assertEqual(
            ro_proof["systems-design-lab"]["commitSha"],
            "2b558b5272222dd2c2fb038e0615fc2735d9425e",
        )
        self.assertEqual(
            ro_proof["systems-design-lab"]["codexSentinelRun2Id"],
            "01230c45-445a-44ba-a5b3-36b2efcf224e",
        )
        self.assertEqual(ro_proof["systems-design-lab"]["roCheckRc"], 0)
        self.assertEqual(ro_proof["systems-design-lab"]["zizmorRc"], 0)
        self.assertEqual(ro_proof["systems-design-lab"]["actionlintRc"], 0)
        self.assertEqual(
            ro_proof["Personal/studio"]["commitSha"],
            "ecd0fc3c08d0b8ec95b941af8c115d74a4b0e046",
        )
        self.assertEqual(
            ro_proof["Personal/studio"]["codexSentinelRun2Id"],
            "4a7189fd-a575-4709-86bf-c6f32dde44e7",
        )
        self.assertEqual(ro_proof["Personal/studio"]["roCheckRc"], 0)
        self.assertEqual(ro_proof["Personal/studio"]["zizmorRc"], 0)
        self.assertEqual(ro_proof["Personal/studio"]["actionlintRc"], 0)
        w24_labs = wpe["siblingHardenedLabsWave24"]
        self.assertEqual(
            w24_labs["ai-systems-lab"]["commitSha"],
            "47f8528b0123894271324e1f7b0ab26c5aaf0207",
        )
        self.assertEqual(w24_labs["ai-systems-lab"]["pytestPassed"], 10)
        self.assertEqual(
            w24_labs["systems-design-lab"]["commitSha"],
            "e8dd9a2cc0490533410270cb087405424524072c",
        )
        self.assertEqual(w24_labs["systems-design-lab"]["pytestPassed"], 10)
        self.assertEqual(
            w24_labs["Personal/studio"]["commitSha"],
            "63f9daccbee94e58420810edf3d2f144f31199d0",
        )
        self.assertEqual(w24_labs["Personal/studio"]["pytestPassed"], 17)
        self.assertEqual(wpe["tier0-quant"]["visibility"], "archived_private")
        std = wpe["githubSotaWorkflowStandard"]
        self.assertIn("reusable-agy-sota-practice.yml", std["reusableWorkflows"])
        self.assertIn("reusable-multi-model-review.yml", std["reusableWorkflows"])
        self.assertIn(
            "a0aec960f8e7f7f2a0335a089fb53d28a4bedeab", std["runnerHardening"]
        )
        self.assertEqual(std["gitleaksPin"], "v8.30.1")
        self.assertEqual(std["zizmorPin"], "v1.33.1")
        self.assertEqual(std["zensicalPin"], "0.1.4")
        self.assertEqual(std["skillEvaluatorPin"], "1.4.0")
        self.assertEqual(std["orcaPin"], "v1.4.314")
        self.assertEqual(std["agyCliPin"], "1.6.0")
        self.assertEqual(std["orcaLicense"], "MIT")
        self.assertRegex(str(std["zizmorLinuxX64Sha256"]), r"^[0-9a-f]{64}$")

    def test_reusable_agy_sota_practice_and_org_hygiene(self) -> None:
        wf = ROOT / ".github" / "workflows" / "reusable-agy-sota-practice.yml"
        self.assertTrue(wf.is_file())
        wf_txt = wf.read_text(encoding="utf-8")
        self.assertIn("workflow_call:", wf_txt)
        self.assertIn("permissions: {}", wf_txt)
        self.assertIn(
            "step-security/harden-runner@a0aec960f8e7f7f2a0335a089fb53d28a4bedeab",
            wf_txt,
        )
        self.assertIn(
            "3e6a301c7a820a2501915f5a9de8c0486da82bdec7965f068477538a98743d43", wf_txt
        )
        self.assertIn(
            "551f6fc83ea457d62a0d98237cbad105af8d557003051f41f3e7ca7b3f2470eb", wf_txt
        )
        self.assertIn("gemini[-_ ]pro[-_ ]orchestrator[-_ ]argon", wf_txt)
        self.assertIn('root / "plugins"', wf_txt)
        self.assertIn("_extract_workflow_jobs", wf_txt)
        self.assertIn("_first_step_has_unconditional_harden_runner", wf_txt)
        self.assertNotIn("check-retiring-models", wf_txt)
        self.assertNotIn("require-harden-runner", wf_txt)
        self.assertNotIn('target.name == "reusable-agy-sota-practice.yml"', wf_txt)
        self.assertNotIn("native-agent-stack/.github/", wf_txt)
        self.assertIn("--strict-collection --offline", wf_txt)

        for wf_file in sorted((ROOT / ".github" / "workflows").glob("*.yml")):
            self.assertIn(
                "step-security/harden-runner@a0aec960f8e7f7f2a0335a089fb53d28a4bedeab",
                wf_file.read_text(encoding="utf-8"),
                msg=f"{wf_file.name} must pin harden-runner v2.24.0",
            )

        for gov in (
            ROOT / ".github" / "CODEOWNERS",
            ROOT / ".github" / "dependabot.yml",
            ROOT / ".github" / "pull_request_template.md",
        ):
            self.assertTrue(gov.is_file(), msg=f"Missing {gov.name}")

        agents_md = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
        self.assertLessEqual(len(agents_md.splitlines()), 45)
        self.assertLessEqual(len(agents_md), 1600)
        self.assertNotRegex(agents_md, r"<!--.*?-->")

        gemini_md = ROOT / "GEMINI.md"
        self.assertTrue(gemini_md.is_symlink())
        self.assertEqual(gemini_md.resolve(), (ROOT / "AGENTS.md").resolve())

        rule_path = ROOT / ".agents" / "rules" / "org-control-plane.md"
        self.assertTrue(rule_path.is_file())
        rule_bytes = rule_path.read_bytes()
        self.assertLessEqual(len(rule_bytes), 24000)
        rule_txt = rule_bytes.decode("utf-8")
        self.assertRegex(
            rule_txt, r"(?m)^trigger:\s*(always_on|glob|model_decision|manual)$"
        )
        self.assertNotRegex(rule_txt, r"<!--.*?-->")

        orca_txt = (ROOT / "orca.yaml").read_text(encoding="utf-8")
        self.assertIn("setupAgentStartupPolicy: wait-for-setup", orca_txt)
        self.assertIn("setup:", orca_txt)
        self.assertIn("archive:", orca_txt)
        self.assertNotIn("defaultTabs", orca_txt)
        self.assertNotIn("|| true", orca_txt)
        self.assertEqual(merge_gate._verify_orca_and_gemini(ROOT), [])

    def test_merge_gate_hardening_invariants(self) -> None:
        # 1. Remote native-agent-stack/.github/ workflow uses must require 40-char SHA pinning.
        bad_uses = "jobs:\n  call:\n    uses: native-agent-stack/.github/.github/workflows/ci.yml@main\n"
        errs = merge_gate._validate_workflow_uses(
            ".github/workflows/test.yml", bad_uses
        )
        self.assertEqual(len(errs), 1)
        self.assertIn("unpinned GitHub Action", errs[0])

        good_uses = (
            "jobs:\n  call:\n    uses: native-agent-stack/.github/.github/workflows/ci.yml@"
            + "a" * 40
            + "\n"
        )
        self.assertEqual(
            merge_gate._validate_workflow_uses(".github/workflows/test.yml", good_uses),
            [],
        )
        self.assertEqual(
            merge_gate._validate_workflow_uses(
                ".github/workflows/test.yml", "uses: ./local\n"
            ),
            [],
        )

        # 2. Enforce ADR-0023 shelf parity completely in-memory (Seatbelt RO safe: 0 disk writes).
        tmp = Path("/virtual-dot-github-test")
        files: dict[Path, str] = {
            tmp / "UPSTREAM.md": "# upstream\n",
            tmp / "scripts" / "dummy.py": "",
        }
        orig_is_file = Path.is_file
        orig_read_text = Path.read_text

        def fake_is_file(self_p: Path) -> bool:
            if self_p in files:
                return True
            if self_p.is_relative_to(tmp) or self_p.is_relative_to(
                Path("/virtual-empty-home")
            ):
                return False
            return orig_is_file(self_p)

        def fake_read_text(
            self_p: Path, encoding: str | None = None, errors: str | None = None
        ) -> str:
            if self_p in files:
                return files[self_p]
            return orig_read_text(self_p, encoding=encoding, errors=errors)

        with (
            mock.patch.object(Path, "is_file", fake_is_file),
            mock.patch.object(Path, "read_text", fake_read_text),
            mock.patch.dict(os.environ, {"HOME": "/virtual-empty-home"}, clear=False),
        ):
            bad_pins = "\n".join(
                [
                    "[areas]",
                    '"scripts/dummy.py" = { upstream = "x" }',
                    "[shelf_pins]",
                    *[f'"pkg{i}" = "{"a" * 39}{i % 10}"' for i in range(12)],
                    '"badpkg" = "v1.2.3"',
                ]
            )
            files[tmp / "upstream-map.toml"] = bad_pins
            pin_errs = merge_gate._verify_adr0023_hard_upstream_rule(tmp)
            self.assertTrue(any("non-40-hex SHA" in e for e in pin_errs))

            # Missing UPSTREAM.md parity & unavailable PINS.md must fail closed even without REQUIRE_UPSTREAM_PINS=1.
            valid_shas = [f"{i:040x}" for i in range(1, 14)]
            good_pins = "\n".join(
                [
                    "[areas]",
                    '"scripts/dummy.py" = { upstream = "x" }',
                    "[shelf_pins]",
                    *[
                        f'"pkg{i}" = "{sha}"'
                        for i, sha in enumerate(valid_shas, start=1)
                    ],
                ]
            )
            files[tmp / "upstream-map.toml"] = good_pins.rsplit("\n", 1)[0]
            too_few = merge_gate._verify_adr0023_hard_upstream_rule(tmp)
            self.assertTrue(any("at least 13 core pins" in error for error in too_few))
            files[tmp / "upstream-map.toml"] = good_pins
            unverified_errs = merge_gate._verify_adr0023_hard_upstream_rule(tmp)
            self.assertEqual(len(unverified_errs), 13)
            self.assertTrue(
                all("missing from UPSTREAM.md" in e for e in unverified_errs)
            )

            # Swapped/unpaired name and SHA in PINS.md must fail closed even if both strings appear separately.
            unpaired_pins_md = tmp / "PINS_UNPAIRED.md"
            files[unpaired_pins_md] = "\n".join(
                [
                    *[f"pkg{i}" for i in range(1, 14)],
                    *valid_shas,
                ]
            )
            unpaired_errs = merge_gate._verify_adr0023_hard_upstream_rule(
                tmp, pins_file=unpaired_pins_md
            )
            self.assertEqual(len(unpaired_errs), 13)

            # Valid 13 hex pins must still check PINS.md even when GITHUB_ACTIONS=true!
            empty_pins_md = tmp / "PINS.md"
            files[empty_pins_md] = "# empty\n"
            with mock.patch.dict(os.environ, {"GITHUB_ACTIONS": "true"}):
                ci_errs = merge_gate._verify_adr0023_hard_upstream_rule(
                    tmp, pins_file=empty_pins_md
                )
            self.assertEqual(len(ci_errs), 13)

            # Matching UPSTREAM.md rows verify local parity (shelf_verified=False without PINS.md, True with PINS.md).
            files[tmp / "UPSTREAM.md"] = "\n".join(
                [
                    f"| `pkg{i}` | `{sha}` | MIT | https://example.invalid | 2026-11-29 | pin | upstream |"
                    for i, sha in enumerate(valid_shas, start=1)
                ]
            )
            local_errs, local_shelf = merge_gate._verify_adr0023_with_shelf_status(tmp)
            self.assertEqual(local_errs, [])
            self.assertFalse(local_shelf)

            good_pins_md = tmp / "PINS_GOOD.md"
            files[good_pins_md] = "\n".join(
                [f"- pkg{i} {sha}" for i, sha in enumerate(valid_shas, start=1)]
            )
            shelf_errs, full_shelf = merge_gate._verify_adr0023_with_shelf_status(
                tmp, pins_file=good_pins_md
            )
            self.assertEqual(shelf_errs, [])
            self.assertTrue(full_shelf)

            # 0-byte UPSTREAM.md must fail closed (never report parity).
            files[tmp / "UPSTREAM.md"] = ""
            empty_up_errs, empty_shelf = merge_gate._verify_adr0023_with_shelf_status(
                tmp
            )
            self.assertFalse(empty_shelf)
            self.assertTrue(any("empty" in e for e in empty_up_errs))
            self.assertTrue(any("missing from UPSTREAM.md" in e for e in empty_up_errs))

    def test_broker_port_firewall_and_orca_and_agy_policy_invariants(self) -> None:
        # Construct forbidden ports dynamically so this test file never triggers literal port scans.
        for port in ("4001", "7496", "8796", "8798"):
            self.assertTrue(
                merge_gate._check_forbidden_broker_ports(
                    "src/client.py", f"url = '127.0.0.1:{port}'\n"
                )
            )
            self.assertTrue(
                merge_gate._check_forbidden_broker_ports(
                    "compose.yml", f'ports:\n  - "{port}:{port}"\n'
                )
            )
            self.assertTrue(
                merge_gate._check_forbidden_broker_ports(
                    ".github/workflows/ci.yml", f"run: app --port {port}\n"
                )
            )
            self.assertEqual(
                merge_gate._check_forbidden_broker_ports(
                    "README.md",
                    f"- Live broker endpoints (:{port}) are hard-refused.\n",
                ),
                [],
            )
            self.assertEqual(
                merge_gate._check_forbidden_broker_ports(
                    "docs/adr/ADR-0005-paper.md",
                    f"1. Live IBKR ports (`{port}`) are hard-refused.\n",
                ),
                [],
            )
            self.assertTrue(
                merge_gate._check_forbidden_broker_ports(
                    "README.md", f"curl http://127.0.0.1:{port}/health\n"
                )
            )

        # P3: Orca YAML parser must reject duplicate keys and non-string script entries.
        dup_top = (
            "setupAgentStartupPolicy: wait-for-setup\n"
            "setupAgentStartupPolicy: start-immediately\n"
            "scripts:\n  setup: echo ok\n  archive: echo clean\n"
        )
        self.assertTrue(
            any(
                "duplicate top-level key" in e
                for e in merge_gate._validate_orca_yaml_text(dup_top)
            )
        )

        dup_script = (
            "setupAgentStartupPolicy: wait-for-setup\n"
            "scripts:\n  setup: echo 1\n  setup: echo 2\n  archive: echo clean\n"
        )
        self.assertTrue(
            any(
                "duplicate scripts key" in e
                for e in merge_gate._validate_orca_yaml_text(dup_script)
            )
        )

        nested_script = (
            "setupAgentStartupPolicy: wait-for-setup\n"
            "scripts:\n  setup:\n    nested: true\n  archive: echo clean\n"
        )
        self.assertTrue(
            any(
                "must be a YAML string" in e
                for e in merge_gate._validate_orca_yaml_text(nested_script)
            )
        )

        int_script = (
            "setupAgentStartupPolicy: wait-for-setup\n"
            "scripts:\n  setup: 123\n  archive: echo clean\n"
        )
        self.assertTrue(
            any(
                "must be a YAML string" in e
                for e in merge_gate._validate_orca_yaml_text(int_script)
            )
        )

        bool_script = (
            "setupAgentStartupPolicy: wait-for-setup\n"
            "scripts:\n  setup: true\n  archive: echo clean\n"
        )
        self.assertTrue(
            any(
                "must be a YAML string" in e
                for e in merge_gate._validate_orca_yaml_text(bool_script)
            )
        )

        block_script = (
            "setupAgentStartupPolicy: wait-for-setup\n"
            "scripts:\n  setup: |\n    python3 -V\n  archive: echo clean\n"
        )
        self.assertEqual(merge_gate._validate_orca_yaml_text(block_script), [])

        # P1: First step must be unconditional non-continue-on-error SHA-pinned step-security/harden-runner;
        # YAML parser must handle flow steps, compact sequences, permissions: {}, and ignore symlinks.
        cond_job = (
            "  runs-on: ubuntu-24.04\n"
            "  steps:\n"
            "    - name: Harden\n"
            "      if: always()\n"
            "      uses: step-security/harden-runner@" + "a" * 40 + "\n"
        )
        self.assertFalse(
            merge_gate._first_step_has_unconditional_harden_runner(cond_job)
        )

        coe_job = (
            "  runs-on: ubuntu-24.04\n"
            "  steps:\n"
            "    - { uses: 'step-security/harden-runner@"
            + "a" * 40
            + "', continue-on-error: true }\n"
        )
        self.assertFalse(
            merge_gate._first_step_has_unconditional_harden_runner(coe_job)
        )

        flow_good_job = (
            "  runs-on: [ubuntu-24.04]\n"
            "  steps:\n"
            '  - uses: "step-security/harden-runner@' + "a" * 40 + '"\n'
            "    continue-on-error: false\n"
        )
        self.assertTrue(
            merge_gate._first_step_has_unconditional_harden_runner(flow_good_job)
        )

        # Quoted first key in a step must be parsed as a step mapping, and trailing unparsed tokens rejected.
        quoted_key_wf = (
            "name: qk\n"
            "on: push\n"
            "permissions: {}\n"
            "jobs:\n"
            "  t:\n"
            "    runs-on: ubuntu-24.04\n"
            "    steps:\n"
            "      - uses: step-security/harden-runner@" + "a" * 40 + "\n"
            '      - "uses": actions/checkout@v4\n'
        )
        self.assertTrue(
            any(
                "unpinned GitHub Action" in e
                for e in merge_gate._validate_workflow_uses("q.yml", quoted_key_wf)
            )
        )
        bad_trailing = "name: t\n  stray_indented: 1\n"
        with self.assertRaises(ValueError):
            merge_gate._parse_yaml_doc(bad_trailing)

        # Unreadable subtree during os.walk must be recorded fail-closed.
        walk_errs: list[str] = []

        def fake_err_walk(p: Path, followlinks: bool = False, onerror: object = None):
            if callable(onerror):
                onerror(
                    PermissionError(
                        13, "Permission denied", str(Path(p) / "secret-dir")
                    )
                )
            return iter([])

        with (
            mock.patch.object(Path, "is_dir", return_value=True),
            mock.patch.object(Path, "is_symlink", return_value=False),
            mock.patch.object(os, "walk", fake_err_walk),
        ):
            merge_gate._iter_regular_files(Path("/virtual-unreadable"), walk_errs)
        self.assertTrue(any("unreadable directory" in e for e in walk_errs))

        # Top-level permissions: {} and symlink-skipping in retiring-model scan (in-memory Seatbelt safe).
        wf_root = Path("/virtual-wf-test")
        bad_wf = wf_root / ".github" / "workflows" / "bad.yml"
        sym_md = wf_root / ".agents" / "symlinked-outside.md"
        sym_wf = wf_root / ".github" / "workflows" / "link.yml"
        wf_txt = (
            "name: bad\n"
            "on: push\n"
            "permissions: read-all\n"
            "jobs:\n"
            "  test:\n"
            "    runs-on: ubuntu-24.04\n"
            "    steps:\n"
            "      - uses: step-security/harden-runner@" + "a" * 40 + "\n"
        )
        orig_is_dir = Path.is_dir
        orig_is_file = Path.is_file
        orig_is_symlink = Path.is_symlink
        orig_iterdir = Path.iterdir
        orig_read_text = Path.read_text

        with (
            mock.patch.object(
                Path,
                "is_dir",
                lambda s: (
                    True
                    if s
                    in {
                        wf_root / ".github",
                        wf_root / ".github" / "workflows",
                        wf_root / ".agents",
                    }
                    else (False if s.is_relative_to(wf_root) else orig_is_dir(s))
                ),
            ),
            mock.patch.object(
                Path,
                "is_file",
                lambda s: (
                    True
                    if s in {bad_wf, sym_md, sym_wf}
                    else (False if s.is_relative_to(wf_root) else orig_is_file(s))
                ),
            ),
            mock.patch.object(
                Path,
                "is_symlink",
                lambda s: (
                    True
                    if s in {sym_md, sym_wf}
                    else (False if s.is_relative_to(wf_root) else orig_is_symlink(s))
                ),
            ),
            mock.patch.object(
                Path,
                "iterdir",
                lambda s: (
                    iter([bad_wf, sym_wf])
                    if s == wf_root / ".github" / "workflows"
                    else (iter([]) if s.is_relative_to(wf_root) else orig_iterdir(s))
                ),
            ),
            mock.patch.object(
                os,
                "walk",
                lambda p, followlinks=False, onerror=None: (
                    [(str(p), [], ["symlinked-outside.md"])]
                    if Path(p) == wf_root / ".agents"
                    else []
                ),
            ),
            mock.patch.object(
                Path,
                "read_text",
                lambda s, *a, **kw: (
                    (_ for _ in ()).throw(AssertionError("symlink must not be read"))
                    if s in {sym_md, sym_wf}
                    else (wf_txt if s == bad_wf else orig_read_text(s, *a, **kw))
                ),
            ),
        ):
            agy_errs = merge_gate._verify_agy_policy(wf_root)
            self.assertTrue(
                any("permissions must be empty mapping" in e for e in agy_errs)
            )

        late_job = (
            "  runs-on: ubuntu-24.04\n"
            "  steps:\n"
            "    - uses: actions/checkout@" + "b" * 40 + "\n"
            "    - uses: step-security/harden-runner@" + "a" * 40 + "\n"
        )
        self.assertFalse(
            merge_gate._first_step_has_unconditional_harden_runner(late_job)
        )
        with tempfile.TemporaryDirectory() as tmp:
            tmp_root = Path(tmp)
            (tmp_root / "AGENTS.md").write_text(
                "# AGENTS\n<!-- unclosed comment\n", encoding="utf-8"
            )
            unclosed_errs = merge_gate._verify_agy_policy(tmp_root)
            self.assertTrue(
                any("HTML comments" in e for e in unclosed_errs), unclosed_errs
            )

            outside_md = tmp_root / "outside_agents.md"
            outside_md.write_text("# Outside\n<!-- secret\n", encoding="utf-8")
            sym_root = tmp_root / "sym_repo"
            sym_root.mkdir()
            (sym_root / "AGENTS.md").symlink_to(outside_md)
            sym_errs = merge_gate._verify_agy_policy(sym_root)
            self.assertTrue(any("symlink" in e for e in sym_errs), sym_errs)
        self.assertEqual(merge_gate._verify_agy_policy(ROOT), [])

    def test_tailscale_tripwire_and_upstream_drift_parity(self) -> None:
        # Construct synthetic Tailscale literals dynamically so this file stays clean.
        sample_ip = f"100.{110}.{115}.22"
        sample_host = f"demo-node.{'ts'}.net"
        tripwires = dict(merge_gate.TRIPWIRE_PATTERNS)
        self.assertIsNotNone(
            tripwires["Private Tailscale IP"].search(f"host={sample_ip}")
        )
        self.assertIsNotNone(
            tripwires["Private Tailscale Hostname"].search(f"ssh {sample_host}")
        )

        errors, targets = check_upstream_drift.check_parity(ROOT)
        self.assertEqual(errors, [], f"Unexpected parity errors: {errors}")
        self.assertGreaterEqual(len(targets), 25)

        ci_path = ROOT / ".github" / "workflows" / "ci.yml"
        orig_read_text = Path.read_text

        def fake_read_text(
            self_p: Path, encoding: str | None = None, errors: str | None = None
        ) -> str:
            raw = orig_read_text(self_p, encoding=encoding, errors=errors)
            if self_p == ci_path:
                return raw.replace("0.17.6", "0.16.0")
            return raw

        with mock.patch.object(Path, "read_text", fake_read_text):
            drift_errs, _ = check_upstream_drift.check_parity(ROOT)
        self.assertTrue(any("ruff pin" in err for err in drift_errs), drift_errs)

    def test_wave16_canonical_review_md_and_reusable_multi_model_review_contract(
        self,
    ) -> None:
        review_path = ROOT / "REVIEW.md"
        self.assertTrue(review_path.is_file())
        self.assertFalse(review_path.is_symlink())
        self.assertTrue(merge_gate._is_doc_or_manifest("REVIEW.md"))
        review_txt = review_path.read_text(encoding="utf-8")
        for token in (
            "native-agent-stack/.github",
            "47",
            "ECOSYSTEM_ORG_MANIFEST.json",
            "reusable-multi-model-review.yml",
            "zizmor --strict-collection --offline --persona=pedantic",
            "actionlint",
            "gitleaks",
            "Gemini 4 Neon",
            "GPT-6.3-Astra",
            "<= 50%",
            "MAC_BROKER_PORTS=0",
        ):
            self.assertIn(token, review_txt)

        wf_path = ROOT / ".github" / "workflows" / "reusable-multi-model-review.yml"
        self.assertTrue(wf_path.is_file())
        wf_txt = wf_path.read_text(encoding="utf-8")
        self.assertNotIn("anthropics/claude-code-action", wf_txt)

        doc = merge_gate._parse_yaml_doc(wf_txt)
        self.assertIsInstance(doc, dict)
        assert isinstance(doc, dict)
        self.assertEqual(doc.get("permissions"), {})

        on_block = doc.get("on")
        self.assertIsInstance(on_block, dict)
        assert isinstance(on_block, dict)
        wf_call = on_block.get("workflow_call")
        self.assertIsInstance(wf_call, dict)
        assert isinstance(wf_call, dict)
        inputs = wf_call.get("inputs")
        secrets = wf_call.get("secrets")
        self.assertIsInstance(inputs, dict)
        self.assertIsInstance(secrets, dict)
        assert isinstance(inputs, dict) and isinstance(secrets, dict)
        self.assertEqual(inputs["codex-model"]["default"], "gpt-6.3-astra")
        self.assertEqual(inputs["gemini-model"]["default"], "gemini-4-neon")
        self.assertIn("REVIEW.md", str(inputs["task"]["default"]))
        self.assertIn("OPENAI_API_KEY", secrets)
        self.assertIn("GEMINI_API_KEY", secrets)
        self.assertIs(secrets["OPENAI_API_KEY"]["required"], False)
        self.assertIs(secrets["GEMINI_API_KEY"]["required"], False)

        jobs = doc.get("jobs")
        self.assertIsInstance(jobs, dict)
        assert isinstance(jobs, dict)
        self.assertEqual(set(jobs), {"codex-review", "gemini-review"})

        for job_id, body in jobs.items():
            self.assertIsInstance(body, dict)
            assert isinstance(body, dict)
            self.assertEqual(body.get("permissions"), {"contents": "read"})
            self.assertTrue(
                merge_gate._first_step_has_unconditional_harden_runner(body),
                msg=f"{job_id} must start with unconditional harden-runner",
            )
            steps = body.get("steps")
            self.assertIsInstance(steps, list)
            assert isinstance(steps, list)
            for step in steps:
                self.assertIsInstance(step, dict)
                assert isinstance(step, dict)
                run_body = step.get("run")
                if isinstance(run_body, str):
                    self.assertNotIn(
                        "${{ inputs.",
                        run_body,
                        msg=f"{job_id} must pass inputs via env:, not raw shell interpolation",
                    )

        codex_steps = jobs["codex-review"]["steps"]
        codex_checkout = next(
            s
            for s in codex_steps
            if str(s.get("uses", "")).startswith("actions/checkout@")
        )
        self.assertEqual(
            codex_checkout["uses"],
            "actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1",
        )
        self.assertIs(codex_checkout["with"]["persist-credentials"], False)

        codex_step = next(
            s
            for s in codex_steps
            if str(s.get("uses", "")).startswith("openai/codex-action@")
        )
        self.assertEqual(
            codex_step["uses"],
            "openai/codex-action@306c6a196a99dcc6582530c396a19d2672d5e9ec",
        )
        self.assertEqual(codex_step["with"]["codex-version"], "0.177.3")
        self.assertEqual(codex_step["with"]["sandbox"], "read-only")
        self.assertEqual(codex_step["with"]["safety-strategy"], "drop-sudo")

        gemini_steps = jobs["gemini-review"]["steps"]
        gemini_checkout = next(
            s
            for s in gemini_steps
            if str(s.get("uses", "")).startswith("actions/checkout@")
        )
        self.assertEqual(
            gemini_checkout["uses"],
            "actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1",
        )
        self.assertIs(gemini_checkout["with"]["persist-credentials"], False)

        trust_step = next(
            s for s in gemini_steps if "trustedFolders.json" in str(s.get("run", ""))
        )
        trust_run = str(trust_step["run"])
        self.assertIn("python3 -I -c", trust_run)
        self.assertIn("[ -e .env ]", trust_run)
        self.assertIn("[ -L .env ]", trust_run)
        self.assertIn("[ -L .gemini ]", trust_run)
        self.assertIn("[ -e .gemini/.env ]", trust_run)
        self.assertIn("[ -L .gemini/.env ]", trust_run)
        self.assertIn("TRUST_FOLDER", trust_run)
        self.assertIn("GITHUB_WORKSPACE", trust_run)

        gemini_step = next(
            s
            for s in gemini_steps
            if str(s.get("uses", "")).startswith(
                "google-github-actions/run-gemini-cli@"
            )
        )
        self.assertEqual(
            gemini_step["uses"],
            "google-github-actions/run-gemini-cli@f77273f4c914e4bf38440cf36a0369cb64a37489",
        )
        gwith = gemini_step["with"]
        self.assertEqual(gwith["gemini_cli_version"], "0.72.0")
        self.assertEqual(gwith["upload_artifacts"], "false")
        self.assertEqual(gwith["use_vertex_ai"], "false")
        self.assertEqual(gwith["use_gemini_code_assist"], "false")

        settings = json.loads(str(gwith["settings"]))
        self.assertIs(settings["advanced"]["ignoreLocalEnv"], True)
        self.assertEqual(settings["mcpServers"], {})
        self.assertEqual(settings["security"]["auth"]["selectedType"], "gemini-api-key")
        self.assertIn("REVIEW.md", settings["context"]["fileName"])
        self.assertEqual(
            settings["tools"]["core"],
            ["read_file", "list_directory", "glob", "grep_search"],
        )
        self.assertEqual(
            set(settings["tools"]["exclude"]),
            {"run_shell_command", "write_file", "replace", "web_fetch"},
        )
        self.assertEqual(
            merge_gate._check_forbidden_broker_ports("REVIEW.md", review_txt), []
        )
        self.assertEqual(
            merge_gate._validate_workflow_uses(
                ".github/workflows/reusable-multi-model-review.yml", wf_txt
            ),
            [],
        )
        model_regex = "^[A-Za-z0-9][A-Za-z0-9._:/-]*$"
        self.assertEqual(wf_txt.count(model_regex), 2)
        self.assertIn("[ -s REVIEW.md ]", wf_txt)

        # Execute the exact Bash ERE model check live against defaults and adversarial inputs.
        bash_probe = subprocess.run(
            [
                "bash",
                "-c",
                (
                    f're="{model_regex}"; '
                    'for ok in "gpt-6.3-astra" "gemini-4-neon"; do '
                    '[[ "$ok" =~ $re ]] || exit 11; done; '
                    'for bad in "" "-bad" "a0-]]" "bad;cmd"; do '
                    'if [[ "$bad" =~ $re ]]; then exit 12; fi; done'
                ),
            ],
            check=False,
            capture_output=True,
            text=True,
        )
        self.assertEqual(
            bash_probe.returncode,
            0,
            msg=f"Bash model regex probe failed: {bash_probe.stderr or bash_probe.stdout}",
        )

    def test_w114_legacy_purge_adr0047_and_hardened_claude_sandbox(self) -> None:
        legacy_slug = "gemini-3-" + "pro"
        profile_txt = (ROOT / "profile" / "README.md").read_text(encoding="utf-8")
        manifest_raw = (ROOT / "ECOSYSTEM_ORG_MANIFEST.json").read_text(
            encoding="utf-8"
        )
        manifest = json.loads(manifest_raw)
        noesis_role = manifest["workspacePracticeEcosystem"]["noesis"]["role"]

        for txt in (profile_txt, manifest_raw):
            self.assertNotIn(legacy_slug, txt)
            self.assertNotIn("79f3deed", txt)
            self.assertNotIn("PR #104-#134", txt)
        self.assertNotIn("32/32", profile_txt)
        self.assertNotIn("v2.23.0", noesis_role)
        for token in (
            "64cc0380",
            "#531",
            "56/56",
            "v2.24.0",
            "50532797368",
            "50532797438",
        ):
            self.assertIn(token, profile_txt)
            self.assertIn(token, noesis_role)

        adr47 = (
            ROOT / "docs" / "adr" / "ADR-0047-promote-active-peer-repositories.md"
        ).read_text(encoding="utf-8")
        self.assertIn("v1.4.314", adr47)
        self.assertIn("1.6.0", adr47)
        self.assertIn("orca.yaml", adr47)
        falsified_urls = re.findall(
            r"https://github\.com/(?:OrchestratorInc/agent-orchestrator|OpenHands/OpenHands|aaif-goose/goose|github/gh-aw|The-PR-Agent/pr-agent)",
            adr47,
        )
        self.assertGreaterEqual(len(set(falsified_urls)), 3)

        settings_path = ROOT / ".claude" / "settings.json"
        self.assertTrue(settings_path.is_file())
        self.assertFalse(settings_path.is_symlink())
        raw = settings_path.read_text(encoding="utf-8")

        def _no_dups(pairs: list[tuple[str, object]]) -> dict[str, object]:
            out: dict[str, object] = {}
            for k, v in pairs:
                if k in out:
                    raise ValueError(f"Duplicate JSON key: {k!r}")
                out[k] = v
            return out

        cfg = json.loads(raw, object_pairs_hook=_no_dups)
        self.assertNotIn("hooks", cfg)

        perms = cfg["permissions"]
        self.assertIsInstance(perms, dict)
        assert isinstance(perms, dict)
        self.assertEqual(perms.get("ask"), [])
        self.assertNotIn("defaultMode", perms)
        deny = perms.get("deny")
        self.assertIsInstance(deny, list)
        assert isinstance(deny, list)
        self.assertGreaterEqual(len(deny), 40)
        self.assertEqual(len(deny), len(set(deny)))
        for rule in deny:
            self.assertIsInstance(rule, str)
            assert isinstance(rule, str)
            self.assertTrue(rule.strip())
            self.assertNotIn("~/", rule)
            self.assertFalse(
                rule.startswith("Write("),
                msg=f"Write(...) deny is ignored by Claude Code 2.1.352: {rule!r}",
            )
        for required_rule in (
            "Read(.env)",
            "Edit(.env)",
            "Edit(.claude/settings*.json)",
            "Edit(/.claude/settings*.json)",
            "Bash(git * --hard*)",
            "Bash(*--no-verify*)",
            "Bash(gh pr merge *)",
        ):
            self.assertIn(required_rule, deny)

        sandbox = cfg["sandbox"]
        self.assertIsInstance(sandbox, dict)
        assert isinstance(sandbox, dict)
        self.assertIs(sandbox.get("enabled"), True)
        self.assertIs(sandbox.get("failIfUnavailable"), True)
        self.assertIs(sandbox.get("allowUnsandboxedCommands"), False)
        self.assertIs(sandbox.get("autoAllowBashIfSandboxed"), True)

        fs_cfg = sandbox.get("filesystem")
        self.assertIsInstance(fs_cfg, dict)
        assert isinstance(fs_cfg, dict)
        deny_write = fs_cfg.get("denyWrite")
        deny_read = fs_cfg.get("denyRead")
        self.assertIsInstance(deny_write, list)
        self.assertIsInstance(deny_read, list)
        assert isinstance(deny_write, list) and isinstance(deny_read, list)
        self.assertGreaterEqual(len(deny_write), 3)
        self.assertGreaterEqual(len(deny_read), 20)
        self.assertEqual(len(deny_write), len(set(deny_write)))
        self.assertEqual(len(deny_read), len(set(deny_read)))

        glob_chars = frozenset("*?[]")
        for entry in (*deny_write, *deny_read):
            self.assertIsInstance(entry, str)
            assert isinstance(entry, str)
            self.assertEqual(entry, entry.strip())
            self.assertNotIn("~/", entry)
            self.assertFalse(entry.startswith("//**/"))
            basename = entry.rsplit("/", 1)[-1]
            if basename != "**":
                self.assertFalse(
                    any(ch in glob_chars for ch in basename),
                    msg=f"Filename wildcard unsupported on Linux/WSL2: {entry!r}",
                )
        for entry in deny_write:
            stripped = entry.removesuffix("/**")
            self.assertFalse(
                any(ch in glob_chars for ch in stripped),
                msg=f"denyWrite wildcard other than trailing /** unsupported: {entry!r}",
            )
        for entry in deny_read:
            resolved = (
                entry
                if entry.startswith("/")
                else posixpath.normpath(f"/virtual-workspace/repo/{entry}")
            )
            first_part = next((p for p in resolved.split("/") if p), "")
            self.assertTrue(first_part)
            self.assertFalse(
                any(ch in glob_chars for ch in first_part),
                msg=f"denyRead first component wildcard unsupported on Linux/WSL2: {entry!r}",
            )

        self.assertEqual(
            merge_gate._check_forbidden_broker_ports(".claude/settings.json", raw), []
        )
        for label, rx in merge_gate.TRIPWIRE_PATTERNS:
            self.assertIsNone(
                rx.search(raw),
                msg=f".claude/settings.json triggered merge_gate tripwire {label!r}",
            )


if __name__ == "__main__":
    unittest.main()
