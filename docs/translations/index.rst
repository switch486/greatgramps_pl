============
Translations
============

greatgramps can build the generated site in another language. Set the ``language`` option in your
configuration file:

.. code-block:: yaml

    language: pl

Supported languages
===================

* ``en`` - English (default)
* ``pl`` - Polish

Only the text greatgramps writes is translated: page headings, navigation, buttons, months, event
type names, place types and family relationship terms. Names, places, notes, sources and other
information from your database are shown exactly as recorded.

How it works
============

Fixed labels are written in English in the templates and code and looked up in a gettext catalogue
at build time. Catalogues live in ``greatgramps/locale/<language>/LC_MESSAGES/greatgramps.mo``.

Kinship terms (for example, "great-grandmother") and generation headings need grammar that a plain
catalogue cannot express, so each language has its own formatter in ``greatgramps/i18n.py``.

Adding or updating a translation
================================

The translation source is ``po/<language>.po``. To update the translation template after changing
templates or code, and to compile the catalogues:

.. code-block:: bash

    make messages        # regenerate po/greatgramps.pot from the source
    make translations    # compile po/*.po into greatgramps/locale/*/LC_MESSAGES/*.mo

To add a language, copy ``po/greatgramps.pot`` to ``po/<code>.po``, translate the strings, and
run ``make translations``. Then add a branch for the new language in the functions in
``greatgramps/i18n.py`` that handle grammar: ``rel_text``, ``generation_label``,
``family_tree_title``, ``fmt_num`` and ``PLURAL_RULE_JS``. Polish is the worked example.
