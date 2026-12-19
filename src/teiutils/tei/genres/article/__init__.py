from pathlib import Path

from teiutils.tei.common.text_functions import get_body_text
from teiutils.tei.genres.article.toHTML import html_body_article
from teiutils.tei.common.genre_configs import BASE_EXCLUDED_TAGS
from teiutils.tei.genres.article.metadata import author_article, bibl_article, date_modified_article, \
    date_published_article, full_title_article, ispartof_article, keywords_article, main_title_article, \
    pages_article, publication_article, resp_article, revision_article, section_article, source_article, \
    sub_title_article, url_article, xenodata_article

_API_DIR_PATH = Path(__file__).parent

API_DICT = {'genre_name': 'ARICLE',
            'genre_ident_paths': [('teiHeader', 'xenoData', 'rdf:RDF', 'sch:type')],
            'metadata_funcs': {  # MANDATORY
                               'title': full_title_article,
                               'author': author_article,
                               'date_published': date_published_article,
                               'html_body': html_body_article,  # XML body to html converter
                                 # NON-MANDATORY
                               'main_title': main_title_article,
                               'sub_title': sub_title_article,
                               'date_modified': date_modified_article,
                               'source': source_article,
                               'section': section_article,
                               'keywords': keywords_article,
                               'url': url_article,
                               'pages': pages_article,
                               'ispartof': ispartof_article,
                               'resp': resp_article,  # Non-string
                               'bibl': bibl_article,  # Non-string
                               'publication': publication_article,  # Non-string
                               'xenodata': xenodata_article,  # Non-string
                               'revision': revision_article,  # Non-string
                               },
            'excluded_tags': BASE_EXCLUDED_TAGS,  # Excluded tags for text extraction
            'html_template': _API_DIR_PATH / 'template.html',  # Default Jinja template
            'level_ident_paths': {1: (('teiHeader',), get_body_text)}  # Handled input levels not implemented for ARTICLE
            }
