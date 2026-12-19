import unittest
from unittest.mock import patch

from pathlib import Path
from bs4 import BeautifulSoup

from teiutils.__main__ import main as main_entry
from teiutils.tei.common.parsing_utils import non_mandatory_meta
from teiutils import TEIFile, create_tei_validator, spl, html, vertical, jsonl, transform_level

BASE_DIR = Path(__file__).parent.resolve()
TEI_EXAMPLES = BASE_DIR / 'tests' / 'inputs' / 'eltedh_TEI_test_examples'
TEST_DOCUMENTS = BASE_DIR / 'tests' / 'inputs' / 'test_documents'


class TestNonMandatoryMeta(unittest.TestCase):

    def setUp(self):
        self.sample_html = """
            <html>
                <body>
                    <div class="container">
                        <p class="content">Lorem ipsum dolor sit amet</p>
                        <span class="info" data-value="42">Some info here</span>
                    </div>
                </body>
            </html>
        """
        self.soup = BeautifulSoup(self.sample_html, 'html.parser')

    def test_text_extraction(self):
        # Testing text extraction without return_attr
        result = non_mandatory_meta(self.soup, 'p', no_data="No data", text=True)
        self.assertEqual(result, "Lorem ipsum dolor sit amet")

    def test_attribute_extraction(self):
        # Testing attribute extraction without text
        result = non_mandatory_meta(self.soup, 'span', no_data="No data", return_attr="data-value")
        self.assertEqual(result, "42")

    def test_invalid_combination(self):
        # Testing for raising ValueError for invalid combination
        with self.assertRaises(ValueError):
            non_mandatory_meta(self.soup, 'span', no_data="No data", return_attr="data-value", text=True)

    def test_not_implemented(self):
        # Testing for NotImplementedError for not implemented condition
        with self.assertRaises(NotImplementedError):
            non_mandatory_meta(self.soup, 'p', no_data="No data")


class TestTEIFileMethods(unittest.TestCase):

    def test_validator(self):
        error_text = None
        try:
            TEIFile(TEI_EXAMPLES / 'malformed_tei.xml', validator=None, pass_error=False)
        except AssertionError as err:
            error_text = str(err)
        assert 'Did not expect text in element body content' in error_text

    def test_title_article(self):
        tei = TEIFile(TEI_EXAMPLES / '5c7a0b83-5cd7-55cb-a8ad-93d7d988104e.xml')
        self.assertEqual(tei.title(), "Százezer rendőrt is bevethetnek, a nyomor maradni fog")

    def test_title_drama1(self):
        tei = TEIFile(TEI_EXAMPLES / 'dramakorpusz1.xml')
        self.assertEqual(tei.title(), 'Szép magyar komédia;Thyrsisnek Angelicával, '
                                      'Sylvanusnak Galateával való szerelmekrül')

    def test_title_drama2(self):
        tei = TEIFile(TEI_EXAMPLES / 'dramakorpusz2.xml')
        self.assertEqual(tei.title(flat=False), ('A civilizátor', 'Komédia Arisztophanész modorában'))

    def test_title_novel(self):
        tei = TEIFile(TEI_EXAMPLES / 'HU00011.xml')
        self.assertEqual(tei.title(), 'Derű és ború')

    def test_title_poem(self):
        tei = TEIFile(TEI_EXAMPLES / 'verskorpusz_level4.xml')
        self.assertEqual(tei.title(), "GÓG ÉS MAGÓG FIA VAGYOK ÉN...")

    def test_author_article_non_flat(self):
        tei = TEIFile(TEI_EXAMPLES / '5c7a0b83-5cd7-55cb-a8ad-93d7d988104e.xml')
        self.assertEqual(tei.author(flat=False), (('Albert Ákos'),))

    def test_author_article(self):
        tei = TEIFile(TEI_EXAMPLES / '5c7a0b83-5cd7-55cb-a8ad-93d7d988104e.xml')
        self.assertEqual(tei.author(), 'Albert Ákos')

    def test_author_drama(self):
        tei = TEIFile(TEI_EXAMPLES / 'dramakorpusz2.xml')
        self.assertEqual(tei.author(), 'Madách Imre')

    def test_author_id(self):
        tei = TEIFile(TEI_EXAMPLES / 'dramakorpusz2.xml')
        self.assertEqual(tei.author_id(sep=' - '), 'wikidata - Q366331')

    def test_author_novel(self):
        tei = TEIFile(TEI_EXAMPLES / 'HU00011.xml')
        self.assertEqual(tei.author(), 'Vachott Sándorné')

    def test_author_poem(self):
        tei = TEIFile(TEI_EXAMPLES / 'verskorpusz_level1.xml')
        self.assertEqual(tei.author(), 'Ady Endre')

    def test_resp_article(self):
        tei = TEIFile(TEI_EXAMPLES / '5c7a0b83-5cd7-55cb-a8ad-93d7d988104e.xml')
        self.assertEqual(tei.resp(), {'edition': 'ELTE-DH webcrawling',
                                      'organisation': {'creator':
                                                       {'organisation_name': 'ELTE-DH',
                                                        'link': 'http://elte-dh.hu'}},
                                      'contributors': {'project director':
                                                       {'name': ('Palkó', 'Gábor'),
                                                        'orcid': 'https://orcid.org/0000-0002-4394-8577'},
                                                       'chief programmer':
                                                           {'name': ('Indig', 'Balázs'),
                                                            'orcid': 'https://orcid.org/0000-0001-8090-3661'},
                                                       'TEI expert':
                                                           {'name': ('Fellegi', 'Zsófia'),
                                                            'orcid': 'https://orcid.org/0000-0001-9199-1759'},
                                                       'programmer':
                                                           {'name': ('Sárközi-Lindner', 'Zsófia'),
                                                            'orcid': 'https://orcid.org/0000-0002-2558-0633'}
                                                       }
                                      }
                         )

    def test_resp_drama(self):
        tei = TEIFile(TEI_EXAMPLES / 'dramakorpusz1.xml')
        self.assertEqual(tei.resp(),
                         {'edition': 'digital edition',
             'organisation': {'creator': {'organisation_name': 'Digitális Bölcsészet Tanszék',
                                          'url': 'https://elte-dh.hu/'}},
             'contributors': {'project director': {'name': ('Palkó', 'Gábor')},
                              'TEI-specification': {'name': ('Fellegi', 'Zsófia')},
                              'XML-control': {'name': ('Bajzát', 'Tímea')},
                              'project coordinator': {'name': ('Szemes', 'Botond')},
                              'NLP expert': {'name': ('Horváth', 'Péter')},
                              'XML-editor': {'name': ('Pantyelejev', 'Natali Andrea')}}
                          }
                         )

    def test_resp_novel(self):
        tei = TEIFile(TEI_EXAMPLES / 'HU00011.xml')
        self.assertEqual(tei.resp(),
                         {'contributors': ({'id': 'https://viaf.org/viaf/65989506',
                                            'name': ('Palkó', 'Gábor')},
                                           {'name': ('Fellegi', 'Zsófia')},
                                           {'name': ('Vétek', 'Bence')},
                                           {'name': ('Bajzát', 'Tímea', 'Borbála')}),
                          'edition': 'ELTeC conversion'})

    def test_resp_poem(self):
        tei = TEIFile(TEI_EXAMPLES / 'verskorpusz_level4.xml')
        self.assertEqual(tei.resp(),
                         {'edition': 'ELTE Verskorpusz conversion', 'contributors': (
                            {'name': ('Palkó', 'Gábor'), 'id': 'https://viaf.org/viaf/65989506'},
                            {'name': ('Horváth', 'Péter')}, {'name': ('Szlávich', 'Eszter')},
                            {'name': ('Indig', 'Balázs')}, {'name': ('Fellegi', 'Zsófia')})
                          }
                         )

    def test_extent_novel(self):  # TODO validation error
        tei = TEIFile(TEI_EXAMPLES / 'regenykorpusz_level2.xml')
        self.assertEqual(tei.extent(), {'words': '65112', 'pages': '493', 'vols': '2'})

    def test_extent_poem(self):
        tei = TEIFile(TEI_EXAMPLES / 'verskorpusz_level2.xml')
        self.assertEqual(tei.extent(), {'words': '88'})

    def test_bibl_article(self):
        tei = TEIFile(TEI_EXAMPLES / '5c7a0b83-5cd7-55cb-a8ad-93d7d988104e.xml')
        self.assertEqual(tei.bibl(), {'authors': ('Albert Ákos',),
                                      'availability': ('Copyright © 2017 · Newslanc.com LLC. Minden jog fenntartva.',
                                                       'https://doi.org/10.5281/zenodo.3974489',
                                                       '2020-10-01'),
                                      'main_title': 'Százezer rendőrt is bevethetnek, a nyomor maradni fog',
                                      'publisher_data_date': '2020-10-01',
                                      'publisher_organisation': 'Real Reporting Foundation',
                                      'publisher_organisation_place': '1377-C Spencer Avenue, Lancaster, PA 17603',
                                      'publisher_reference': 'https://doi.org/10.5281/zenodo.3974489',
                                      'publisher_reference_source': 'https://abcug.hu/impresszum/',
                                      'publisher_refernce_source_type': 'url',
                                      'publishing_date': '2017-09-18T09:45:22',
                                      'publishing_location': ('Budapest', 'http://www.geonames.org/3054643')}
                         )

    def test_bibl_drama(self):
        tei = TEIFile(TEI_EXAMPLES / 'dramakorpusz1.xml')
        self.assertEqual(tei.bibl(), {'authors': ({'name': ('Gyarmati Balassi', 'Bálint'), 'wikidata': 'Q379599'},),
                                      'digital_source_main_title': 'Szép magyar komédia',
                                      'digital_source_publisher_organisation': 'Magyar Elektronikus Könyvtárért '
                                                                               'Egyesület',
                                      'digital_source_publisher_reference': 'https://mek.oszk.hu/00600/00610/',
                                      'digital_source_sub_title': '',
                                      'original_source_main_title': 'Szép magyar komédia',
                                      'original_source_publisher_organisation': 'Szépirodalmi Könyvkiadó',
                                      'original_source_publishing_date': '1990',
                                      'original_source_publishing_location': 'Budapest',
                                      'original_source_sub_title': '',
                                      'responsibility': 'Original Electronic Edition',
                                      'responsibility_group': (('Pétery', 'Kristóf'),
                                                               ('Kiss', 'András'),
                                                               ('Ollé', 'Krisztián'))}
                         )

    def test_bibl_poem(self):
        tei = TEIFile(TEI_EXAMPLES / 'verskorpusz_level1.xml')
        self.assertEqual(tei.bibl(), {'main_title': 'GÓG ÉS MAGÓG FIA VAGYOK ÉN...',
                                      'authors': ({'name': ('Ady', 'Endre'), 'VIAF': '56604836'},),
                                      'related_copy_text_title': 'Ady Endre összes költeményei',
                                      'related_copy_text_publishing_date': '1997-11-17',
                                      'related_copy_text_publisher': 'Magyar Elektronikus Könyvtárért Egyesület',
                                      'related_copy_text_reference': 'http://mek.oszk.hu/00500/00588',
                                      'related_copy_text_responsibility': 'Original Electronic Edition',
                                      'related_copy_text_responsible_individuals':
                                          (('Hevele', 'István'),
                                           ('Szarka', 'Gyula'),
                                           ('Pétery', 'Kristóf'),
                                           ('Varga', 'Mónika'),
                                           ('Kiss', 'András'),
                                           ('Medgyesy', 'Bence', 'Attila')
                                           )
                                      }
                         )

    def test_publication_article(self):
        tei = TEIFile(TEI_EXAMPLES / 'dd613df6-f930-53ae-81c4-ccf1883e99e4.xml')
        self.assertEqual(tei.publication(), {'publisher_organisation': 'ELTE-DH',
                                             'publisher_reference_type': 'url',
                                             'publisher_reference': 'http://elte-dh.hu/',
                                             'publisher_tag_location': 'Budapest',
                                             'publisher_tag_location_reference_type': 'url',
                                             'publisher_tag_location_reference': 'http://www.geonames.org/3054643',
                                             'publishing_date': '2020', 'publication_id_number_type': 'PID',
                                             'publication_id_number': 'dd613df6-f930-53ae-81c4-ccf1883e99e4',
                                             'availability': (('Metadata: IN COPYRIGHT - NON-COMMERCIAL USE PERMITTED',
                                                               'url', 'http://rightsstatements.org/vocab/InC-NC/1.0/'),
                                                              ('Text: IN COPYRIGHT',
                                                               'url',
                                                               'http://rightsstatements.org/vocab/InC/1.0/')
                                                              )
                                             }
                         )

    def test_publication_novel(self):
        tei = TEIFile(TEI_EXAMPLES / 'HU00011.xml')
        self.assertEqual(tei.publication(), 'Published as part of ELTeC and ELTE Novel Corpus')

    def test_xenodata_article_tei(self):
        tei = TEIFile(TEI_EXAMPLES / '5c7a0b83-5cd7-55cb-a8ad-93d7d988104e.xml')
        self.assertEqual(tei.xenodata(xenodata_block='tei'),
                         {'xmlns_rdf': 'http://www.w3.org/1999/02/22-rdf-syntax-ns#',
                          'xmlns_sch': 'https://schema.org',
                          'description': '5c7a0b83-5cd7-55cb-a8ad-93d7d988104e',
                          'identifier': 'urn:uuid:bb9113e1-7d1a-4cdf-8439-4e72e8f203ca',
                          'type': 'TEI',
                          'date_published': '2021-04-21T14:08:35.481141',
                          'last_reviewed': '2020-01-27T19:04:25.178806Z',
                          'contributors': ({'name': ('Palkó', 'Gábor'),
                                            'id': 'https://orcid.org/0000-0002-4394-8577'},
                                           {'name': ('Indig', 'Balázs'), 'id': 'https://orcid.org/0000-0001-8090-3661'},
                                           {'name': ('Fellegi', 'Zsófia'),
                                            'id': 'https://orcid.org/0000-0001-9199-1759'},
                                           {'name': ('Zsófia',), 'id': 'https://orcid.org/0000-0002-2558-0633'}),
                          'license': 'http://rightsstatements.org/vocab/InC/1.0/'}
                         )

    def test_xenodata_article_source_withfilters(self):
        tei = TEIFile(TEI_EXAMPLES / 'dd613df6-f930-53ae-81c4-ccf1883e99e4.xml')
        self.assertEqual(tei.xenodata(xenodata_block='source', filter_attrs={'xmlns_skos', 'name', 'date_published'}),
                         {'date_published': '2018-08-10T08:54:35',
                          'name': 'Megakad a tekintet a szürke panelhomlokzaton burjánzó '
                                  'oázis-erkélyeken',
                          'xmlns_skos': 'http://www.w3.org/2008/05/skos-xl#'}
                         )

    def test_xenodata_article_warc_withfilters(self):
        tei = TEIFile(TEI_EXAMPLES / '5c7a0b83-5cd7-55cb-a8ad-93d7d988104e.xml')
        self.assertEqual(tei.xenodata(xenodata_block='warc', filter_attrs={'description', 'identifier_dict'}),
                         {'description': 'https://doi.org/10.5281/zenodo.3974489',
                          'identifier_dict': [{'checksum': '9e98422362b60eae233f0e569faaee3e',
                                               'filename': 'abcug-archive_new.warc.gz',
                                               'filesize': 2936627,
                                               'id': 'b84379de-7f79-422c-b06f-9babb7e311ec',
                                               'links': {
                                                   'download': 'https://zenodo.org/api/files/8d361780-d716-41b7-9795-03'
                                                               '292d78ceee/abcug-archive_new.warc.gz',
                                                   'self': 'https://zenodo.org/api/deposit/depositions/3974489/files/b8'
                                                           '4379de-7f79-422c-b06f-9babb7e311ec'}},
                                              {'checksum': 'bbb88779b071590ac08188d3c80742bb',
                                               'filename': 'abcug-articles_new.warc.gz',
                                               'filesize': 40344565,
                                               'id': '5aa84456-b59d-4d48-804e-694a70e86df7',
                                               'links': {
                                                   'download': 'https://zenodo.org/api/files/8d361780-d716-41b7-9795-03'
                                                               '292d78ceee/abcug-articles_new.warc.gz',
                                                   'self': 'https://zenodo.org/api/deposit/depositions/3974489/files/5a'
                                                           'a84456-b59d-4d48-804e-694a70e86df7'}},
                                              {'checksum': 'f044cd977eb9d214dd270ac879e76da0',
                                               'filename': 'log.log',
                                               'filesize': 24638,
                                               'id': '925a1387-226e-449b-bc55-aba9042e71b1',
                                               'links': {
                                                   'download': 'https://zenodo.org/api/files/8d361780-d716-41b7-9795-03'
                                                               '292d78ceee/log.log',
                                                   'self': 'https://zenodo.org/api/deposit/depositions/3974489/files/92'
                                                           '5a1387-226e-449b-bc55-aba9042e71b1'}},
                                              {'checksum': '2e6ca52568a04f9977fc82ecb9bf2bc0',
                                               'filename': 'logs.tar.gz',
                                               'filesize': 2562,
                                               'id': '43b691af-e41e-4961-80fd-3289877eb0f6',
                                               'links': {
                                                   'download': 'https://zenodo.org/api/files/8d361780-d716-41b7-9795-03'
                                                               '292d78ceee/logs.tar.gz',
                                                   'self': 'https://zenodo.org/api/deposit/depositions/3974489/files/43'
                                                           'b691af-e41e-4961-80fd-3289877eb0f6'}},
                                              {'checksum': '0ca66bb77ce5179dc6b25ccd754a0c69',
                                               'filename': 'script.sh',
                                               'filesize': 384,
                                               'id': 'b385442f-e525-43d8-9b8e-2a14e25d67f0',
                                               'links': {
                                                   'download': 'https://zenodo.org/api/files/8d361780-d716-41b7-9795-03'
                                                               '292d78ceee/script.sh',
                                                   'self': 'https://zenodo.org/api/deposit/depositions/3974489/files/b3'
                                                           '85442f-e525-43d8-9b8e-2a14e25d67f0'}}]}
                         )

    def test_revision_article(self):
        tei = TEIFile(TEI_EXAMPLES / '5c7a0b83-5cd7-55cb-a8ad-93d7d988104e.xml')
        self.assertEqual(tei.revision(), ({'source': '5c7a0b83-5cd7-55cb-a8ad-93d7d988104e',
                                           'date': '2021-04-21T14:08:35.481141',
                                           'change': 'TEI file created'},)
                         )

    def test_revision_novel(self):
        tei = TEIFile(TEI_EXAMPLES / 'HU00011.xml')
        self.assertEqual(tei.revision(), ({'date': '2020-10-29'},))

    def test_revision_poem(self):
        tei = TEIFile(TEI_EXAMPLES / 'verskorpusz_level4.xml')
        self.assertEqual(tei.revision(), ({'date': '2019-07-29', 'change': 'level1'},
                                          {'date': '2021-03-31', 'change': 'level2'},
                                          {'date': '2021-04-01', 'change': 'level3'}
                                          )
                         )

    def test_language_drama(self):
        tei = TEIFile(TEI_EXAMPLES / 'dramakorpusz1.xml')
        self.assertEqual(tei.language(), {'language': '', 'language_ident': 'hu'}
                         )

    def test_language_novel(self):
        tei = TEIFile(TEI_EXAMPLES / 'HU00011.xml')
        self.assertEqual(tei.language(), {'language': 'Hungarian', 'language_ident': 'hu'})

    def test_language_poem(self):
        tei = TEIFile(TEI_EXAMPLES / 'verskorpusz_level4.xml')
        self.assertEqual(tei.language(), {'language': 'Hungarian', 'language_ident': 'hu'}
                         )

    def test_characterlist_drama(self):
        tei = TEIFile(TEI_EXAMPLES / 'dramakorpusz1.xml')
        self.assertEqual(tei.characters(), 'PROLOGUS;CREDULUS;JULIA;LICIDA;BRISEIDA;SYLVANUS;GALATEA;DIENES;ECHO'
                         )

    def test_characterlist_drama_non_flat(self):
        tei = TEIFile(TEI_EXAMPLES / 'dramakorpusz1.xml')
        self.assertEqual(tei.characters(flat=False), ({'id': 'prologus', 'name': ('PROLOGUS',), 'sex': 'MALE'},
                                                      {'id': 'credulus', 'name': ('CREDULUS',), 'sex': 'MALE'},
                                                      {'id': 'julia', 'name': ('JULIA',), 'sex': 'FEMALE'},
                                                      {'id': 'licida', 'name': ('LICIDA',), 'sex': 'MALE'},
                                                      {'id': 'briseida', 'name': ('BRISEIDA',), 'sex': 'FEMALE'},
                                                      {'id': 'sylvanus', 'name': ('SYLVANUS',), 'sex': 'MALE'},
                                                      {'id': 'galatea', 'name': ('GALATEA',), 'sex': 'FEMALE'},
                                                      {'id': 'dienes', 'name': ('DIENES',), 'sex': 'MALE'},
                                                      {'id': 'echo', 'name': ('ECHO',), 'sex': 'FEMALE'})
                         )

    def test_characterlist_withfilter(self):
        tei = TEIFile(TEI_EXAMPLES / 'dramakorpusz2.xml')
        self.assertEqual(tei.characters(flat=False, filter_attrs={'FEMALE',}),
                         ({'id': 'murzl', 'sex': 'FEMALE', 'name': ('MÜRZL',)},))

    def test_textclass_poem(self):
        tei = TEIFile(TEI_EXAMPLES / 'verskorpusz_level3.xml')
        self.assertEqual(tei.textclass(), "#g.p")

    def test_xenodata_novel(self):
        tei = TEIFile(TEI_EXAMPLES / 'HU00011.xml')
        self.assertEqual(tei.xenodata(), {'authorGender': 'F', 'size': 'medium', 'canonicity': 'low', 'timeSlot': 'T1'}
                         )

    def test_encoding_novel(self):
        tei = TEIFile(TEI_EXAMPLES / 'HU00011.xml')
        self.assertEqual(tei.encoding(), 'eltec-0')

    def test_encoding_poem(self):
        tei = TEIFile(TEI_EXAMPLES / 'verskorpusz_level4.xml')
        self.assertEqual(tei.encoding(), {'project_desc': 'ELTE Verskorpusz - automatic annotation',
                                          'taxonomy_id': 'g',
                                          'category_description_id': 'g.p',
                                          'category_description': 'poetry',
                                          'category_description_subcategories':
                                              (('g.pl', 'lyric poetry'),
                                               ('g.pn', 'narrative poetry'))
                                          }
                         )

    def test_spl_single_article_spacy(self):
        spl(TEI_EXAMPLES / '5c7a0b83-5cd7-55cb-a8ad-93d7d988104e.xml',
            TEST_DOCUMENTS / '5c7a0b83-5cd7-55cb-a8ad-93d7d988104e.txt',
            nlp_args={'nlp_lib': 'spacy'})
        with open(TEST_DOCUMENTS / '5c7a0b83-5cd7-55cb-a8ad-93d7d988104e.txt') as spl_fh, \
                open(TEST_DOCUMENTS / '5c7a0b83-5cd7-55cb-a8ad-93d7d988104e_output_test.txt') as spl_output_fh:
            self.assertEqual(spl_fh.read(), spl_output_fh.read())

    def test_spl_multiple_from_text_file_spacy(self):  # TODO rewrite when spl bug fixed!!
        # 1. Create a text document with system specific paths to test files
        with open(TEST_DOCUMENTS / 'text_input_for_api_raw.txt') as test_doc_fh, \
                open(TEST_DOCUMENTS / 'text_input_for_api_filled.txt', 'w') as test_doc_filled_fh:
            for line in test_doc_fh.readlines():
                print(TEI_EXAMPLES / line.strip(), file=test_doc_filled_fh)
        spl(TEST_DOCUMENTS / 'text_input_for_api_filled.txt', TEST_DOCUMENTS / 'spl_multiple_from_text_file_spacy.txt',
            nlp_args={'nlp_lib': 'spacy'})

        # 2. Test spl with .txt file of paths as input
        with open(TEST_DOCUMENTS / 'spl_multiple_from_text_file_spacy.txt') as spl_fh, \
                open(TEST_DOCUMENTS / 'spl_multiple_from_text_file_spacy_output_test.txt') as spl_test_fh:
            self.assertEqual(spl_fh.read(), spl_test_fh.read())

    def test_vertical_single_vers_spacy(self):
        vertical(TEI_EXAMPLES / 'verskorpusz_level1.xml', TEST_DOCUMENTS / 'verskorpusz_level1_sketch.xml',
                 nlp_args={'nlp_lib': 'spacy'})
        with open(TEST_DOCUMENTS / 'verskorpusz_level1_sketch.xml') as vertic_fh, \
                open(TEST_DOCUMENTS / 'sketch_poem_verskorpusz_level1_spacy_output_test.xml') as vetical_test_fh:
            self.assertEqual(vertic_fh.read(), vetical_test_fh.read())

    def test_jsonl_multiple_from_text_file(self):
        # 1. Create a text document with system specific paths to test files
        with open(TEST_DOCUMENTS / 'text_input_for_api_raw.txt') as test_doc_fh, \
                open(TEST_DOCUMENTS / 'text_input_for_api_filled.txt', 'w') as test_doc_filled_fh:
            for line in test_doc_fh.readlines():
                print(TEI_EXAMPLES / line.strip(), file=test_doc_filled_fh)
        jsonl(TEST_DOCUMENTS / 'text_input_for_api_filled.txt',
              TEST_DOCUMENTS / 'jsonl_multiple_for_text_file_output.jsonl')

        with open(TEST_DOCUMENTS / 'jsonl_multiple_for_text_file_output.jsonl') as jsonl_fh, \
                open(TEST_DOCUMENTS / 'jsonl_multiple_for_text_file_output_test.jsonl') as jsonl_test_fh:
            self.assertEqual(jsonl_fh.read(), jsonl_test_fh.read())

    def test_transform_level_input_output(self):

        workdir = Path(__file__).resolve().parent
        dir = str(workdir / 'tests' / 'test_dir')
        xml = str(workdir / 'xml.xml')
        txt = str(workdir / 'txt.txt')
        zip = str(workdir / 'zip.zip')
        stdin = '-'
        stdout = '-'

        error_pairs = [
            (xml, dir, None), (zip, stdout, None), (dir, stdout, None), (txt, stdout, None), (xml, zip, None),
            (stdin, dir, 'stdin_txt'), (zip, xml, None), (txt, xml, None), (dir, xml, None)
        ]
        for i, o, stdin_format in error_pairs:
            print(i, '-->', o)
            with self.assertRaises(ValueError):
                transform_level(i, 2, o, {}, stdin_format=stdin_format)

    def test_genre_attach(self):
        tei = TEIFile(TEI_EXAMPLES / 'verskorpusz_level1.xml')
        self.assertTrue(all(i in tei._genres_dict for i in {'article', 'poem', 'drama', 'novel'}))
        self.assertEqual(tei.author(), 'Ady Endre')

        tei = TEIFile(TEI_EXAMPLES / 'verskorpusz_level1.xml',
                      genres_dir=BASE_DIR / 'tests' / 'test_genres')
        self.assertTrue('poem' in tei._genres_dict)
        self.assertEqual(tei.author(), 'Ady Endre')

    def test_poem_levelup_emtsv(self):
        transform_level(TEI_EXAMPLES / 'verskorpusz_level1.xml', 2,
                        TEST_DOCUMENTS / 'verskorpusz2emtsv_output.xml',
                        nlp_args={'nlp_lib': 'emtsv', 'msd': 'xpos', 'emtsv_server': 'http://emtsv.elte-dh.hu:5000'})
        with open(TEST_DOCUMENTS / 'verskorpusz2emtsv_output.xml',) as output, \
                open(TEST_DOCUMENTS / 'vers2emtsv.xml') as check:
            self.assertEqual(output.read(), check.read())

    def test_novel_levelup_emtsv(self):
        transform_level(TEI_EXAMPLES / 'HU00011short.xml', 2,
                        TEST_DOCUMENTS / 'novel2emtsv_output.xml',
                        nlp_args={'nlp_lib': 'emtsv', 'msd': 'xpos', 'emtsv_server': 'http://emtsv.elte-dh.hu:5000'})
        with open(TEST_DOCUMENTS / 'novel2emtsv_output.xml',) as output, \
                open(TEST_DOCUMENTS / 'novel2emtsv.xml') as check:
            self.assertEqual(output.read(), check.read())

    def test_drama_levelup_emtsv(self):
        transform_level(TEI_EXAMPLES / 'dramakorpusz1short.xml', 2,
                        TEST_DOCUMENTS / 'drama2emtsv_output.xml',
                        nlp_args={'nlp_lib': 'emtsv', 'msd': 'xpos', 'emtsv_server': 'http://emtsv.elte-dh.hu:5000'})
        with open(TEST_DOCUMENTS / 'drama2emtsv_output.xml',) as output, \
                open(TEST_DOCUMENTS / 'drama2emtsv.xml') as check:
            self.assertEqual(output.read(), check.read())


if __name__ == '__main__':

    TestTEIFileMethods.tei_all_validator = create_tei_validator(BASE_DIR / 'src/teiutils/validators/tei_all.rng')
    TestTEIFileMethods.eltec_1_validator = create_tei_validator(BASE_DIR / 'src/teiutils/validators/eltec-1.rng')
    unittest.main()
