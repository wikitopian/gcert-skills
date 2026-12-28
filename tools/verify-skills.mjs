#!/usr/bin/env node
// Copyright 2026 Matthew Parrott / PossumTech Laboratories, LLC
// SPDX-License-Identifier: Apache-2.0

import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import fs from "node:fs";
import path from "node:path";
import { pathToFileURL } from "node:url";
import { lintAssessmentDeck } from "./deck-linter.mjs";

const DEFAULT_REPO_ROOT = path.resolve(import.meta.dirname, "..");

const NAME_RE = /^[a-z0-9](?:[a-z0-9-]*[a-z0-9])?$/u;
const FORBIDDEN_APP_COUPLING_PATTERNS = [
  /funishments\.set_play_deck/iu,
  /funishments\.reopen_play_card/iu,
  /funishments\.issue_reward/iu,
  /Scoutmaster\s+Gookie/iu,
  /Troop\s+Rainbow\s+Bridge/iu,
  /acp:\/\/\d+/iu,
  /\/home\/hyzen\//iu,
  /repo\.possumtech\.com/iu,
];

const PLURNK_AGENT_SKILLS_DIST =
  "/home/hyzen/ptl/plurnk-service/plurnk-agent-skills/dist/index.js";
const PLURNK_SKILLS_DIST = "/home/hyzen/ptl/plurnk-service/plurnk-skills/dist/SkillSource.js";
const PLURNK_MD_DIST =
  "/home/hyzen/ptl/plurnk-service/plurnk-mimetypes-text-markdown/dist/index.js";
const PLURNK_IMG_DIST = "/home/hyzen/ptl/plurnk-service/plurnk-mimetypes-image/dist/index.js";

function walkFiles(dir) {
  if (!fs.existsSync(dir)) return [];
  const results = [];
  for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
    const full = path.join(dir, entry.name);
    if (entry.isSymbolicLink()) {
      results.push(full);
    } else if (entry.isDirectory()) {
      results.push(...walkFiles(full));
    } else {
      results.push(full);
    }
  }
  return results;
}

function assertInwardTree(skillDir) {
  const canonicalRoot = fs.realpathSync(skillDir);
  for (const entryPath of walkFiles(skillDir)) {
    const resolved = fs.realpathSync(entryPath);
    assert(
      resolved === canonicalRoot || resolved.startsWith(canonicalRoot + path.sep),
      `Path escapes skill root '${skillDir}': ${entryPath} -> ${resolved}`,
    );
  }
}

function stripCodeBlocks(markdown) {
  return markdown.replace(/`{3,}[\s\S]*?`{3,}/gu, "").replace(/`[^`\n]+`/gu, "");
}

export function inspectWebpHeaderAndExif(filePath) {
  const buf = fs.readFileSync(filePath);
  assert(buf.length >= 30, `WebP file too small (${buf.length} bytes): ${filePath}`);
  assert.equal(buf.toString("ascii", 0, 4), "RIFF", `Missing RIFF header in ${filePath}`);
  assert.equal(buf.toString("ascii", 8, 12), "WEBP", `Missing WEBP magic in ${filePath}`);

  const firstChunk = buf.toString("ascii", 12, 16);
  let width = null;
  let height = null;
  if (firstChunk === "VP8 ") {
    width = buf.readUInt16LE(26) & 0x3fff;
    height = buf.readUInt16LE(28) & 0x3fff;
  } else if (firstChunk === "VP8L") {
    const bits = buf.readUInt32LE(21);
    width = (bits & 0x3fff) + 1;
    height = ((bits >>> 14) & 0x3fff) + 1;
  } else if (firstChunk === "VP8X") {
    width = (buf[24] | (buf[25] << 8) | (buf[26] << 16)) + 1;
    height = (buf[27] | (buf[28] << 8) | (buf[29] << 16)) + 1;
  }
  assert(
    width !== null && width > 0 && height !== null && height > 0,
    `Unable to read WebP dimensions from ${filePath}`,
  );

  let pos = 12;
  let foundExif = false;
  let userCommentJson = null;

  while (pos + 8 <= buf.length) {
    const fourcc = buf.toString("ascii", pos, pos + 4);
    const sz = buf.readUInt32LE(pos + 4);
    if (fourcc === "EXIF") {
      assert(sz > 32, `EXIF chunk too small (${sz} bytes) in ${filePath}`);
      let tiffStart = pos + 8;
      if (buf.toString("ascii", tiffStart, tiffStart + 6) === "Exif\0\0") {
        tiffStart += 6;
      }
      const tiffMagic = buf.toString("ascii", tiffStart, tiffStart + 2);
      assert(
        tiffMagic === "II" || tiffMagic === "MM",
        `Invalid TIFF byte-order '${tiffMagic}' in EXIF chunk of ${filePath}`,
      );
      const exifSlice = buf.subarray(pos + 8, pos + 8 + sz);
      const latinView = exifSlice.toString("latin1");
      assert(
        latinView.includes("CC-BY-4.0") || latinView.includes("Apache-2.0"),
        `EXIF chunk missing license disclosure in ${filePath}`,
      );
      const marker = "ASCII\0\0\0{";
      const markerIdx = latinView.indexOf(marker);
      assert(markerIdx >= 0, `EXIF chunk missing UserComment JSON payload in ${filePath}`);
      const jsonStart = markerIdx + "ASCII\0\0\0".length;
      let depth = 0;
      let inStr = false;
      let esc = false;
      let jsonEnd = -1;
      for (let i = jsonStart; i < latinView.length; i += 1) {
        const ch = latinView[i];
        if (esc) {
          esc = false;
          continue;
        }
        if (ch === "\\") {
          esc = true;
          continue;
        }
        if (ch === '"') {
          inStr = !inStr;
          continue;
        }
        if (!inStr) {
          if (ch === "{") depth += 1;
          else if (ch === "}") {
            depth -= 1;
            if (depth === 0) {
              jsonEnd = i + 1;
              break;
            }
          }
        }
      }
      assert(jsonEnd > jsonStart, `Unterminated UserComment JSON in EXIF chunk of ${filePath}`);
      userCommentJson = JSON.parse(
        Buffer.from(exifSlice.subarray(jsonStart, jsonEnd)).toString("utf8"),
      );
      foundExif = true;
      break;
    }
    pos += 8 + sz + (sz & 1);
  }

  assert(foundExif, `Missing EXIF chunk in ${filePath}`);
  return { width, height, bytes: buf.length, userComment: userCommentJson };
}

export async function verifyRepository({
  repoRoot = DEFAULT_REPO_ROOT,
  lockPath = path.join(repoRoot, "sources.lock.json"),
  noticesPath = path.join(repoRoot, "THIRD_PARTY_NOTICES.md"),
  skillsRoot = path.join(repoRoot, "skills"),
  runPythonNoticeCheck = true,
  checkPlurnk = true,
} = {}) {
  assert(fs.existsSync(lockPath), `Missing lockfile: ${lockPath}`);
  const lockData = JSON.parse(fs.readFileSync(lockPath, "utf8"));
  assert.equal(lockData.schemaVersion, 1, "sources.lock.json schemaVersion must be 1");
  assert(Array.isArray(lockData.publishedSkills), "sources.lock.json must list publishedSkills");

  if (runPythonNoticeCheck) {
    const venvPython = path.join(DEFAULT_REPO_ROOT, ".venv", "bin", "python");
    const pythonBin = fs.existsSync(venvPython) ? venvPython : "python3";
    execFileSync(
      pythonBin,
      ["-m", "tools.license_gate", "--lock", lockPath, "--notices", noticesPath, "--check"],
      { cwd: DEFAULT_REPO_ROOT, stdio: "pipe" },
    );
  }

  const expectedSkills = [...lockData.publishedSkills].sort();
  const actualSkillDirs = fs.existsSync(skillsRoot)
    ? fs
        .readdirSync(skillsRoot, { withFileTypes: true })
        .filter((d) => d.isDirectory() || d.isSymbolicLink())
        .map((d) => d.name)
        .sort()
    : [];

  assert.deepEqual(
    actualSkillDirs,
    expectedSkills,
    `Skills under ${skillsRoot} (${actualSkillDirs.join(", ")}) must match sources.lock.json publishedSkills (${expectedSkills.join(", ")})`,
  );

  const summary = {
    status: "ok",
    publishedSkills: expectedSkills,
    plurnkIntegration: {
      skillDirectory: false,
      skillSource: false,
      textMarkdown: false,
      imageFacts: false,
    },
    skills: {},
  };

  if (expectedSkills.length === 0) {
    return summary;
  }

  const linkRegex = /!?\[[^\]]*\]\(([^)#\s]+)(?:\s+"[^"]*")?(?:#[^)]*)?\)/gu;
  const skillUriRegex = /skill:\/\/([a-z0-9](?:[a-z0-9-]*[a-z0-9])?)\/([A-Za-z0-9_./-]*)/gu;
  const metaCommentRegex = /<!--\s*image-meta:\s*(\{[^\n]*?\})\s*-->/gu;

  for (const name of expectedSkills) {
    const sRoot = path.join(skillsRoot, name);
    assertInwardTree(sRoot);

    const skillMdPath = path.join(sRoot, "SKILL.md");
    assert(fs.existsSync(skillMdPath), `Missing SKILL.md in ${sRoot}`);
    const skillRaw = fs.readFileSync(skillMdPath, "utf8");
    const fmMatch = /^---\n([\s\S]*?)\n---\n([\s\S]*)$/u.exec(skillRaw);
    assert(fmMatch, `SKILL.md in '${name}' must begin with YAML frontmatter delimited by ---`);

    const fm = {};
    for (const line of fmMatch[1].split("\n")) {
      const m = /^([a-zA-Z0-9_-]+):\s*(.+)$/u.exec(line);
      if (m) fm[m[1]] = m[2].trim();
    }
    assert.equal(fm.name, name, `SKILL.md frontmatter name '${fm.name}' must match '${name}'`);
    assert(NAME_RE.test(fm.name) && fm.name.length <= 64, `Invalid skill slug '${fm.name}'`);
    assert(
      fm.description && fm.description.length > 0 && fm.description.length <= 1024,
      `SKILL.md description in '${name}' must be 1..1024 chars`,
    );

    const allFiles = walkFiles(sRoot);
    const skillMdFiles = allFiles.filter((f) => path.basename(f) === "SKILL.md");
    assert.equal(skillMdFiles.length, 1, `Expected exactly 1 SKILL.md inside skills/${name}`);

    const taxonomyPath = path.join(sRoot, "taxonomy.md");
    assert(fs.existsSync(taxonomyPath), `Missing taxonomy.md in skills/${name}`);

    const catalogPath = path.join(sRoot, "catalog.json");
    assert(fs.existsSync(catalogPath), `Missing catalog.json in skills/${name}`);
    const catalog = JSON.parse(fs.readFileSync(catalogPath, "utf8"));
    assert.equal(catalog.skill, name, `catalog.json skill '${catalog.skill}' must match '${name}'`);

    const indexedRelPaths = new Set(["SKILL.md", "taxonomy.md", "catalog.json"]);
    for (const groupKey of ["sections", "caseStudies", "labs", "references", "figures", "decks"]) {
      const entries = catalog[groupKey] ?? [];
      assert(Array.isArray(entries), `catalog.json '${groupKey}' must be an array when present`);
      for (const item of entries) {
        assert(
          typeof item.path === "string" && item.path.length > 0,
          `Missing path in catalog.${groupKey}`,
        );
        const abs = path.resolve(sRoot, item.path);
        assert(
          abs.startsWith(sRoot + path.sep),
          `catalog.json path escapes skill root: ${item.path}`,
        );
        assert(fs.existsSync(abs), `catalog.json path missing on disk: ${name}/${item.path}`);
        indexedRelPaths.add(path.relative(sRoot, abs).split(path.sep).join("/"));
      }
    }

    // Zero-orphan invariant
    for (const file of allFiles) {
      const rel = path.relative(sRoot, file).split(path.sep).join("/");
      assert(
        indexedRelPaths.has(rel),
        `Orphan unindexed file in skills/${name}: '${rel}' is missing from catalog.json`,
      );
    }

    const mdFiles = allFiles.filter((f) => f.endsWith(".md"));
    const webpFiles = allFiles.filter((f) => f.endsWith(".webp"));
    const webpFactsByAbs = new Map();

    for (const wf of webpFiles) {
      webpFactsByAbs.set(wf, inspectWebpHeaderAndExif(wf));
    }

    let checkedLinks = 0;
    let checkedSkillUris = 0;
    let checkedImages = 0;
    let checkedMeta = 0;
    let checkedDecks = 0;
    let totalDeckCards = 0;

    for (const mdFile of mdFiles) {
      const relMd = path.relative(sRoot, mdFile).split(path.sep).join("/");
      const rawContent = fs.readFileSync(mdFile, "utf8");

      for (const forbidden of FORBIDDEN_APP_COUPLING_PATTERNS) {
        assert(
          !forbidden.test(rawContent),
          `App-coupling / host-leak pattern ${forbidden} found in ${name}/${relMd}`,
        );
      }

      const isDeck = relMd.startsWith("decks/");
      if (isDeck) {
        const requireChoiceRationales =
          relMd.startsWith("decks/clinics/") || relMd.startsWith("decks/mocks/");
        const linted = lintAssessmentDeck(rawContent, {
          deckLabel: `${name}/${relMd}`,
          skillName: name,
          skillsRoot,
          requireHeading: true,
          requireChoiceRationales,
        });
        checkedDecks += 1;
        totalDeckCards += linted.stats.totalCards;
      }

      if (relMd.startsWith("reference/")) {
        assert(
          rawContent.includes("## Attribution & Provenance"),
          `Reference chapter ${name}/${relMd} is missing mandatory '## Attribution & Provenance' footer`,
        );
      }

      const stripped = stripCodeBlocks(rawContent);

      for (const match of stripped.matchAll(linkRegex)) {
        const fullToken = match[0];
        const target = match[1].trim();
        const isImg = fullToken.startsWith("![");

        if (target.startsWith("http://") || target.startsWith("https://") || target.startsWith("mailto:")) {
          assert(
            !isImg,
            `External hotlinked image is forbidden in ${name}/${relMd}: ${target}`,
          );
          continue;
        }
        if (target.startsWith("skill://")) {
          continue;
        }

        const resolved = path.resolve(path.dirname(mdFile), target);
        assert(
          resolved === sRoot || resolved.startsWith(sRoot + path.sep),
          `Relative link in ${name}/${relMd} escapes skill root: ${target}`,
        );
        assert(
          fs.existsSync(resolved),
          `Broken relative link in ${name}/${relMd}: '${target}' does not exist`,
        );
        checkedLinks += 1;

        if (isImg) {
          assert(!isDeck, `Deck ${name}/${relMd} must use skill:// image URIs, not relative '${target}'`);
          assert(target.endsWith(".webp"), `Image in ${name}/${relMd} must be .webp: ${target}`);
          checkedImages += 1;
        }
      }

      for (const uMatch of stripped.matchAll(skillUriRegex)) {
        const authority = uMatch[1];
        const subPath = uMatch[2].replace(/[.,;:]+$/u, "");
        if (!subPath || subPath.includes("*") || subPath.includes("<")) continue;
        const targetPath = path.resolve(skillsRoot, authority, subPath);
        const authRoot = path.resolve(skillsRoot, authority);
        assert(
          targetPath === authRoot || targetPath.startsWith(authRoot + path.sep),
          `skill:// URI escapes authority '${authority}' in ${name}/${relMd}`,
        );
        assert(
          fs.existsSync(targetPath),
          `Broken skill:// URI in ${name}/${relMd}: skill://${authority}/${subPath}`,
        );
        checkedSkillUris += 1;
      }

      if (!isDeck) {
        const docImageHrefs = [];
        for (const m of stripped.matchAll(linkRegex)) {
          if (m[0].startsWith("![")) docImageHrefs.push(m[1].trim());
        }
        const docMetas = [];
        for (const cm of rawContent.matchAll(metaCommentRegex)) {
          const parsedMeta = JSON.parse(cm[1]);
          docMetas.push(parsedMeta);
          checkedMeta += 1;
        }
        assert.equal(
          docImageHrefs.length,
          docMetas.length,
          `Every Markdown image (${docImageHrefs.length}) in ${name}/${relMd} must have a 1:1 paired <!-- image-meta --> comment (${docMetas.length})`,
        );
        for (let idx = 0; idx < docImageHrefs.length; idx += 1) {
          const href = docImageHrefs[idx];
          const meta = docMetas[idx];
          assert.equal(meta.file, href, `image-meta.file '${meta.file}' must match '${href}' in ${name}/${relMd}`);
          assert.equal(meta.skill, name, `image-meta.skill '${meta.skill}' must equal '${name}'`);
          assert(typeof meta.caption === "string" && meta.caption.length > 0, "image-meta.caption required");
          assert(Array.isArray(meta.labels) && meta.labels.length > 0, "image-meta.labels non-empty array required");
          assert(typeof meta.license === "string" && meta.license.length > 0, "image-meta.license required");
          const absImg = path.resolve(path.dirname(mdFile), href);
          const actualWebp = webpFactsByAbs.get(absImg);
          assert(actualWebp, `Missing inspected WebP facts for ${absImg}`);
          assert.equal(meta.width, actualWebp.width, `image-meta.width mismatch for ${href}`);
          assert.equal(meta.height, actualWebp.height, `image-meta.height mismatch for ${href}`);
        }
      }
    }

    assert.equal(
      checkedImages,
      checkedMeta,
      `Mismatch between non-deck Markdown images (${checkedImages}) and image-meta comments (${checkedMeta}) in ${name}`,
    );

    summary.skills[name] = {
      markdownFiles: mdFiles.length,
      webpFigures: webpFiles.length,
      decks: checkedDecks,
      deckCards: totalDeckCards,
      checkedRelativeLinks: checkedLinks,
      checkedSkillUris,
      checkedFiguresWithMeta: checkedMeta,
    };
  }

  // Dogfood Plurnk runtime packages when available on the host
  if (checkPlurnk) {
    if (fs.existsSync(PLURNK_AGENT_SKILLS_DIST)) {
      const { SkillDirectory } = await import(PLURNK_AGENT_SKILLS_DIST);
      for (const name of expectedSkills) {
        const loaded = await SkillDirectory.load(path.join(skillsRoot, name));
        assert.equal(loaded.document.name, name);
      }
      summary.plurnkIntegration.skillDirectory = true;
    }

    if (fs.existsSync(PLURNK_SKILLS_DIST)) {
      const { default: SkillSource } = await import(PLURNK_SKILLS_DIST);
      const source = new SkillSource(() => process.env);
      const opened = await source.open({ kind: "folder", location: skillsRoot });
      assert.equal(opened.invalid.length, 0, `Plurnk SkillSource reported invalid skills: ${JSON.stringify(opened.invalid)}`);
      assert.deepEqual(
        opened.skills.map((s) => s.name),
        expectedSkills,
      );
      await opened.close();
      summary.plurnkIntegration.skillSource = true;
    }

    if (fs.existsSync(PLURNK_MD_DIST)) {
      const { default: TextMarkdown } = await import(PLURNK_MD_DIST);
      const mdHandler = new TextMarkdown({ mimetype: "text/markdown", extensions: [".md"] });
      for (const name of expectedSkills) {
        const raw = fs.readFileSync(path.join(skillsRoot, name, "SKILL.md"), "utf8");
        const tree = mdHandler.deepJson(raw);
        assert.equal(tree.type, "document");
        assert(Array.isArray(tree.children) && tree.children.length > 0);
      }
      summary.plurnkIntegration.textMarkdown = true;
    }

    if (fs.existsSync(PLURNK_IMG_DIST)) {
      const { default: ImageHandler } = await import(PLURNK_IMG_DIST);
      const webpHandler = new ImageHandler({ mimetype: "image/webp", extensions: [".webp"] });
      for (const name of expectedSkills) {
        const sRoot = path.join(skillsRoot, name);
        const webps = walkFiles(sRoot).filter((f) => f.endsWith(".webp"));
        for (const wf of webps) {
          const facts = webpHandler.facts(new Uint8Array(fs.readFileSync(wf)));
          assert.equal(facts.format, "webp");
          assert(facts.width > 0 && facts.height > 0, `Plurnk ImageHandler failed dimensions on ${wf}`);
          assert(facts.exif?.ImageDescription, `Plurnk ImageHandler missing ImageDescription on ${wf}`);
          assert(facts.exif?.Artist, `Plurnk ImageHandler missing Artist on ${wf}`);
          assert(facts.exif?.Copyright, `Plurnk ImageHandler missing Copyright on ${wf}`);
          assert(facts.exif?.UserComment, `Plurnk ImageHandler missing UserComment on ${wf}`);
          const parsedComment = JSON.parse(facts.exif.UserComment);
          assert.equal(parsedComment.skill, name);
        }
      }
      summary.plurnkIntegration.imageFacts = true;
    }
  }

  return summary;
}

if (process.argv[1] && import.meta.url === pathToFileURL(path.resolve(process.argv[1])).href) {
  const result = await verifyRepository();
  console.log(JSON.stringify(result, null, 2));
}
