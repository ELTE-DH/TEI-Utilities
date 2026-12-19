from json import loads as json_loads
from teiutils.tei.common.parsing_utils import get_tag, get_tag_text, filter_attributes, splitname, non_mandatory_meta


# The functions are ordered according to their type: base, or full.
# - BASE METADATA functions return metadata as concatenated strings where values from different tags are joined using
#   the 'sep' variable's value. These functions extract a single type of metadata, such as titles or authors.
#       - The 'sep' argument is default for all BASE METADATA functions, however, is present in all as default to allow
#         partial calling.
#       - Some of these functions have a keyword argument 'flat'. If set to True, the function returns the extracted
#         metadata as a tuple instead of a concatenated string.
# - FULL METADATA functions return dictionaries that contain all the metadata found within a broader metadata
#   category such as all publication data.
#
# ARGUMENTS:
# All functions:
#   - soup: BeautifulSoup4 object created form TEI XML document.
#   - filename: (string) file name of TEI XML document.
#   - no_data: (string) value to use if no result found.
# String output functions:
#   - sep: (string) separator character for string output metadata functions.
#   - flat: (bool) If True, results of string output metadata functions are returned as one string, if False, then
#           separately as tuple.
# Dictionary output functions:
#   - filter_attrs: (tuple) selected keys of metadata from return dictionary. See function docstrings for options.
#   - *xenodata_block: (string) Required argument for xenodata_article function ONLY. Choose which xenodata block
#                       to return. Options: 'source', 'warc', 'tei'.
#
# Some of these functions are identical to their counterparts in the other genre parsing submodules,
#  however they are kept separate to allow making genre-specific changes.
#
# Parsing functions are called uniformly using the itertools.partial method in the teifile.py script
#  for allowing possible extension later.
# This is why all of them must contain the 'soup', 'filename', and 'no_data' arguments,
#  even though not every function uses them.


# ############################################## BASE METADATA FUNCTIONS ###############################################
def main_title_article(soup, filename, no_data, sep: str = ';'):
    """
    Returns main title for articles (without sub/secondary titles).
    Same as: main_title_drama, main_title_novel, main_title_poem
    """
    _, _ = no_data, sep

    title_base = get_tag(soup, ('teiHeader', 'fileDesc', 'titleStmt'))
    title_tags = title_base.find_all('title')
    if len(title_tags) == 0:
        raise ValueError(f'No title found in {filename} TEI XML!')

    elif len(title_tags) == 1:
        # If no distinction between sub- and main title, then return only title.
        main_title_text = get_tag_text(get_tag(title_base, 'title'))

    elif len(title_tags) == 2:
        # If distinct sub- and main title present in TEI, then return main title
        main_title_text = get_tag_text(get_tag(title_base, {'title': {'type': 'main'}}))

    else:
        raise ValueError(f'Unknown title tag scheme found in {filename} TEI XML!')

    return main_title_text


def sub_title_article(soup, filename, no_data, sep: str = ';'):
    """
    Returns sub/secondary title for articles.
    Non-mandatory metadata - Is not required to be in TEI XML document.
        - exists: returns metadata value.
        - does not exist: returns the no_data value.
    Handled by the non_mandatory_meta function.
    Same as: sub_title_drama, sub_title_novel, sub_title_poem
    """
    _ = filename, sep

    return non_mandatory_meta(soup, ('teiHeader', 'fileDesc', 'titleStmt', {'title': {'type': 'sub'}}), no_data,
                              text=True)


def author_article(soup, filename, no_data, flat: bool = True, sep: str = ';'):
    """
    Returns author(s) for articles.
    Non-mandatory metadata - Is not required to be in TEI XML document.
        - exists: returns metadata value.
        - does not exist: returns the no_data value.
    """
    _ = filename

    result = []
    for author in get_tag(soup, ('teiHeader', 'fileDesc', 'titleStmt')).find_all('author'):
        persname_tag = get_tag(author, 'persName')
        result.append(get_tag_text(persname_tag))

    if len(result) == 0:
        return no_data

    elif not flat:
        return tuple(result)
    else:
        return sep.join(result)


def date_published_article(soup, filename, no_data, sep: str = ';'):
    """
    Returns original publish date of articles.
    Non-mandatory metadata - Is not required to be in TEI XML document.
        - exists: returns metadata value.
        - does not exist: returns the no_data value.
    Handled by the non_mandatory_meta function.
    """
    _ = filename, sep

    return non_mandatory_meta(soup, ('teiHeader', 'sch:datePublished'),
                              no_data, text=True)


def date_modified_article(soup, filename, no_data, sep: str = ';'):
    """
    Returns modification date of articles.
    Non-mandatory metadata - Is not required to be in TEI XML document.
        - exists: returns metadata value.
        - does not exist: returns the no_data value.
    Handled by the non_mandatory_meta function.
    """
    _ = filename, sep

    return non_mandatory_meta(soup, ('teiHeader', 'sch:dateModified'), no_data, text=True)


def source_article(soup, filename, no_data, sep: str = ';'):
    """
    Returns source of articles.
    Non-mandatory metadata - Is not required to be in TEI XML document.
        - exists: returns metadata value.
        - does not exist: returns the no_data value.
    Handled by the non_mandatory_meta function.
    """
    _ = filename, sep

    return non_mandatory_meta(soup, ('teiHeader', 'sch:source'), no_data, text=True)


def section_article(soup, filename, no_data, sep: str = ';'):
    """
    Returns newspaper or portal section/column of articles.
    Non-mandatory metadata - Is not required to be in TEI XML document.
        - exists: returns metadata value.
        - does not exist: returns the no_data value.
    Handled by the non_mandatory_meta function.
    """
    _ = filename, sep

    return non_mandatory_meta(soup, ('teiHeader', 'sch:articleSection'), no_data, text=True)


def keywords_article(soup, filename, no_data, flat: bool = True, sep: str = ';'):
    """
    Returns keywords/hashtags of articles.
    """
    _ = filename

    tei_header = get_tag(soup, ('teiHeader',))
    keyword_tags = tei_header.find_all('sch:keywords')
    if len(keyword_tags) == 0:
        return no_data

    keywords = tuple([get_tag_text(tag) for tag in keyword_tags])
    if flat:
        return sep.join(keywords)
    else:
        return keywords


def url_article(soup, filename, no_data, sep: str = ';'):
    """
    Returns URL of articles.
    Non-mandatory metadata - Is not required to be in TEI XML document.
        - exists: returns metadata value.
        - does not exist: returns the no_data value.
    Handled by the non_mandatory_meta function.
    """
    _ = filename, sep

    return non_mandatory_meta(soup, ('teiHeader', 'sch:url'), no_data, text=True)


def pages_article(soup, filename, no_data, flat: bool = True, sep: str = ';'):
    """
    Returns URL of articles.
    """
    _ = filename, sep

    pages_tag = get_tag(soup, {'div': {'type': 'pages'}}, strict=False)
    if pages_tag is None:
        return no_data

    pages = [get_tag(tag, return_attr='source') for tag in soup.find_all('div', {'type': 'page'})]

    if flat:
        return sep.join(pages)
    else:
        return pages


def ispartof_article(soup, filename, no_data, sep: str = ';'):
    """
    Returns content of sch:ispartOf tag from first xenodata tag. For articles it indicates the portal.
    Non-mandatory metadata - Is not required to be in TEI XML document.
        - exists: returns metadata value.
        - does not exist: returns the no_data value.
    Handled by the non_mandatory_meta function.
    """
    _ = filename, sep

    return non_mandatory_meta(soup, ('xenoData', {'sch:ispartOf': {'rdf:resource': True}}), no_data, text=True)


# ############################################## FULL METADATA FUNCTIONS ###############################################
def full_title_article(soup, filename, no_data, flat: bool = True, sep: str = ';'):
    """
    Returns title, and if applicable, the subtitle.
    Same as: full_title_drama, full_title_novel, full_title_poem
    """
    _ = no_data

    title_base = get_tag(soup, ('teiHeader', 'fileDesc', 'titleStmt'))
    title_tags = title_base.find_all('title')
    if len(title_tags) == 1:
        title_tuple = (get_tag_text(get_tag(title_base, 'title')),)

    elif len(title_tags) == 2:
        main_title_text = get_tag_text(get_tag(title_base, {'title': {'type': 'main'}}))
        sub_title_text = get_tag_text(get_tag(title_base, {'title': {'type': 'sub'}}))
        title_tuple = (main_title_text, sub_title_text)

    elif len(title_tags) > 2:
        raise ValueError(f'{len(title_tags)} title tags found in {filename} - handling function takes either 1 or 2!')

    else:
        raise ValueError(f'No title tags found in {filename} !')

    if flat:
        return sep.join(title_tuple)
    else:
        return title_tuple


def resp_article(soup, filename, no_data, filter_attrs: set = None):
    """
    Returns contents of the editionStmt tag of article.
    Filter options: 'edition', 'organisation', 'contributors'
    """
    _ = no_data

    resp_base = get_tag(soup, ('teiHeader', 'fileDesc', 'editionStmt'))

    # Declare dictionaries that require appending and will be inserted into filter_dictionary at the end
    organisation, contributors = {}, {}

    all_resp = resp_base.find_all('respStmt')
    if len(all_resp) == 0:
        raise AttributeError(f'The editionStmt tag in {filename} contains no respStmt tags!')

    for resp in all_resp:
        resp_tag = get_tag(resp, 'resp', strict=False)
        if resp_tag is not None:
            resp_tag_text = get_tag_text(resp_tag)
            org_resp = get_tag(resp, 'orgName', strict=False)
            if org_resp is not None:
                # This section is where (ARTICLE) resp_article function deviates from (DRAMA) resp_drama due to
                # inconsistency in data. Future fix of TEI documents expected TODO.
                organisation[resp_tag_text] = {'organisation_name': get_tag_text(get_tag(resp, 'orgName'))}
                ref_value = get_tag(resp, ('orgName', 'ref'), 'type', strict=False)
                if ref_value is not None:
                    organisation[resp_tag_text]['link'] = ref_value

            pers_resp = get_tag(resp, 'persName', strict=False)
            if pers_resp is not None:
                name = [get_tag_text(get_tag(resp, ('persName', 'surname')))]
                for forename in get_tag(resp, 'persName').find_all('forename'):
                    name.append(get_tag_text(forename))

                contributors[resp_tag_text] = {'name': tuple(name)}
                ref_value_tag = get_tag(resp, ('persName', 'ref'), strict=False)
                if ref_value_tag is not None:
                    contributors[resp_tag_text]['orcid'] = get_tag_text(ref_value_tag)

    # Error handling if for loop returns empty results for either <resp> tag.
    if len(organisation) == 0 or len(contributors) == 0:
        raise AttributeError(f'Either the orgName or persName tags returned empty from the <resp> metadata section'
                             f' in {filename} !')

    filter_dictionary = {'edition': get_tag_text(get_tag(resp_base, 'edition')),
                         'organisation': organisation,
                         'contributors': contributors
                         }

    return filter_attributes(filter_attrs, filter_dictionary)


def bibl_article(soup, filename, no_data, filter_attrs: set = None):
    """
    Returns all data from the bibl tag within the sourceDesc tag.
    Filter options: 'main_title', 'authors', 'publisher_organisation', 'publisher_organisation_place',
                    'publisher_reference_source', 'publisher_refernce_source_type', 'publisher_reference',
                    'publisher_data_date', 'publishing_location', 'availability', 'publishing_date'
    """

    bibl_base = get_tag(soup, ('teiHeader', 'fileDesc', 'sourceDesc', 'bibl'))

    # Extract authors
    all_authors = bibl_base.find_all('author')
    if len(all_authors) == 0:
        authors = no_data
    else:
        authors = []
        for author in all_authors:
            # Authors are not split into forename lastname tuples as data is often inaccurate
            authors.append(get_tag_text(get_tag(author, 'persName')))
        authors = tuple(authors)

    # Extract copyright data
    availability = [get_tag_text(p) for p in get_tag(bibl_base, 'availability').find_all('p')]
    if len(availability) == 0:
        availability = no_data
    else:
        availability_date = get_tag(bibl_base, ('availability', 'date'), 'when', strict=False)
        if availability_date is not None:
            availability.append(availability_date)
        availability = tuple(availability)

    publishing_tag_location_tag = get_tag(bibl_base, 'pubPlace', strict=False)
    if publishing_tag_location_tag is not None:
        publishing_tag_location = tuple(get_tag_text(publishing_tag_location_tag, strip=False).split())
    else:
        publishing_tag_location = no_data

    publisher_reference_source = get_tag(bibl_base, ('publisher', 'ref'), 'source', strict=False, no_data=no_data)
    publisher_refernce_source_type = get_tag(bibl_base, ('publisher', 'ref'), 'type', strict=False, no_data=no_data)
    publisher_data_date = get_tag(bibl_base, ('publisher', 'date'), 'when', strict=False, no_data=no_data)

    filter_dictionary = {'main_title': get_tag_text(get_tag(bibl_base, 'title')),
                         'authors': authors,
                         'publisher_organisation': get_tag_text(get_tag(bibl_base, ('publisher', 'orgName'))),
                         'publisher_organisation_place': get_tag_text(get_tag(bibl_base, ('publisher', 'placeName'))),
                         'publisher_reference_source': publisher_reference_source,
                         'publisher_refernce_source_type': publisher_refernce_source_type,
                         'publisher_reference': get_tag_text(get_tag(bibl_base, ('publisher', 'ref'))),
                         'publisher_data_date': publisher_data_date,
                         'publishing_location': publishing_tag_location,
                         'availability': availability,
                         'publishing_date': get_tag(bibl_base, 'date', 'when', recursive=False, strict=False,
                                                    no_data=no_data)
                         }

    # None of the values could be extracted
    if all(elem == no_data for elem in filter_dictionary.values()):
        raise ValueError(f'No data could be extracted from the <bibl> tag in {filename} !')

    return filter_attributes(filter_attrs, filter_dictionary)


def publication_article(soup, filename, no_data, filter_attrs: set = None):
    """
    Returns all available data from publicationStmt tags.
    Filter options: 'publisher_organisation', 'publisher_reference_type', 'publisher_reference',
                    'publisher_tag_location', 'publisher_tag_location_reference_type',
                    'publisher_tag_location_reference', 'publishing_date', 'publication_id_number_type',
                    'publication_id_number', 'availability'
    """
    publication_base = get_tag(soup, ('teiHeader', 'fileDesc', 'publicationStmt'))

    availability = []
    # Creates tuple of data from each 'p' tag in the 'availability' tag including the content of 'ref' tags
    for p_tag in get_tag(publication_base, 'availability').find_all('p'):
        availability_data_tuple = (''.join(p_tag.find_all(text=True, recursive=False)).strip(),  # Title of source
                                   get_tag(p_tag, ('ref',), 'type', strict=False, no_data=no_data),  # Usually 'url'
                                   get_tag_text(get_tag(p_tag, 'ref'))  # The actual URL
                                   )
        availability.append(availability_data_tuple)

    publisher_tag_location = ''.join(get_tag(publication_base, 'pubPlace').find_all(text=True, recursive=False)).strip()

    filter_dictionary = {'publisher_organisation': get_tag_text(get_tag(publication_base, ('publisher', 'orgName'))),
                         'publisher_reference_type': get_tag(publication_base, ('publisher', 'ref'), 'type'),
                         'publisher_reference': get_tag_text(get_tag(publication_base, ('publisher', 'ref'))),
                         'publisher_tag_location': publisher_tag_location,
                         'publisher_tag_location_reference_type': get_tag(publication_base, ('pubPlace', 'ref'),
                                                                          'type'),
                         'publisher_tag_location_reference': get_tag_text(get_tag(publication_base,
                                                                                  ('pubPlace', 'ref'))),
                         'publishing_date': get_tag_text(get_tag(publication_base, 'date')),
                         'publication_id_number_type': get_tag(publication_base, 'idno', 'type'),
                         'publication_id_number': get_tag_text(get_tag(publication_base, 'idno')),
                         'availability': tuple(availability)
                         }

    # Error handling for empty find_all results
    if len(availability) == 0 or len(publisher_tag_location) == 0:
        raise AttributeError(f'Failed to retrieve data from availability/pubPlace tags within'
                             f' the <publicationStmt> tag of {filename} !')

    return filter_attributes(filter_attrs, filter_dictionary)


def xenodata_article(soup, filename, no_data, xenodata_block, filter_attrs: set = None):
    """
    Returns xenodata information from article TEI.
    Required argument is xenodata block, can be: 'source', 'warc', 'tei'.
    Filter options:
        ~ 'source': 'xmlns_rdf', 'xmlns_sch', 'xmlns_skos', 'description', 'type', 'ispartof_resource', 'ispartof',
           'language', 'license_resource', 'license', 'url', 'name', 'date_published', 'author', 'keywords'
        ~ 'warc': 'xmlns_rdf', 'xmlns_sch', 'description', 'type', 'date_published', 'identifier_taglink',
           'identifier_dict', 'identifier_idno'
        ~ 'tei': 'xmlns_rdf', 'xmlns_sch', 'description', 'identifier', 'type', 'date_published', 'last_reviewed',
           'contributors', 'license'
    """
    xenodata_blocks = get_tag(soup, 'teiHeader').find_all('xenoData')

    # Error handling for find_all returning less than needed from xenodata tags
    if len(xenodata_blocks) < 3:
        raise AttributeError(f'Could not retrieve all data from xenodata tag in {filename},'
                             f' some sections may be missing!')

    if xenodata_block == 'source':
        xeno_base = xenodata_blocks[0]
        rdf = get_tag(xeno_base, ('rdf:RDF',))

        keywords = tuple([get_tag_text(keyword) for keyword in rdf.find_all('sch:keywords')])
        if len(keywords) == 0:
            keywords = no_data

        authors = tuple([get_tag_text(keyword) for keyword in rdf.find_all('sch:author')])
        if len(authors) == 0:
            keywords = no_data

        filter_dictionary = {'xmlns_rdf': xeno_base['xmlns:rdf'],
                             'xmlns_sch': xeno_base['xmlns:sch'],
                             'xmlns_skos': xeno_base['xmlns:skos'],
                             'description': get_tag(rdf, 'rdf:Description', 'rdf:about'),
                             'type': get_tag(rdf, 'sch:type', 'rdf:resource'),
                             'ispartof_resource': non_mandatory_meta(rdf, 'sch:ispartOf', no_data, 'rdf:resource'),
                             'ispartof': get_tag_text(get_tag(rdf, 'sch:ispartOf')),
                             'language': non_mandatory_meta(rdf, 'sch:inLanguage', no_data, text=True),
                             'license_resource': non_mandatory_meta(rdf, 'sch:license', no_data, 'rdf:resource'),
                             'license': non_mandatory_meta(rdf, 'sch:license', no_data, text=True),
                             'url': get_tag_text(get_tag(rdf, 'sch:url')),
                             'name': get_tag_text(get_tag(rdf, 'sch:name')),
                             'date_published': non_mandatory_meta(rdf, 'sch:datePublished', no_data, text=True),
                             'date_modified': non_mandatory_meta(rdf, 'sch:dateModified', no_data, text=True),
                             'section': non_mandatory_meta(rdf, 'sch:articleSection', no_data, text=True),
                             'author': authors,
                             'keywords': keywords,
                             }

    elif xenodata_block == 'warc':
        xeno_base = xenodata_blocks[1]

        rdf = get_tag(xeno_base, ('rdf:RDF',))
        identifiers = rdf.find_all('sch:identifier')

        filter_dictionary = {'xmlns_rdf': xeno_base['xmlns:rdf'],
                             'xmlns_sch': xeno_base['xmlns:sch'],
                             'description': get_tag(rdf, ('rdf:Description',), 'rdf:about'),
                             'type': get_tag_text(get_tag(rdf, 'sch:type')),
                             'date_published': non_mandatory_meta(rdf, 'sch:sdDatePublished', no_data, text=True),
                             'identifier_taglink': identifiers[0]['rdf:about'],
                             'identifier_dict': json_loads(get_tag_text(identifiers[1])),
                             'identifier_idno': get_tag_text(identifiers[2])
                             }

    elif xenodata_block == 'tei':
        xeno_base = xenodata_blocks[2]

        rdf = get_tag(xeno_base, ('rdf:RDF',))

        contributors = []
        for contributor in rdf.find_all('sch:contributor'):
            contributor_dict = {'name': splitname(get_tag_text(contributor)),
                                'id': get_tag(contributor, return_attr='rdf:resource')
                                }
            contributors.append(contributor_dict)

        filter_dictionary = {'xmlns_rdf': xeno_base['xmlns:rdf'],
                             'xmlns_sch': xeno_base['xmlns:sch'],
                             'description': get_tag(rdf, ('rdf:Description',), 'rdf:about'),
                             'identifier': get_tag_text(get_tag(rdf, 'sch:identifier')),
                             'type': get_tag_text(get_tag(rdf, 'sch:type')),
                             'date_published': non_mandatory_meta(rdf, 'sch:sdDatePublished', no_data, text=True),
                             'last_reviewed': non_mandatory_meta(rdf, 'sch:lastReviewed', no_data, text=True),
                             'contributors': tuple(contributors),
                             'license': non_mandatory_meta(rdf, 'sch:license', no_data, 'rdf:resource')
                             }

        # Error handling for empty results for find_all contributors
        if len(contributors) == 0:
            raise AttributeError(f'Could not retrieve data from sch:contributor tag in TEI XML xenodata tag group in'
                                 f' {filename} !')

    else:
        raise ValueError('Xenodata method invalid! xenodata_block argument options: [source, warc, tei] !')

    return filter_attributes(filter_attrs, filter_dictionary)


def revision_article(soup, filename, no_data):
    """
    Returns all data from revisionDesc tags from article.
    Iterating through change tags within revisionDesc tag, the function returns source, time, and content
     of change made if available.
    Same as: revision_novel, revision_poem
    """
    _ = filename

    xml_base = get_tag(soup, ('teiHeader', 'revisionDesc'))

    # Requires no error handling for empty results as there may have not been any changes made
    return_changes = []
    for tag in xml_base.find_all('change'):
        change = {}
        if tag.has_attr('source'):
            change_source = tag['source']
            change['source'] = change_source

        if tag.has_attr('when'):
            change['date'] = tag['when']  # change_date

        change_instance_tag = tag.get_text(strip=True)
        if len(change_instance_tag) > 0:
            change_instance = ' '.join(change_instance_tag.split())
            change['change'] = change_instance
        return_changes.append(change)

    if len(return_changes) > 0:
        return tuple(return_changes)
    else:
        return no_data