"""Translation support for the generated site.

Labels in the code and templates are written in English. Display text is looked
up in gettext catalogues stored in ``greatgramps/locale/<lang>/LC_MESSAGES/``.
Only fixed labels are translated; names, places, tags and other user data are
never passed through the catalogue.

Usage::

    from greatgramps.i18n import set_language, _
    set_language('pl')
    _('Births')   # -> 'Urodziny' when the Polish catalogue is loaded

Kinship terms and generation headings need grammar a plain catalogue cannot
express (gendered nouns, "pra-" prefixes, ordinal cousins), so each language
has its own formatter below. English output matches the original wording.
"""
import gettext
import re
from pathlib import Path

LOCALE_DIR = Path(__file__).parent / 'locale'
DOMAIN = 'greatgramps'
DEFAULT_LANGUAGE = 'en'

_current = DEFAULT_LANGUAGE
_translation = gettext.NullTranslations()


def available_languages():
    """Language codes that have a compiled catalogue, plus the English default."""
    langs = {DEFAULT_LANGUAGE}
    if LOCALE_DIR.exists():
        for mo in LOCALE_DIR.glob(f'*/LC_MESSAGES/{DOMAIN}.mo'):
            langs.add(mo.parent.parent.name)
    return sorted(langs)


def set_language(lang):
    """Select the language for all subsequent translations."""
    global _current, _translation
    lang = (lang or DEFAULT_LANGUAGE).replace('_', '-').split('-')[0].lower()
    if lang == DEFAULT_LANGUAGE:
        _translation = gettext.NullTranslations()
    else:
        _translation = gettext.translation(DOMAIN, LOCALE_DIR, languages=[lang], fallback=True)
    _current = lang
    return lang


def get_language():
    return _current


def _(message):
    """Translate a fixed label. Unknown messages are returned unchanged."""
    return _translation.gettext(message)


def ngettext(singular, plural, n):
    """Translate a label that depends on a count (e.g. 1 person / 2 people)."""
    return _translation.ngettext(singular, plural, n)


# ---------------------------------------------------------------------------
# Kinship and generation wording
# ---------------------------------------------------------------------------

_ORDINAL_EN = {1: '1st', 2: '2nd', 3: '3rd'}

_ORDINAL_PL_GEN = {1: 'pierwszego', 2: 'drugiego', 3: 'trzeciego', 4: 'czwartego',
                   5: 'piątego', 6: 'szóstego', 7: 'siódmego', 8: 'ósmego',
                   9: 'dziewiątego', 10: 'dziesiątego'}

# Polish nominative nouns for the English base terms used by relationship_label().
# Where English is gender-neutral, both Polish forms are given.
PL_KIN = {
    'you': 'ja', 'parent': 'rodzic', 'mother': 'matka', 'father': 'ojciec',
    'grandparent': 'dziadek / babcia', 'grandmother': 'babcia', 'grandfather': 'dziadek',
    'child': 'dziecko', 'daughter': 'córka', 'son': 'syn',
    'grandchild': 'wnuk / wnuczka', 'granddaughter': 'wnuczka', 'grandson': 'wnuk',
    'sibling': 'rodzeństwo', 'sister': 'siostra', 'brother': 'brat',
    'aunt': 'ciotka', 'uncle': 'wujek', 'aunt/uncle': 'ciotka / wujek',
    'niece': 'siostrzenica', 'nephew': 'siostrzeniec', 'niece/nephew': 'siostrzeniec / siostrzenica',
    'spouse': 'małżonek / małżonka', 'wife': 'żona', 'husband': 'mąż',
    'partner': 'partner / partnerka',
}

_PL_HALF = {
    'sister': 'przyrodnia siostra', 'brother': 'przyrodni brat', 'sibling': 'przyrodnie rodzeństwo',
}


def _pl_count_word(n, one, few, many):
    """Polish noun form for a count: 1 pokolenie, 2-4 pokolenia, 5+ pokoleń."""
    if n == 1:
        return one
    if 2 <= n % 10 <= 4 and not 12 <= n % 100 <= 14:
        return few
    return many


def _pl_pra(n):
    return 'pra' * n


def _pl_relation(label):
    """Polish phrase for an English relationship label such as '2nd great-grandmother'."""
    half = label.startswith('half-')
    if half:
        label = label[len('half-'):]

    if 'cousin' in label:
        # "2nd cousin", "1st cousin once removed", "2nd cousin 3 times removed"
        first = label.split()[0]
        degree = int(first[:-2]) if first[:-2].isdigit() else 1
        if 'once removed' in label:
            tail = ', 1 pokolenie różnicy'
        elif 'twice removed' in label:
            tail = ', 2 pokolenia różnicy'
        elif 'times removed' in label:
            n = int(label.split()[-3])
            tail = f', {n} ' + _pl_count_word(n, 'pokolenie', 'pokolenia', 'pokoleń') + ' różnicy'
        else:
            tail = ''
        return f'kuzyn/kuzynka {_ORDINAL_PL_GEN.get(degree, f"{degree}.")} stopnia{tail}'

    pra = 0
    if 'great-' in label:
        prefix, label = label.split('great-', 1)
        pra = int(prefix.split()[0][:-2]) if prefix.strip() else 1
        if pra == 1 and prefix.strip() == '':
            pra = 1
    if half:
        return _PL_HALF.get(label, 'przyrodni ' + PL_KIN.get(label, label).split(' / ')[0])
    word = PL_KIN.get(label, label)
    if pra:
        # "great-" is written as "pra-" in Polish: prababcia, praprawnuk, ...
        word = _pl_pra(pra) + word.split(' / ')[0]
    return word


def rel_text(label, lang=None):
    """Display text for a relationship label: 'your grandmother' (en) or 'Babcia' (pl)."""
    lang = lang or _current
    if not label:
        return ''
    if lang == 'pl':
        text = _pl_relation(label)
        return text[:1].upper() + text[1:]
    return f'your {label}'


def generation_label(kind, gen, lang=None):
    """Heading for a generation: kind is 'ancestor' (up) or 'descendant' (down)."""
    lang = lang or _current
    if lang == 'pl':
        if kind == 'ancestor':
            if gen == 1:
                return 'Rodzice'
            if gen == 2:
                return 'Dziadkowie'
            return _pl_pra(gen - 2).capitalize() + 'dziadkowie'
        if gen == 1:
            return 'Dzieci'
        if gen == 2:
            return 'Wnuki'
        return _pl_pra(gen - 2).capitalize() + 'wnuki'

    if kind == 'ancestor':
        fixed = {1: 'Parents', 2: 'Grandparents', 3: 'Great-grandparents', 4: '2nd great-grandparents'}
        suffix = 'great-grandparents'
    else:
        fixed = {1: 'Children', 2: 'Grandchildren', 3: 'Great-grandchildren', 4: '2nd great-grandchildren'}
        suffix = 'great-grandchildren'
    if gen in fixed:
        return fixed[gen]
    return f'{_ORDINAL_EN.get(gen - 2, f"{gen - 2}th")} {suffix}'


# ---------------------------------------------------------------------------
# Strings for page scripts
# ---------------------------------------------------------------------------

# Fixed strings used by the page JavaScript. They are sent to the browser as JSON.
JS_MESSAGES = [
    'Hide parents', 'Show parents', 'Hide children', 'Show', 'child', 'children',
    'Centre the tree on', 'Toggle tabs', 'Married name', 'Birth name', 'Married', 'Partners',
    'Ancestors', 'Descendants', 'Living', 'Has image', 'No image', 'of',
]


def js_messages(lang=None):
    """{msgid: text} for the fixed strings used by page scripts."""
    lang = lang or _current
    if lang == 'en':
        return {m: m for m in JS_MESSAGES}
    return {m: _translation.gettext(m) for m in JS_MESSAGES}


# Plural rules for page scripts, keyed by language (CLDR-style, as in the .po header).
PLURAL_RULE_JS = {
    'en': 'function (n) { return n === 1 ? 0 : 1; }',
    'pl': ('function (n) { return n === 1 ? 0 : (n % 10 >= 2 && n % 10 <= 4 && '
           '(n % 100 < 10 || n % 100 >= 20)) ? 1 : 2; }'),
}

# Count labels used by page scripts: (singular, plural) msgids.
JS_PLURAL_PAIRS = [('cemetery', 'cemeteries')]


def js_plural_object(lang=None):
    """JavaScript object text: {forms: {...}, index: function(n) {...}} for ttn()."""
    import json
    lang = lang or _current
    catalog = getattr(_translation, '_catalog', {}) if lang != 'en' else {}
    forms = {}
    for singular, plural in JS_PLURAL_PAIRS:
        forms[singular] = [catalog.get((singular, i), singular if i == 0 else plural) for i in range(3)]
    rule = PLURAL_RULE_JS.get(lang, PLURAL_RULE_JS['en'])
    return '{forms: ' + json.dumps(forms, ensure_ascii=False) + ', index: ' + rule + '}'


def family_tree_title(name, lang=None):
    """Page heading for a tree: "Smith's family tree" (en) or "Drzewo rodziny Smith" (pl)."""
    lang = lang or _current
    if lang == 'pl':
        return f'Drzewo rodziny {name}'
    apostrophe = "'" if name[-1:].lower() == 's' else "'s"
    return f'{name}{apostrophe} family tree'


def fmt_num(n, lang=None):
    """Format an integer with thousands separators: 1,234 (en) or 1 234 (pl)."""
    lang = lang or _current
    if lang == 'pl':
        return f'{n:,}'.replace(',', ' ')
    return f'{n:,}'
