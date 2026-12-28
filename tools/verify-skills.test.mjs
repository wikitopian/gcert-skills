// Copyright 2026 Matthew Parrott / PossumTech Laboratories, LLC
// SPDX-License-Identifier: Apache-2.0

import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import test from "node:test";
import { DeckLintError, lintAssessmentDeck } from "./deck-linter.mjs";
import { verifyRepository } from "./verify-skills.mjs";

const REPO_ROOT = path.resolve(import.meta.dirname, "..");
const VENV_PYTHON = path.join(REPO_ROOT, ".venv", "bin", "python");

function createValidSkillFixture(tmpRoot, skillName = "gcert-pca") {
  const skillsRoot = path.join(tmpRoot, "skills");
  const sDir = path.join(skillsRoot, skillName);
  fs.mkdirSync(path.join(sDir, "sections", "01-design"), { recursive: true });
  fs.mkdirSync(path.join(sDir, "reference", "networking"), { recursive: true });
  fs.mkdirSync(path.join(sDir, "images"), { recursive: true });
  fs.mkdirSync(path.join(sDir, "decks", "clinics"), { recursive: true });

  // Generate a real EXIF-tagged WebP image using tools/exif_webp.py + tools/diagram_svg.py
  const pyScript = `
import json
from pathlib import Path
from tools.diagram_svg import ArchitectureDiagram, DiagramNode, DiagramEdge, render_architecture_svg
from tools.exif_webp import render_svg_to_exif_webp

spec = ArchitectureDiagram(
    title="Private Service Connect Hub-and-Spoke",
    nodes=[
        DiagramNode(id="consumer", title="Consumer VPC", x=60, y=180),
        DiagramNode(id="producer", title="Producer Service VPC", x=420, y=180),
    ],
    edges=[DiagramEdge(source="consumer", target="producer", label="PSC Endpoint")],
)
svg = render_architecture_svg(spec)
meta, md_block = render_svg_to_exif_webp(
    svg_source=svg,
    out_path=Path(${JSON.stringify(path.join(sDir, "images", "psc-hub.webp"))}),
    skill=${JSON.stringify(skillName)},
    rel_href="../../images/psc-hub.webp",
    section="Hybrid & Private Connectivity",
    caption="Private Service Connect consumer endpoint reaching producer service attachment without VPC peering",
    labels=spec.collect_labels(),
)
print(json.dumps({"meta": meta, "md": md_block}))
`;
  const rawOut = execFileSync(VENV_PYTHON, ["-c", pyScript], {
    cwd: REPO_ROOT,
    encoding: "utf8",
  });
  const { md: figureMdBlock } = JSON.parse(rawOut.trim());

  fs.writeFileSync(
    path.join(sDir, "SKILL.md"),
    [
      "---",
      `name: ${skillName}`,
      "description: Test fixture Deep Skill for verification coverage.",
      "---",
      "",
      "# Test Skill",
      "",
      "Consult [taxonomy](taxonomy.md) and [catalog](catalog.json).",
      "",
    ].join("\n"),
  );

  fs.writeFileSync(
    path.join(sDir, "taxonomy.md"),
    "# Taxonomy\n\n- [Section 1](sections/01-design/index.md)\n",
  );

  fs.writeFileSync(
    path.join(sDir, "sections", "01-design", "index.md"),
    "# Section 1: Designing Architecture\n\nSee [PSC Reference](../../reference/networking/psc.md).\n",
  );

  fs.writeFileSync(
    path.join(sDir, "reference", "networking", "psc.md"),
    [
      "# Private Service Connect",
      "",
      figureMdBlock,
      "",
      "---",
      "",
      "## Attribution & Provenance",
      "",
      "- **Origin**: First-party clean-room authorship (`clean-room`)",
      "- **License**: `CC-BY-4.0`",
      "",
    ].join("\n"),
  );

  fs.writeFileSync(
    path.join(sDir, "decks", "clinics", "psc-clinic.md"),
    [
      "### Reference Topology",
      "",
      `![PSC Hub](skill://${skillName}/images/psc-hub.webp)`,
      "",
      "---",
      "",
      "### Overlapping CIDR Service Consumption",
      "",
      "Two acquired subsidiaries have overlapping `10.0.0.0/8` RFC 1918 ranges and need unidirectional private access to an internal regional HTTPS API without NAT traversal or transitive routing. Which design satisfies every constraint?",
      "",
      "- [x] Publish the producer internal ALB via a Private Service Connect service attachment and create a PSC endpoint in the consumer VPC.",
      "  > Correct: PSC translates across overlapping CIDRs unidirectionally without transitive VPC peering.",
      "- [ ] Establish VPC Network Peering between the two VPCs and advertise custom routes.",
      "  > Fails constraint: VPC Network Peering rejects overlapping subnet CIDR ranges.",
      "",
      "---",
      "",
      "### Exact Port & Protocol Check",
      "",
      "Which Google Cloud feature prevents data exfiltration across managed Google APIs using perimeter boundaries?",
      "",
      '<input value="VPC Service Controls|VPC-SC" placeholder="Feature name">',
      "",
      "---",
      "",
      "### Architecture Trade-Off Defense",
      "",
      "Explain when PSC backends beat PSC endpoints.",
      "",
      '<textarea placeholder="1-2 sentences"></textarea>',
      "",
    ].join("\n"),
  );

  fs.writeFileSync(
    path.join(sDir, "catalog.json"),
    JSON.stringify(
      {
        skill: skillName,
        title: "Test PCA Skill",
        sections: [{ slug: "01-design", path: "sections/01-design/index.md" }],
        references: [{ slug: "psc", path: "reference/networking/psc.md" }],
        figures: [{ slug: "psc-hub", path: "images/psc-hub.webp" }],
        decks: [{ slug: "psc-clinic", path: "decks/clinics/psc-clinic.md" }],
      },
      null,
      2,
    ),
  );

  const lockPath = path.join(tmpRoot, "sources.lock.json");
  fs.writeFileSync(
    lockPath,
    JSON.stringify(
      {
        schemaVersion: 1,
        publishedSkills: [skillName],
        gitSources: [
          {
            id: "google-adk-docs",
            repository: "https://github.com/google/adk-docs",
            commit: "3687c0400d06bf4d4b1ad8bf36cb6258ed27154a",
            license: "Apache-2.0",
            licenseUrl: "https://github.com/google/adk-docs/blob/main/LICENSE",
            copyrightHolder: "Google LLC",
            purpose: "ADK docs",
          },
        ],
        docSources: [],
      },
      null,
      2,
    ),
  );

  return { skillsRoot, sDir, lockPath };
}

test("deck-linter validates reading, single/multi-select, exact_input, and open_input cards", () => {
  const deck = [
    "### Case Dossier",
    "",
    "Scenario context with `---` inside a code fence:",
    "```yaml",
    "---",
    "kind: ServiceAttachment",
    "```",
    "",
    "---",
    "",
    "### Multi-Select Scenario (Choose two)",
    "",
    "- [x] Configure VPC Service Controls.",
    "  > Prevents API-level data exfiltration.",
    "- [x] Enable Private Google Access.",
    "  > Allows private VM egress to Google APIs.",
    "- [ ] Assign public IPs to every database node.",
    "  > Violates zero-public-IP mandate.",
  ].join("\n");

  const result = lintAssessmentDeck(deck, { requireChoiceRationales: true });
  assert.equal(result.stats.totalCards, 2);
  assert.equal(result.stats.readingCards, 1);
  assert.equal(result.stats.choiceCards, 1);
  assert.equal(result.stats.multiSelectCards, 1);
  assert.equal(result.stats.gradableCards, 1);
});

test("deck-linter rejects mixed widgets, missing distractors, relative deck images, and missing rationales", () => {
  assert.throws(
    () =>
      lintAssessmentDeck("### Bad Card\n\n- [x] Only right choice\n", {
        requireChoiceRationales: false,
      }),
    DeckLintError,
  );
  assert.throws(
    () =>
      lintAssessmentDeck(
        '### Mixed\n\n- [x] A\n- [ ] B\n\n<input value="x">\n',
      ),
    DeckLintError,
  );
  assert.throws(
    () =>
      lintAssessmentDeck("### Relative Img\n\n![x](../images/foo.webp)\n"),
    DeckLintError,
  );
  assert.throws(
    () =>
      lintAssessmentDeck("### Missing Rationale\n\n- [x] A\n- [ ] B\n", {
        requireChoiceRationales: true,
      }),
    DeckLintError,
  );
});

test("verifyRepository passes end-to-end (including Plurnk SkillSource + ImageHandler EXIF) and rejects corruptions", async () => {
  const tmpRoot = fs.mkdtempSync(path.join(os.tmpdir(), "gcert-verify-test-"));
  try {
    const { skillsRoot, sDir, lockPath } = createValidSkillFixture(tmpRoot, "gcert-pca");
    const result = await verifyRepository({
      repoRoot: tmpRoot,
      lockPath,
      skillsRoot,
      runPythonNoticeCheck: false,
      checkPlurnk: true,
    });
    assert.equal(result.status, "ok");
    assert.equal(result.skills["gcert-pca"].webpFigures, 1);
    assert.equal(result.skills["gcert-pca"].deckCards, 4);

    // Negative check 1: orphan unindexed file fails closed
    const orphanPath = path.join(sDir, "reference", "networking", "orphan.md");
    fs.writeFileSync(orphanPath, "# Orphan\n\n## Attribution & Provenance\n- clean-room\n");
    await assert.rejects(
      () =>
        verifyRepository({
          repoRoot: tmpRoot,
          lockPath,
          skillsRoot,
          runPythonNoticeCheck: false,
          checkPlurnk: false,
        }),
      /Orphan unindexed file/u,
    );
    fs.unlinkSync(orphanPath);

    // Negative check 2: missing attribution footer in reference/ fails closed
    const pscPath = path.join(sDir, "reference", "networking", "psc.md");
    const origPsc = fs.readFileSync(pscPath, "utf8");
    fs.writeFileSync(pscPath, origPsc.replace("## Attribution & Provenance", "## Notes"));
    await assert.rejects(
      () =>
        verifyRepository({
          repoRoot: tmpRoot,
          lockPath,
          skillsRoot,
          runPythonNoticeCheck: false,
          checkPlurnk: false,
        }),
      /Attribution & Provenance/u,
    );
    fs.writeFileSync(pscPath, origPsc);

    // Negative check 3: app-specific coupling fails closed
    const secPath = path.join(sDir, "sections", "01-design", "index.md");
    const origSec = fs.readFileSync(secPath, "utf8");
    fs.writeFileSync(secPath, `${origSec}\nCall funishments.set_play_deck now.\n`);
    await assert.rejects(
      () =>
        verifyRepository({
          repoRoot: tmpRoot,
          lockPath,
          skillsRoot,
          runPythonNoticeCheck: false,
          checkPlurnk: false,
        }),
      /App-coupling/u,
    );
    fs.writeFileSync(secPath, origSec);
  } finally {
    fs.rmSync(tmpRoot, { recursive: true, force: true });
  }
});
