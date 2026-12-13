"""Extract translatable messages into po/greatgramps.pot.

Sources:
  * templates: _("...") and ngettext("...", "...", n) calls
  * Python:    _('...') calls, plus the fixed label tables used at run time
"""
import ast
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PKG = ROOT / 'greatgramps'
OUT = ROOT / 'po' / 'greatgramps.pot'

# Fixed labels that are translated at run time (not literal _() calls).
RUNTIME_LABELS = [
    # navigation (build.py NAV_LABELS)
    'Home', 'My tree', 'Me', 'Explore', 'People', 'Places', 'Events', 'Census', 'Cemeteries',
    'Birthdays', 'Surnames',
    # event types (gramps_data EVENT_TYPE_LABELS) and family relationship labels
    'Birth', 'Death', 'Burial', 'Cremation', 'Baptism', 'Confirmation', 'Marriage', 'Divorce',
    'Occupation', 'Residence', 'Census', 'Military service', 'Education', 'Graduation', 'Retirement',
    'Married', 'Unmarried', 'Civil union', 'Unknown', 'Child born', 'Probate',
    # months (short and full)
    'Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec',
    'January', 'February', 'March', 'April', 'June', 'July', 'August', 'September', 'October',
    'November', 'December',
    # fixed labels on person and place pages
    '[Unknown]', 'Profile', 'Ancestor tree', 'Descendant tree', 'Hourglass tree',
    'Ancestry', 'Find a Grave', 'Birth name', 'Married name', 'Also Known As', 'Nickname',
    'Call Name', 'Partners', 'Married', 'Not yet born', 'Deceased',
    # Gramps name types (gramps_data) and the steps of the relationship path (link labels)
    'Birth Name', 'Married Name', 'Custom',
    'mother', 'father', 'parent', 'parents', 'daughter', 'son', 'child', 'wife', 'husband',
    'spouse', 'partner',
    # place types (Gramps standard place type names)
    'Country', 'State', 'County', 'City', 'Parish', 'Locality', 'Street', 'Province', 'Town',
    'Village', 'Hamlet', 'Farm', 'Building', 'Cemetery', 'Church', 'Region', 'Department',
    'Municipality', 'Borough', 'District', 'Neighborhood', 'Number', 'Unknown',
]

CALL_RE = re.compile(r'''(?<![\w.])_\(\s*(?P<q>["'])(?P<msg>(?:\\.|(?!(?P=q)).)*?)(?P=q)\s*\)''')
NGETTEXT_RE = re.compile(
    r'''ngettext\(\s*(?P<q1>["'])(?P<s>(?:\\.|(?!(?P=q1)).)*?)(?P=q1)\s*,\s*(?P<q2>["'])(?P<p>(?:\\.|(?!(?P=q2)).)*?)(?P=q2)''')


def unescape(s):
    return s.replace("\\'", "'").replace('\\"', '"')


def collect():
    found = {}          # msgid -> set of source refs
    plurals = {}        # singular -> plural
    for path in sorted(PKG.rglob('*')):
        if path.suffix not in ('.pt', '.py') or 'locale' in path.parts:
            continue
        text = path.read_text(encoding='utf-8')
        rel = path.relative_to(ROOT)
        for m in CALL_RE.finditer(text):
            found.setdefault(unescape(m.group('msg')), set()).add(str(rel))
        for m in NGETTEXT_RE.finditer(text):
            s, p = unescape(m.group('s')), unescape(m.group('p'))
            found.setdefault(s, set()).add(str(rel))
            plurals[s] = p
    # Count-dependent labels used from scripts and templates (singular -> plural).
    plurals.update({'cemetery': 'cemeteries', 'common ancestor': 'common ancestors'})
    for label in RUNTIME_LABELS:
        found.setdefault(label, set()).add('runtime label')
    for label in ('cemetery', 'cemeteries', 'Show', 'child', 'children', 'Hide parents', 'Show parents', 'Hide children',
                  'Centre the tree on', 'Toggle tabs', 'Married name', 'Birth name', 'Married',
                  'Partners', 'Ancestors', 'Descendants', 'Living', 'Has image', 'No image', 'of',
                  'cemetery', 'cemeteries'):
        found.setdefault(label, set()).add('page script')
    return found, plurals


def po_escape(s):
    return s.replace('\\', '\\\\').replace('"', '\\"').replace('\n', '\\n')


def write_pot(found, plurals):
    lines = [
        '# Translation template for greatgramps.',
        'msgid ""',
        'msgstr ""',
        '"Project-Id-Version: greatgramps\\n"',
        '"Content-Type: text/plain; charset=UTF-8\\n"',
        '"Content-Transfer-Encoding: 8bit\\n"',
        '',
    ]
    for msg in sorted(found, key=lambda m: m.lower()):
        refs = ' '.join(sorted(found[msg]))[:200]
        lines.append(f'#: {refs}')
        if msg in plurals:
            lines.append(f'msgid "{po_escape(msg)}"')
            lines.append(f'msgid_plural "{po_escape(plurals[msg])}"')
            lines.append('msgstr[0] ""')
            lines.append('msgstr[1] ""')
            lines.append('msgstr[2] ""')
        else:
            lines.append(f'msgid "{po_escape(msg)}"')
            lines.append('msgstr ""')
        lines.append('')
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text('\n'.join(lines), encoding='utf-8')
    return len(found)


if __name__ == '__main__':
    found, plurals = collect()
    print(f'{write_pot(found, plurals)} messages written to {OUT}')
