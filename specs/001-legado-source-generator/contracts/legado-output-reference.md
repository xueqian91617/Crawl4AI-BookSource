# Legado Book Source Output Reference

**Feature**: 001-legado-source-generator  
**Date**: 2025-02-15

## Purpose

Generated book source JSON MUST conform to the Legado book source specification so that the file is directly importable into Legado. This document summarizes the required shape; the authoritative reference is the Legado rule tutorial and existing book sources.

## Authoritative References

- **Rule/source tutorial**: https://mgz0227.github.io/The-tutorial-of-Legado/Rule/source.html
- **Example source**: https://legado.aoaostar.com/sources/b778fe6b.json

## Core Fields (constitution and spec)

| Field | Description | Required |
|-------|-------------|----------|
| bookSourceType | Type (e.g. 0) | Yes |
| name / bookSourceName | Display name | Yes |
| url / bookSourceUrl | Base URL of site | Yes |
| searchUrl | Search rule (URL + result list rules) | Yes |
| bookInfo | Book detail page rules | Yes |
| toc | Table-of-contents rules | Yes |
| content | Chapter content rules | Yes |
| discovery / exploreUrl | Discovery/explore rules | Yes |

## Format

- **Encoding**: UTF-8 JSON.
- **Structure**: Legado accepts a single book source object or an array of one (or more) book source objects. Common pattern in examples: array of one object.
- **Naming**: Output file name `{domain}_legado_source.json` (domain derived from input URL).

## Syntax Rules (constitution I)

- Rule variables, regex replacement, selector priority, and pagination MUST match official Legado rules.
- No subset or superset: output MUST be directly importable into Legado.
- Implementation MUST validate or test output (e.g. contract test, or self-test module) to ensure compliance.

## Structured Rules (reference alignment)

To align with community book sources (e.g. `github/bookSource.json`), output SHOULD support Legado’s **structured rule objects** in addition to flat rule strings:

| Structured field | Description | Flat fallback |
|------------------|-------------|----------------|
| ruleSearch | bookList, bookUrl, name, author, coverUrl, lastChapter, kind | searchUrl + inline rules |
| ruleBookInfo | name, author, coverUrl, intro, tocUrl, kind, lastChapter, wordCount | bookInfo |
| ruleToc | chapterList, chapterName, chapterUrl | toc |
| ruleContent | content, imageStyle | content |
| ruleExplore | bookList, bookUrl, name, author, coverUrl, intro, kind, lastChapter | exploreUrl |

- When structured rules are present, Legado uses them; flat bookInfo/toc/content can be omitted.
- Selector values in each sub-field follow Legado rule syntax (e.g. `class.read-content@html##regex`, `id.readerlist@tag.li`).
- **searchUrl** should use `{{key}}` for the search key (not `{key}`).
- **exploreUrl** when present is a multi-line string: `分类名::path/{{page}}/\n...`.

## Implementation Note

Implementors should load the Legado tutorial and at least one example JSON (e.g. b778fe6b.json or github/bookSource.json) and ensure generated output matches the same structure and field semantics. Contract tests in `tests/contract/` can assert presence and basic shape of required fields. Prefer emitting ruleSearch/ruleBookInfo/ruleToc/ruleContent/ruleExplore when extractors provide per-field selectors.
