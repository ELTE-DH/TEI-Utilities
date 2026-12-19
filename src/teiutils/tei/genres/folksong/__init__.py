from pathlib import Path

from teiutils.tei.genres.folksong.toHTML import html_body_folksong
from teiutils.tei.common.parsing_utils import no_tag_factory
from teiutils.tei.common.genre_configs import BASE_EXCLUDED_TAGS
from teiutils.tei.genres.folksong.levelup import generate_folksong_level2_from_level1
from teiutils.tei.genres.folksong.text_functions import get_text_from_folksong_level1
from teiutils.tei.genres.folksong.metadata import (full_title_folksong, author_folksong, main_title_folksong,
                                                   sub_title_folksong, author_idno_folksong, author_dates_poem,
                                                   resp_folksong, extent_folksong, bibl_folksong, publication_folksong,
                                                   revision_folksong, language_folksong, textclass_folksong,
                                                   encoding_folksong)


_API_DIR_PATH = Path(__file__).parent

API_DICT = {'genre_name': 'FOLKSONG',
            'genre_ident_paths': [('text', 'body', {'div': {'type': False}}, 'lg')],
            'metadata_funcs': {  # MANDATORY
                               'title': full_title_folksong,
                               'author': no_tag_factory,
                               'date_published': no_tag_factory,
                               'html_body': html_body_folksong,  # XML body to html converter  TODO
                                 # NON-MANDATORY
                               'main_title': main_title_folksong,
                               'sub_title': sub_title_folksong,
                               'author_id': no_tag_factory,
                               'author_dates': no_tag_factory,
                               'resp': resp_folksong,  # Non-string
                               'extent': extent_folksong,  # Non-string
                               'bibl': bibl_folksong,  # Non-string
                               'publication': publication_folksong,  # Non-string
                               'revision': revision_folksong,  # Non-string
                               'language': language_folksong,  # Non-string
                               'textclass': textclass_folksong,  # Non-string
                               'encoding': encoding_folksong,  # Non-string
                               },
            'excluded_tags': BASE_EXCLUDED_TAGS,  # Excluded tags for text extraction
            'html_template': _API_DIR_PATH / 'template.html',  # Default Jinja template
            'level_ident_paths': {1: (('text', 'body', 'div', 'lg', 'l'),
                                      get_text_from_folksong_level1)},  # Handled input levels
            'level_conversion_funcs': {(1, 2): generate_folksong_level2_from_level1}
            }
