from pathlib import Path
from itertools import chain

from teiutils.tei.common.text_functions import get_body_text
from teiutils.tei.genres.novel.toHTML import html_body_novel
from teiutils.tei.common.genre_configs import BASE_EXCLUDED_TAGS
from teiutils.tei.genres.novel.levelup import generate_novel_level2_from_level1
from teiutils.tei.genres.novel.metadata import full_title_novel, author_novel, date_published_novel, main_title_novel, \
    sub_title_novel, author_idno_novel, author_dates_novel, resp_novel, extent_novel, bibl_novel, publication_novel, \
    revision_novel, language_novel, xenodata_novel, encoding_novel

_API_DIR_PATH = Path(__file__).parent

API_DICT = {'genre_name': 'DRAMA',
            'genre_ident_paths': [('text', 'body', {'div': {'type': 'chapter'}})],
            'metadata_funcs': {  # MANDATORY
                             'title': full_title_novel,
                             'author': author_novel,
                             'date_published': date_published_novel,
                             'html_body': html_body_novel,  # XML body to html converter
                             # NON-MANDATORY
                             'main_title': main_title_novel,
                             'sub_title': sub_title_novel,
                             'author_id': author_idno_novel,
                             'author_dates': author_dates_novel,
                             'resp': resp_novel,  # Non-string
                             'extent': extent_novel,  # Non-string
                             'bibl': bibl_novel,  # Non-string
                             'publication': publication_novel,  # Non-string
                             'revision': revision_novel,  # Non-string
                             'language': language_novel,  # Non-string
                             'xenodata': xenodata_novel,  # Non-string
                             'encoding': encoding_novel,  # Non-string
                             },
            'excluded_tags': BASE_EXCLUDED_TAGS,  # Excluded tags for text extraction
            'html_template': _API_DIR_PATH / 'teiutils_novel_template.html',  # Default Jinja template  # TODO ez valsz nem kell, mert mindenhol ugyanaz
            'level_ident_paths': {1: (('teiHeader',), get_body_text)},  # Handled input levels not implemented for NOVEL
            'level_conversion_funcs': {(1, 2): generate_novel_level2_from_level1}
            }
