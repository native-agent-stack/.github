from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts import merge_gate


class TestOrgControlPlane(unittest.TestCase):
    def test_next_era_manifest_invariants_and_two_repo_boundary(self) -> None:
        m = json.loads((ROOT / "ECOSYSTEM_ORG_MANIFEST.json").read_text(encoding="utf-8"))
        self.assertEqual(m["schemaVersion"], "4.0.0")
        self.assertEqual(m["organization"], "native-agent-stack")
        self.assertEqual(m["studyWallDate"], "2026-10-15")
        self.assertLessEqual(m["executionFirewall"]["maxInitialStopPctAdr0022"], 2.0)
        self.assertTrue(m["executionFirewall"]["liveCapitalHardRefused"])

        repos = m["repositories"]
        active = repos["nextEraActiveTier"]
        archived = repos["archivedLegacyTier"]
        wpe = m["workspacePracticeEcosystem"]

        self.assertEqual(set(active.keys()), {".github", "tier0-quant"})
        self.assertEqual(active[".github"]["visibility"], "public")
        self.assertEqual(active["tier0-quant"]["visibility"], "archived_private")
        self.assertFalse(active["tier0-quant"]["actionsEnabled"])
        self.assertEqual(active["tier0-quant"]["visibility"], wpe["tier0-quant"]["visibility"])
        self.assertEqual(active["tier0-quant"]["baselineSha"], wpe["tier0-quant"]["baselineSha"])
        self.assertEqual(len(archived), 21)
        for name, meta in archived.items():
            self.assertTrue(meta.get("archived"), msg=f"{name} must have archived=true")
            self.assertFalse(meta.get("actionsEnabled", True), msg=f"{name} must disable actions")

        frp = m["fullResolutionBackbonePolicy"]
        self.assertTrue(frp["fullResolutionVerified"])
        self.assertFalse(frp["allowSilentFallback"])
        self.assertEqual(frp["residualFallbacksCount"], 0)
        self.assertEqual(frp["requiredEnginesCount"], 9)
        self.assertTrue(frp["rtx4090CudaRequired"])

        tlg = m["terminalLandscapeGovernance"]
        self.assertTrue(
            set(tlg["paperOnlySanctionedPorts"]).isdisjoint(set(tlg["liveProtectedRefusedPorts"]))
        )
        self.assertTrue(tlg["publicCiOnlyApiSecretFirewall"])

        self.assertIn("2.36.0", m["peerHarnesses"]["P0_antigravity"])
        self.assertIn("1.5.19", m["peerHarnesses"]["P0_antigravity"])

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

        sota_gate_txt = (ROOT / ".github" / "workflows" / "reusable-sota-gate.yml").read_text(
            encoding="utf-8"
        )
        self.assertIn(
            "actions/setup-python@6d4fd22b20465ccc0f7354476588e8df7c9ca0e0", sota_gate_txt
        )
        self.assertIn("python-version: ${{ inputs.python-version }}", sota_gate_txt)
        self.assertIn('if [ "$CHECKS_RUN" -eq 0 ]', sota_gate_txt)

        maint_txt = (
            ROOT / ".github" / "workflows" / "reusable-sota-lane-maintenance.yml"
        ).read_text(encoding="utf-8")
        self.assertNotIn('echo "Maintaining SOTA lane-kind=${{ inputs.', maint_txt)
        self.assertIn('if [ "$CHECKS_RUN" -eq 0 ]', maint_txt)
        self.assertIn("gitleaks git --redact", maint_txt)
        self.assertIn("gitleaks dir --redact", maint_txt)

    def test_upstream_md_free_of_retired_wrappers_and_updated_pins(self) -> None:
        m = json.loads((ROOT / "ECOSYSTEM_ORG_MANIFEST.json").read_text(encoding="utf-8"))
        baseline_sha = str(m["repositories"]["nextEraActiveTier"]["tier0-quant"]["baselineSha"])
        self.assertRegex(baseline_sha, r"^[0-9a-f]{40}$")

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
        self.assertIn("| `orca` | `v1.4.280` | MIT |", upstream_txt)
        self.assertIn("| `zensical` | `v0.1.4` | MIT |", upstream_txt)
        self.assertIn(
            "| `actions/setup-python` | `6d4fd22b20465ccc0f7354476588e8df7c9ca0e0` | MIT |",
            upstream_txt,
        )

        catalog_bytes = (ROOT / "docs" / "adr" / "CATALOG.md").read_bytes()
        self.assertNotIn(b"\r", catalog_bytes, msg="docs/adr/CATALOG.md must use LF line endings")

    def test_archived_repos_retain_distinct_immutable_shas(self) -> None:
        m = json.loads((ROOT / "ECOSYSTEM_ORG_MANIFEST.json").read_text(encoding="utf-8"))
        active_sha = str(m["repositories"]["nextEraActiveTier"]["tier0-quant"]["baselineSha"])
        archived = m["repositories"]["archivedLegacyTier"]
        shas: list[str] = []
        for name, meta in archived.items():
            sha = str(meta.get("baselineSha", ""))
            self.assertRegex(sha, r"^[0-9a-f]{40}$", msg=f"{name} missing 40-char baselineSha")
            self.assertNotEqual(
                sha,
                active_sha,
                msg=f"Archived repo {name} must retain its own immutable SHA, not tier0-quant's",
            )
            shas.append(sha)
        self.assertEqual(len(set(shas)), len(shas), msg="Archived repos must have distinct final SHAs")

    def test_workspace_practice_ecosystem_and_adr0045_parity(self) -> None:
        m = json.loads((ROOT / "ECOSYSTEM_ORG_MANIFEST.json").read_text(encoding="utf-8"))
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
        self.assertIn("`46` MADR 4.0 ADRs", profile_txt)
        self.assertIn("workspacePracticeEcosystem", profile_txt)
        self.assertIn("v3.3.10", profile_txt)
        self.assertIn("td-studio", profile_txt)
        self.assertIn("ADR-0006", profile_txt)

        wpe = m.get("workspacePracticeEcosystem")
        self.assertIsInstance(wpe, dict)
        agy = wpe["agy-sota-convergence"]
        self.assertEqual(agy["url"], "https://github.com/seathatflowsinourveins/agy-sota-convergence")
        self.assertEqual(agy["visibility"], "public")
        self.assertEqual(agy["version"], "3.3.10")
        self.assertEqual(agy["commitSha"], "ae830f7b8765fd6abfb0ff67659697ddf094d9cf")
        self.assertEqual(
            agy["manifestSha256"],
            "cd3b057c117bd266b0e47991e5beb25c45b5303096c5af9b3eed8a480756ecc5",
        )
        self.assertIn("sotaConvergenceGates", agy["liveCiRuns"])
        self.assertIn("sotaDocsPortalBuild", agy["liveCiRuns"])
        self.assertEqual(agy["trackedFiles"], 93)
        self.assertEqual(agy["manifestGates"], "18/18")
        self.assertEqual(agy["checkScriptGates"], "15/15")
        self.assertTrue(agy["checkScriptReadOnlySandboxSafe"])
        self.assertEqual(agy["unittestCount"], 74)
        self.assertEqual(agy["cycle4XerjEcosystemAuditStatus"], "PASS")
        self.assertEqual(agy["cycle2AdversarialGateStatus"], "PASS_WITH_FINDINGS")
        self.assertEqual(agy["cycle2AdversarialGateRunId"], "c46b008a-0996-4ac9-8288-de95ddb7847a")
        self.assertEqual(agy["upstreamSpdxWinners"], "65/65")
        self.assertEqual(agy["skillEvaluatorTier1"], "4/4 Grade A 100.0/100")
        self.assertEqual(agy["zensicalPortalPages"], 26)
        plugin_pack = agy["agyPluginPack"]
        self.assertEqual(plugin_pack["path"], "plugins/agy-sota-practice")
        self.assertEqual(plugin_pack["files"], 22)
        self.assertFalse(plugin_pack["optInHooksEnabled"])
        self.assertFalse(plugin_pack["idleRulesAgentsMd"])
        self.assertEqual(plugin_pack["byteParitySyncedFiles"], "8/8")

        self.assertEqual(wpe["noesis"]["visibility"], "public")
        self.assertEqual(wpe["noesis"]["commitSha"], "91478c8bfc9005a8f19bfb70d4fd510911037795")
        src = wpe["sota-research-convergence"]
        self.assertEqual(src["visibility"], "archived_private")
        self.assertEqual(src["commitSha"], "a2c1fde65ac0a655b3cb8077553ece7b9e77e69b")
        self.assertEqual(
            src["manifestSha256"],
            "070425a2d7ee1a4f4c0b541ae25dd72d0c866abcc225aab1661168cb39d75188",
        )
        self.assertEqual(src["adrCount"], 8)
        self.assertEqual(src["activeWinners"], 52)
        self.assertEqual(src["srcLoc"], 1197)
        self.assertEqual(src["pytestCount"], 394)
        self.assertEqual(src["marimoNotebooksStrict"], "3/3")
        self.assertEqual(src["invariantTestsCount"], 14)
        self.assertTrue(src["checkScriptReadOnlySandboxSafe"])
        self.assertEqual(src["codexAuditRunId"], "8c09d0c4-2618-4cb7-b66e-3a47b6f521a1")
        td = wpe["td-studio"]
        self.assertEqual(td["visibility"], "local_private")
        self.assertEqual(td["commitSha"], "d21be4b7a40da6c84b930af9d848b37d99a50cf9")
        self.assertEqual(td["skillsCount"], 22)
        self.assertEqual(td["offlineTests"], "400 + 179")
        self.assertEqual(td["cleanWorktreePytestPassed"], 367)
        self.assertTrue(td["cbmIndexed"])
        self.assertEqual(td["cbmNodes"], 10430)
        self.assertEqual(td["cbmEdges"], 29173)
        self.assertEqual(td["codexSentinelAutomationId"], "7fedd4da-74c4-4bef-b8a6-f4f8bd110ed6")
        self.assertEqual(td["codexSentinelRunId"], "2d46455d-cc62-4fd7-a7f5-a14ec0094e0f")
        self.assertEqual(
            td["structuredChatLeadSessionId"], "2bd81276-eb8b-4245-963e-55195dd47283"
        )
        self.assertEqual(td["staleWorktreesPruned"], 14)
        self.assertEqual(
            wpe["siblingHardenedLabs"],
            {
                "ai-systems-lab": "b80a9d1",
                "systems-design-lab": "ed8d1e0",
                "Personal/studio": "ff7513f",
                "td-studio": "d21be4b7",
            },
        )
        ro_proof = wpe["siblingHardenedLabsRoProof"]
        self.assertEqual(
            ro_proof["ai-systems-lab"]["commitSha"], "b80a9d1605fd2cb2ba6d723d0c015b96f1640601"
        )
        self.assertEqual(ro_proof["ai-systems-lab"]["roCheckRc"], 0)
        self.assertEqual(ro_proof["ai-systems-lab"]["zizmorRc"], 0)
        self.assertEqual(ro_proof["ai-systems-lab"]["actionlintRc"], 0)
        self.assertEqual(
            ro_proof["systems-design-lab"]["commitSha"], "ed8d1e0c3dc485e629527ec801e1a5ee63111f8f"
        )
        self.assertEqual(ro_proof["systems-design-lab"]["roCheckRc"], 0)
        self.assertEqual(ro_proof["systems-design-lab"]["zizmorRc"], 0)
        self.assertEqual(ro_proof["systems-design-lab"]["actionlintRc"], 0)
        self.assertEqual(
            ro_proof["Personal/studio"]["commitSha"], "ff7513fa1cb4b778f4278b5d9e669ed597ccd52c"
        )
        self.assertEqual(ro_proof["Personal/studio"]["roCheckRc"], 0)
        self.assertEqual(ro_proof["Personal/studio"]["zizmorRc"], 0)
        self.assertEqual(ro_proof["Personal/studio"]["actionlintRc"], 0)
        self.assertEqual(wpe["tier0-quant"]["visibility"], "archived_private")
        std = wpe["githubSotaWorkflowStandard"]
        self.assertIn("reusable-agy-sota-practice.yml", std["reusableWorkflows"])
        self.assertIn("aebdcf6156ab6691adf63218240e476564a1ed4c", std["runnerHardening"])
        self.assertEqual(std["gitleaksPin"], "v8.30.1")
        self.assertEqual(std["zizmorPin"], "v1.33.1")
        self.assertEqual(std["zensicalPin"], "0.1.4")
        self.assertEqual(std["orcaPin"], "v1.4.280")
        self.assertEqual(std["orcaLicense"], "MIT")
        self.assertRegex(str(std["zizmorLinuxX64Sha256"]), r"^[0-9a-f]{64}$")

    def test_reusable_agy_sota_practice_and_org_hygiene(self) -> None:
        wf = ROOT / ".github" / "workflows" / "reusable-agy-sota-practice.yml"
        self.assertTrue(wf.is_file())
        wf_txt = wf.read_text(encoding="utf-8")
        self.assertIn("workflow_call:", wf_txt)
        self.assertIn("permissions: {}", wf_txt)
        self.assertIn("step-security/harden-runner@aebdcf6156ab6691adf63218240e476564a1ed4c", wf_txt)
        self.assertIn("3e6a301c7a820a2501915f5a9de8c0486da82bdec7965f068477538a98743d43", wf_txt)
        self.assertIn("551f6fc83ea457d62a0d98237cbad105af8d557003051f41f3e7ca7b3f2470eb", wf_txt)
        self.assertIn("gemini[-_ ]pro[-_ ]orchestrator[-_ ]argon", wf_txt)
        self.assertIn('root / "plugins"', wf_txt)
        self.assertIn("_extract_workflow_jobs", wf_txt)
        self.assertNotIn("native-agent-stack/.github/", wf_txt)
        self.assertIn("--strict-collection --offline", wf_txt)

        for wf_file in sorted((ROOT / ".github" / "workflows").glob("*.yml")):
            self.assertIn(
                "step-security/harden-runner@aebdcf6156ab6691adf63218240e476564a1ed4c",
                wf_file.read_text(encoding="utf-8"),
                msg=f"{wf_file.name} must pin harden-runner v2.23.0",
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
        self.assertRegex(rule_txt, r"(?m)^trigger:\s*(always_on|glob|model_decision|manual)$")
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
        errs = merge_gate._validate_workflow_uses(".github/workflows/test.yml", bad_uses)
        self.assertEqual(len(errs), 1)
        self.assertIn("unpinned GitHub Action", errs[0])

        good_uses = (
            "jobs:\n  call:\n    uses: native-agent-stack/.github/.github/workflows/ci.yml@"
            + "a" * 40
            + "\n"
        )
        self.assertEqual(merge_gate._validate_workflow_uses(".github/workflows/test.yml", good_uses), [])
        self.assertEqual(
            merge_gate._validate_workflow_uses(".github/workflows/test.yml", "uses: ./local\n"), []
        )

        # 2. Non-40-hex shelf_pins must fail AND PINS.md is checked even under GITHUB_ACTIONS=true.
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            (tmp / "UPSTREAM.md").write_text("# upstream\n", encoding="utf-8")
            (tmp / "scripts").mkdir()
            (tmp / "scripts" / "dummy.py").write_text("", encoding="utf-8")
            bad_pins = "\n".join(
                [
                    "[areas]",
                    '"scripts/dummy.py" = { upstream = "x" }',
                    "[shelf_pins]",
                    *[f'"pkg{i}" = "{"a" * 39}{i % 10}"' for i in range(17)],
                    '"badpkg" = "v1.2.3"',
                ]
            )
            (tmp / "upstream-map.toml").write_text(bad_pins, encoding="utf-8")
            pin_errs = merge_gate._verify_adr0023_hard_upstream_rule(tmp)
            self.assertTrue(any("non-40-hex SHA" in e for e in pin_errs))

            # Valid 18 hex pins must still check PINS.md even when GITHUB_ACTIONS=true!
            valid_shas = [f"{i:040x}" for i in range(1, 19)]
            good_pins = "\n".join(
                [
                    "[areas]",
                    '"scripts/dummy.py" = { upstream = "x" }',
                    "[shelf_pins]",
                    *[f'"pkg{i}" = "{sha}"' for i, sha in enumerate(valid_shas, start=1)],
                ]
            )
            (tmp / "upstream-map.toml").write_text(good_pins, encoding="utf-8")
            empty_pins_md = tmp / "PINS.md"
            empty_pins_md.write_text("# empty\n", encoding="utf-8")
            with mock.patch.dict(os.environ, {"GITHUB_ACTIONS": "true"}):
                ci_errs = merge_gate._verify_adr0023_hard_upstream_rule(tmp, pins_file=empty_pins_md)
            self.assertEqual(len(ci_errs), 18)


if __name__ == "__main__":
    unittest.main()
