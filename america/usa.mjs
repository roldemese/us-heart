#!/usr/bin/env node
/**
 * usa / america: one-command entry to the U.S. civic architecture.
 * Read-only. No network. No writes. DRAFT.
 *
 *   npm run USA
 *   npm run usa -- succession
 *   node america/usa.mjs find quorum
 */
import { existsSync, readFileSync, statSync } from 'node:fs'
import { dirname, join, relative } from 'node:path'
import { fileURLToPath } from 'node:url'

const america = dirname(fileURLToPath(import.meta.url))
const repo = join(america, '..')
const heart = join(america, '..')
const coverPath = join(america, 'COVER_SHEET.md')

const LAYERS = [
  {
    key: 'constitution',
    n: 1,
    line: 'The founding text: vacancy, succession, three branches',
    status: 'complete',
    site: 'america/01_constitution/',
    source: 'constitution/',
    files: ['constitution/constitution.md', 'constitution/VERIFICATION.md'],
  },
  {
    key: 'succession',
    n: 2,
    line: 'Who becomes President, in order (3 U.S.C. 19)',
    status: 'partial',
    site: 'america/02_presidential_succession/',
    source: 'succession/',
    files: ['succession/SUCCESSION_LINE.md', 'succession/VACANCY_TRACKER.md', 'america/OFFICEHOLDERS.md'],
  },
  {
    key: 'government',
    n: 3,
    line: "Federal tree and each department's succession",
    status: 'partial',
    site: 'america/03_government_map/',
    source: 'federal_tree/ + agency_succession/',
    files: ['federal_tree/federal_tree.md', 'agency_succession/AGENCY_ORDERS.md'],
  },
  {
    key: 'functions',
    n: 4,
    line: 'Essential functions and the policy stack',
    status: 'partial',
    site: 'america/04_keeping_government_running/',
    source: 'essential_functions/ + policy_stack/',
    files: ['essential_functions/ESSENTIAL_FUNCTIONS.md', 'policy_stack/POLICY_STACK.md'],
  },
  {
    key: 'branches',
    n: 5,
    line: 'Congress and the courts',
    status: 'partial',
    site: 'america/05_three_branches/',
    source: 'three_branch/',
    files: ['three_branch/THREE_BRANCH_CONTINUITY.md'],
  },
  {
    key: 'military',
    n: 6,
    line: 'The armed forces as an org chart (no operations)',
    status: 'mostly complete',
    site: 'america/06_military_org_chart/',
    source: 'military/',
    files: [
      'military/military_tree.md',
      'military/who_commands_in_a_crisis.md',
      'military/legal_backbone.md',
      'america/06_military_org_chart/leaders_public.csv',
    ],
  },
  {
    key: 'code',
    n: 7,
    line: 'U.S. Code manifest (release point PL 119-149)',
    status: 'complete: manifest',
    site: 'america/07_us_code/',
    source: 'us_code/',
    files: ['us_code/README.md', 'us_code/MANIFEST.md'],
  },
  {
    key: 'california',
    n: 8,
    line: 'First state layer',
    status: 'partial',
    site: 'america/08_states/california/',
    source: 'california/',
    files: ['california/CA_CONTINUITY.md'],
  },
  {
    key: 'timeline',
    n: 9,
    line: 'What changed, day by day',
    status: 'running',
    site: 'america/09_timeline/',
    source: 'timeline/',
    files: ['timeline/INDEX.md'],
  },
]

const SOURCES = [
  ['Constitution', 'https://www.archives.gov/founding-docs/constitution-transcript'],
  ['3 U.S.C. 19', 'https://www.govinfo.gov/content/pkg/USCODE-2023-title3/html/USCODE-2023-title3-chap1-sec19.htm'],
  ['U.S. Code downloads', 'https://uscode.house.gov/download.html'],
  ['FEMA continuity resources', 'https://www.fema.gov/emergency-managers/national-preparedness/continuity/documents'],
  ['Nominations and bills', 'https://www.congress.gov/'],
  ['Executive orders', 'https://www.federalregister.gov/'],
  ['California law', 'https://leginfo.legislature.ca.gov/'],
  ['USA.gov branches', 'https://www.usa.gov/branches-of-government'],
  ['USA.gov agency index', 'https://www.usa.gov/agency-index'],
  ['USA.gov site map', 'https://www.usa.gov/sitemap.xml'],
  ['USA.gov succession', 'https://www.usa.gov/presidential-succession'],
  ['USA.gov states', 'https://www.usa.gov/state-governments'],
]

const byKey = new Map(LAYERS.map((layer) => [layer.key, layer]))

function show(abs) {
  return relative(repo, abs).split('\\').join('/')
}

function read(abs) {
  try {
    return readFileSync(abs, 'utf8')
  } catch {
    return null
  }
}

function banner() {
  console.log('AMERICA: how the U.S. government keeps going            (DRAFT, public sources only)\n')
}

function home() {
  banner()
  console.log('america/')
  LAYERS.forEach((layer) => {
    const branch = '├──'
    const pipe = '│  '
    console.log(`${branch} ${layer.n} ${layer.key.padEnd(13)}${layer.line.padEnd(58)}[${layer.status}]`)
    console.log(`${pipe}  ${layer.site} -> ${layer.source}`)
  })
  console.log('└── sources       Saved official texts, as links                        [index]')
  console.log('    america/10_sources/ -> evidence/')
  console.log('\nBackbone: america/BACKBONE.md')
  console.log('USA.gov site map and agency index. america.gov has no strand map.')
  console.log('Try: npm run USA -- succession | npm run USA -- find quorum | npm run USA -- cover | npm run USA -- status')
}

function layer(key) {
  const row = byKey.get(key)
  banner()
  console.log(`${row.n}. ${row.key}: ${row.line}  [${row.status}]\n`)
  console.log(`   ${row.site} -> ${row.source}`)
  for (const rel of row.files) {
    const abs = join(heart, rel)
    const text = read(abs)
    if (text == null) {
      console.log(` - ${rel}: not found`)
      continue
    }
    const head = text.split('\n').find((line) => line.startsWith('#'))
    const title = head ? head.replace(/^#+\s*/, '').trim() : rel
    const verified = (text.match(/\bVERIFIED/g) || []).length
    const unverified = (text.match(/UNVERIFIED/g) || []).length
    console.log(` - ${title}`)
    console.log(`   ${show(abs)}`)
    console.log(`   VERIFIED mentions ~${verified}, UNVERIFIED mentions ${unverified}`)
  }
}

function find(term) {
  const needle = term.toLowerCase()
  let hits = 0
  for (const row of LAYERS) {
    for (const rel of row.files) {
      const text = read(join(heart, rel))
      if (!text) continue
      const lines = text.split('\n')
      for (let i = 0; i < lines.length; i += 1) {
        if (!lines[i].toLowerCase().includes(needle)) continue
        console.log(`${rel}:${i + 1}: ${lines[i].trim().slice(0, 140)}`)
        hits += 1
        if (hits >= 20) {
          console.log('(first 20 hits)')
          return
        }
      }
    }
  }
  if (!hits) console.log('no hits')
}

function status() {
  banner()
  for (const row of LAYERS) {
    for (const rel of row.files) {
      const abs = join(heart, rel)
      const text = read(abs)
      if (text == null) {
        console.log(` ${row.n} ${row.key.padEnd(13)}MISSING ${rel}`)
        continue
      }
      const modified = new Date(statSync(abs).mtimeMs).toISOString().slice(0, 10)
      const unverified = (text.match(/UNVERIFIED/g) || []).length
      console.log(` ${row.n} ${row.key.padEnd(13)}${rel.padEnd(48)}unverified=${String(unverified).padEnd(3)} modified ${modified}`)
    }
  }
}

function help() {
  const keys = LAYERS.map((row) => row.key).join('|')
  console.log(`USA [cover|status|sources|pdf|find <word>|${keys}]`)
  console.log('npm run USA    (npm run usa is the same command)')
}

function main(argv) {
  if (!argv.length) {
    home()
    return
  }
  const command = argv[0].toLowerCase()
  if (command === '-h' || command === '--help' || command === 'help') {
    help()
    return
  }
  if (command === 'cover') {
    const text = read(coverPath)
    console.log(text == null ? 'cover sheet not found' : text.replace(/\s*$/, ''))
    return
  }
  if (command === 'status') {
    status()
    return
  }
  if (command === 'sources') {
    for (const [name, url] of SOURCES) console.log(`${name.padEnd(28)}${url}`)
    return
  }
  if (command === 'pdf') {
    const pdf = join(america, 'report', 'america_report.pdf')
    console.log(existsSync(pdf) ? show(pdf) : 'not built yet; see america/report/COMPILE_PLAN.md')
    return
  }
  if (command === 'find') {
    if (argv.length < 2) {
      console.log('usage: usa find <word>')
      return
    }
    find(argv.slice(1).join(' '))
    return
  }
  if (byKey.has(command)) {
    layer(command)
    return
  }
  console.log(`unknown command: ${command}. Try: usa --help`)
}

main(process.argv.slice(2))
