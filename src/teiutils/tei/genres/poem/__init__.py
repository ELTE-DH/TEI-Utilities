from pathlib import Path

from teiutils.tei.genres.poem.toHTML import html_body_poem
from teiutils.tei.common.parsing_utils import no_tag_factory
from teiutils.tei.common.genre_configs import BASE_EXCLUDED_TAGS
from teiutils.tei.genres.poem.levelup import generate_poem_level2_from_level1
from teiutils.tei.genres.poem.text_functions import get_text_from_poetry_level1
from teiutils.tei.genres.poem.metadata import full_title_poem, author_poem, main_title_poem, sub_title_poem, \
     author_idno_poem, author_dates_poem, resp_poem, extent_poem, bibl_poem, publication_poem, revision_poem, \
     language_poem, textclass_poem, encoding_poem


_API_DIR_PATH = Path(__file__).parent

API_DICT = {'genre_name': 'POEM',
            'genre_ident_paths': [('text', 'body', {'div': {'type': 'poem'}})],
            'metadata_funcs': {  # MANDATORY
                               'title': full_title_poem,
                               'author': author_poem,
                               'date_published': no_tag_factory,
                               'html_body': html_body_poem,  # XML body to html converter
                                 # NON-MANDATORY
                               'main_title': main_title_poem,
                               'sub_title': sub_title_poem,
                               'author_id': author_idno_poem,
                               'author_dates': author_dates_poem,
                               'resp': resp_poem,  # Non-string
                               'extent': extent_poem,  # Non-string
                               'bibl': bibl_poem,  # Non-string
                               'publication': publication_poem,  # Non-string
                               'revision': revision_poem,  # Non-string
                               'language': language_poem,  # Non-string
                               'textclass': textclass_poem,  # Non-string
                               'encoding': encoding_poem,  # Non-string
                               },
            'excluded_tags': BASE_EXCLUDED_TAGS,  # Excluded tags for text extraction
            'html_template': _API_DIR_PATH / 'template.html',  # Default Jinja template  # TODO ez valsz nem kell, mert mindenhol ugyanaz
            'level_ident_paths': {1: (('text', 'body', {'div': {'type': 'poem'}}, 'lg', 'l'),
                                      get_text_from_poetry_level1)},  # Handled input levels
            'level_conversion_funcs': {(1, 2): generate_poem_level2_from_level1}
            }
