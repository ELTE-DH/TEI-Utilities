from pathlib import Path
from itertools import chain

from teiutils.tei.common.text_functions import get_body_text
from teiutils.tei.genres.drama.toHTML import html_body_drama
from teiutils.tei.common.genre_configs import BASE_EXCLUDED_TAGS
from teiutils.tei.genres.drama.levelup import generate_drama_level2_from_level1
from teiutils.tei.genres.drama.metadata import author_drama, author_idno_drama, bibl_drama, date_published_drama, \
    full_title_drama, language_drama, main_title_drama, person_character_list_drama, resp_drama, sub_title_drama


_API_DIR_PATH = Path(__file__).parent

API_DICT = {'genre_name': 'DRAMA',
            'genre_ident_paths': [('text', 'front', 'castList'), ('text', 'body', {'div': {'type': 'act'}})],
            'metadata_funcs': {  # MANDATORY
                             'title': full_title_drama,
                             'author': author_drama,
                             'date_published': date_published_drama,
                             'html_body': html_body_drama,
                             # NON-MANDATORY
                             'main_title': main_title_drama,
                             'sub_title': sub_title_drama,
                             'author_id': author_idno_drama,
                             'resp': resp_drama,  # Non-string
                             'bibl': bibl_drama,  # Non-string
                             'language': language_drama,  # Non-string
                             'characters': person_character_list_drama,  # Non-string
                             },
            'excluded_tags': tuple(chain(BASE_EXCLUDED_TAGS, [('speaker', {})])),  # Excluded tags for text extraction
            'html_template': _API_DIR_PATH / 'template.html',  # Default Jinja template
            'level_ident_paths': {1: (('teiHeader',), get_body_text)},  # Handled input levels not implemented for DRAMA
            'level_conversion_funcs': {(1, 2): generate_drama_level2_from_level1}
            }
