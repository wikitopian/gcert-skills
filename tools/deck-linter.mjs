// Copyright 2026 Matthew Parrott / PossumTech Laboratories, LLC
// SPDX-License-Identifier: Apache-2.0

import fs from "node:fs";
import path from "node:path";

export const MAXIMUM_DECK_CONTENT_LENGTH = 256_000;
export const MAXIMUM_DECK_CARDS = 64;

const FENCE_OPEN_RE = /^(\s*)(`{3,}|~{3,})/u;
const CARD_DIVIDER_RE = /^\s*---\s*$/u;
const HEADING_RE = /^\s*#{1,6}\s+(.+?)\s*#*\s*$/u;
const CHOICE_RE = /^\s*[-*+]\s+\[([ xX])\]\s+(.+?)\s*$/u;
const FEEDBACK_RE = /^\s*>\s?(.*)$/u;
const INPUT_TAG_RE = /<input\b([^>]*)>/giu;
const TEXTAREA_TAG_RE = /<textarea\b([^>]*)>([\s\S]*?)<\/textarea>/giu;
const IMAGE_LINK_RE = /!\[([^\]]*)\]\(([^)#\s]+)(?:\s+"[^"]*")?\)/gu;
const SKILL_MEDIA_URI_RE =
  /^skill:\/\/([a-z0-9](?:[a-z0-9-]*[a-z0-9])?)\/([A-Za-z0-9._/-]+\.webp)$/u;

export class DeckLintError extends Error {
  constructor(message) {
    super(message);
    this.name = "DeckLintError";
  }
}

function extractAttr(attrs, attrName) {
  const dq = new RegExp(`\\b${attrName}\\s*=\\s*"([^"]*)"`, "iu").exec(attrs);
  if (dq?.[1] !== undefined) return dq[1];
  const sq = new RegExp(`\\b${attrName}\\s*=\\s*'([^']*)'`, "iu").exec(attrs);
  if (sq?.[1] !== undefined) return sq[1];
  const uq = new RegExp(`\\b${attrName}\\s*=\\s*([^\\s"'=<>\`]+)`, "iu").exec(attrs);
  if (uq?.[1] !== undefined) return uq[1];
  return null;
}

export function splitDeckCardsOutsideFences(markdown) {
  const lines = markdown.replace(/\r\n?/gu, "\n").split("\n");
  const cards = [];
  let current = [];
  let activeFence = null;

  for (const line of lines) {
    const fenceMatch = FENCE_OPEN_RE.exec(line);
    if (fenceMatch?.[2]) {
      const marker = fenceMatch[2];
      const ch = marker[0];
      if (!activeFence) {
        activeFence = marker;
      } else if (activeFence[0] === ch && marker.length >= activeFence.length) {
        activeFence = null;
      }
      current.push(line);
      continue;
    }

    if (!activeFence && CARD_DIVIDER_RE.test(line)) {
      const candidate = current.join("\n").trim();
      if (candidate) cards.push(candidate);
      current = [];
      continue;
    }
    current.push(line);
  }

  if (activeFence) {
    throw new DeckLintError(`Unclosed code fence (${activeFence}) in assessment deck.`);
  }
  const tail = current.join("\n").trim();
  if (tail) cards.push(tail);
  return cards;
}

function stripFencedCode(markdown) {
  const lines = markdown.split("\n");
  const out = [];
  let activeFence = null;
  for (const line of lines) {
    const fenceMatch = FENCE_OPEN_RE.exec(line);
    if (fenceMatch?.[2]) {
      const marker = fenceMatch[2];
      if (!activeFence) {
        activeFence = marker;
      } else if (activeFence[0] === marker[0] && marker.length >= activeFence.length) {
        activeFence = null;
      }
      continue;
    }
    if (!activeFence) out.push(line);
  }
  return out.join("\n");
}

export function lintAssessmentDeck(
  rawMarkdown,
  {
    deckLabel = "deck",
    skillName = null,
    skillsRoot = null,
    requireHeading = true,
    requireChoiceRationales = false,
  } = {},
) {
  if (typeof rawMarkdown !== "string" || !rawMarkdown.trim()) {
    throw new DeckLintError(`${deckLabel}: deck content must be a non-empty Markdown string.`);
  }
  const trimmed = rawMarkdown.trim();
  if (trimmed.length > MAXIMUM_DECK_CONTENT_LENGTH) {
    throw new DeckLintError(
      `${deckLabel}: deck length (${trimmed.length}) exceeds ${MAXIMUM_DECK_CONTENT_LENGTH} chars.`,
    );
  }

  const rawCards = splitDeckCardsOutsideFences(trimmed);
  if (rawCards.length === 0) {
    throw new DeckLintError(`${deckLabel}: deck contains zero cards.`);
  }
  if (rawCards.length > MAXIMUM_DECK_CARDS) {
    throw new DeckLintError(
      `${deckLabel}: deck card count (${rawCards.length}) exceeds ${MAXIMUM_DECK_CARDS}.`,
    );
  }

  const parsedCards = [];
  const stats = {
    totalCards: rawCards.length,
    readingCards: 0,
    choiceCards: 0,
    multiSelectCards: 0,
    exactInputCards: 0,
    openInputCards: 0,
    gradableCards: 0,
  };

  for (let i = 0; i < rawCards.length; i += 1) {
    const cardNum = i + 1;
    const rawCard = rawCards[i];
    const lines = rawCard.split("\n");
    let activeFence = null;
    let heading = null;
    let lastChoice = null;
    const choices = [];
    const nonFenceBodyLines = [];

    for (const line of lines) {
      const fenceMatch = FENCE_OPEN_RE.exec(line);
      if (fenceMatch?.[2]) {
        const marker = fenceMatch[2];
        if (!activeFence) {
          activeFence = marker;
        } else if (activeFence[0] === marker[0] && marker.length >= activeFence.length) {
          activeFence = null;
        }
        lastChoice = null;
        continue;
      }
      if (activeFence) continue;

      if (!heading) {
        const hMatch = HEADING_RE.exec(line);
        if (hMatch?.[1]) heading = hMatch[1].trim();
      }

      const cMatch = CHOICE_RE.exec(line);
      if (cMatch?.[1] !== undefined && cMatch[2] !== undefined) {
        const choice = {
          label: cMatch[2].trim(),
          correct: cMatch[1].toLowerCase() === "x",
          feedbackLines: [],
        };
        choices.push(choice);
        lastChoice = choice;
        continue;
      }

      if (lastChoice) {
        const fbMatch = FEEDBACK_RE.exec(line);
        if (fbMatch?.[1] !== undefined) {
          lastChoice.feedbackLines.push(fbMatch[1]);
          continue;
        }
        if (line.trim() === "") continue;
        lastChoice = null;
      }

      nonFenceBodyLines.push(line);
    }

    if (requireHeading && !heading) {
      throw new DeckLintError(`${deckLabel} Card ${cardNum}: missing ATX heading (## or ###).`);
    }

    const unfenced = nonFenceBodyLines.join("\n");
    const inputMatches = [...unfenced.matchAll(INPUT_TAG_RE)];
    const textareaMatches = [...unfenced.matchAll(TEXTAREA_TAG_RE)];

    const widgetKinds = [
      ...(choices.length > 0 ? ["choices"] : []),
      ...(inputMatches.length > 0 ? ["input"] : []),
      ...(textareaMatches.length > 0 ? ["textarea"] : []),
    ];
    if (widgetKinds.length > 1) {
      throw new DeckLintError(
        `${deckLabel} Card ${cardNum}: mixes multiple widget types (${widgetKinds.join(", ")}); at most one widget is allowed per card.`,
      );
    }
    if (inputMatches.length > 1) {
      throw new DeckLintError(
        `${deckLabel} Card ${cardNum}: contains ${inputMatches.length} <input> tags; at most 1 is allowed.`,
      );
    }
    if (textareaMatches.length > 1) {
      throw new DeckLintError(
        `${deckLabel} Card ${cardNum}: contains ${textareaMatches.length} <textarea> tags; at most 1 is allowed.`,
      );
    }

    // Validate any image URIs inside the card (outside code fences)
    const stripped = stripFencedCode(rawCard);
    for (const imgMatch of stripped.matchAll(IMAGE_LINK_RE)) {
      const target = imgMatch[2].trim();
      const uriMatch = SKILL_MEDIA_URI_RE.exec(target);
      if (!uriMatch) {
        throw new DeckLintError(
          `${deckLabel} Card ${cardNum}: image '${target}' must use canonical 'skill://<skill>/images/<file>.webp' URI inside assessment decks.`,
        );
      }
      const [, refSkill, subPath] = uriMatch;
      if (skillName && refSkill !== skillName && !skillsRoot) {
        throw new DeckLintError(
          `${deckLabel} Card ${cardNum}: cross-skill URI '${target}' cannot be verified without skillsRoot.`,
        );
      }
      if (skillsRoot) {
        const diskTarget = path.resolve(skillsRoot, refSkill, subPath);
        const expectedRoot = path.resolve(skillsRoot, refSkill);
        if (
          (!diskTarget.startsWith(expectedRoot + path.sep) && diskTarget !== expectedRoot) ||
          !fs.existsSync(diskTarget)
        ) {
          throw new DeckLintError(
            `${deckLabel} Card ${cardNum}: image URI '${target}' does not exist at ${diskTarget}.`,
          );
        }
      }
    }

    let kind = "reading";
    let multiSelect = false;
    let gradable = false;

    if (choices.length > 0) {
      kind = "choices";
      const correctCount = choices.filter((c) => c.correct).length;
      const distractorCount = choices.length - correctCount;
      if (correctCount === 0) {
        throw new DeckLintError(
          `${deckLabel} Card ${cardNum}: choice card must mark at least one '[x]' correct answer.`,
        );
      }
      if (distractorCount === 0) {
        throw new DeckLintError(
          `${deckLabel} Card ${cardNum}: choice card must include at least one '[ ]' distractor.`,
        );
      }
      const normalizedLabels = new Set();
      for (const c of choices) {
        const norm = c.label.toLowerCase().replace(/\s+/gu, " ");
        if (normalizedLabels.has(norm)) {
          throw new DeckLintError(
            `${deckLabel} Card ${cardNum}: duplicate choice label '${c.label}'.`,
          );
        }
        normalizedLabels.add(norm);
        if (requireChoiceRationales && c.feedbackLines.join(" ").trim().length === 0) {
          throw new DeckLintError(
            `${deckLabel} Card ${cardNum}: choice '${c.label.slice(0, 50)}' is missing a '> rationale' feedback blockquote.`,
          );
        }
      }
      multiSelect = correctCount >= 2;
      gradable = true;
      stats.choiceCards += 1;
      if (multiSelect) stats.multiSelectCards += 1;
      stats.gradableCards += 1;
    } else if (inputMatches.length === 1) {
      const attrs = inputMatches[0][1] ?? "";
      const rawAnswer = extractAttr(attrs, "value") ?? extractAttr(attrs, "data-answer") ?? "";
      const accepted = rawAnswer
        .split("|")
        .map((s) => s.trim())
        .filter(Boolean);
      if (accepted.length === 0) {
        throw new DeckLintError(
          `${deckLabel} Card ${cardNum}: <input> card must specify non-empty value="..." accepted answer(s); use <textarea> for open-ended responses.`,
        );
      }
      kind = "exact_input";
      gradable = true;
      stats.exactInputCards += 1;
      stats.gradableCards += 1;
    } else if (textareaMatches.length === 1) {
      kind = "open_input";
      gradable = false;
      stats.openInputCards += 1;
    } else {
      kind = "reading";
      gradable = false;
      stats.readingCards += 1;
    }

    parsedCards.push({
      cardNumber: cardNum,
      title: heading,
      kind,
      multiSelect,
      gradable,
      choiceCount: choices.length,
    });
  }

  return { cards: parsedCards, stats };
}
