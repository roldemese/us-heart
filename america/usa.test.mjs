import assert from 'node:assert/strict'
import { spawnSync } from 'node:child_process'
import { readFileSync } from 'node:fs'
import { dirname, join } from 'node:path'
import test from 'node:test'
import { fileURLToPath } from 'node:url'

const here = dirname(fileURLToPath(import.meta.url))
const repo = join(here, '..')
const script = join(here, 'usa.mjs')
const build = join(here, 'report', 'build.py')

function run(args) {
  return spawnSync(process.execPath, [script, ...args], { cwd: repo, encoding: 'utf8' })
}

test('usa prints the civic tree and the strand paths', () => {
  const result = run([])
  assert.equal(result.status, 0)
  assert.match(result.stdout, /AMERICA: how the U\.S\. government keeps going/)
  for (const key of ['constitution', 'succession', 'government', 'functions', 'branches', 'military', 'code', 'california', 'timeline']) {
    assert.match(result.stdout, new RegExp(`\\b${key}\\b`))
  }
  assert.match(result.stdout, /america\/01_constitution\/ -> constitution\//)
  assert.match(result.stdout, /america\/06_military_org_chart\/ -> military\//)
  assert.match(result.stdout, /america\/10_sources\/ -> evidence\//)
  assert.match(result.stdout, /BACKBONE\.md/)
  assert.doesNotMatch(result.stdout, /leaders\.csv/)
  assert.doesNotMatch(result.stdout, /installations\.csv/)
})

test('usa cover, sources, pdf, and find stay read-only', () => {
  const cover = run(['cover'])
  assert.equal(cover.status, 0)
  assert.match(cover.stdout, /how the U\.S\. government keeps going/)
  assert.match(cover.stdout, /UNVERIFIED/)
  const sources = run(['sources'])
  assert.match(sources.stdout, /fema\.gov\/emergency-managers\/national-preparedness\/continuity\/documents/)
  assert.match(sources.stdout, /USCODE-2023-title3-chap1-sec19\.htm/)
  const pdf = run(['pdf'])
  assert.equal(pdf.status, 0)
  assert.match(pdf.stdout, /america\/report\/america_report\.pdf/)
  const found = run(['find', 'quorum'])
  assert.equal(found.status, 0)
  assert.match(found.stdout, /three_branch\/THREE_BRANCH_CONTINUITY\.md:\d+:/)
  const military = run(['military'])
  assert.equal(military.status, 0)
  assert.doesNotMatch(military.stdout, /leaders\.csv/)
  assert.doesNotMatch(military.stdout, /installations\.csv/)
  const unknown = run(['no-such-layer'])
  assert.equal(unknown.status, 0)
  assert.match(unknown.stdout, /unknown command/)
})

test('the public org chart copies grades and omits the hq column', () => {
  const probe = spawnSync('python3', ['-c', `
import csv
from pathlib import Path
root = Path(${JSON.stringify(repo)})
src = list(csv.DictReader((root / "military/orgs.csv").open(newline="", encoding="utf-8")))
pub_path = root / "america/06_military_org_chart/orgs_public.csv"
pub = list(csv.DictReader(pub_path.open(newline="", encoding="utf-8")))
header = pub_path.read_text(encoding="utf-8").splitlines()[0].split(",")
assert header == ["id","parent_id","name","echelon","service","type","legal_basis","status","parent_check"]
assert "hq" not in header and "notes" not in header
assert len(src) == len(pub) == 502
for a, b in zip(src, pub):
    assert a["id"] == b["id"]
    assert a["echelon"] == b["echelon"]
    assert a["parent_check"] == b["parent_check"]
print("ok")
`], { encoding: 'utf8' })
  assert.equal(probe.status, 0, probe.stderr)
  assert.match(probe.stdout, /ok/)
})

test('the report stub checks the plan and does not write into the repo', () => {
  const result = spawnSync('python3', [build, '--check'], { cwd: repo, encoding: 'utf8' })
  assert.equal(result.status, 0, result.stderr)
  assert.match(result.stdout, /cap 200/)
  assert.match(result.stdout, /Not built/)
  assert.doesNotMatch(result.stdout, /installations\.csv/)
})
