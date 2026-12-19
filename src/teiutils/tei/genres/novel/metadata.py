from teiutils.tei.common.lowercase_letters_hun import LOWERCASE_LETTERS_HUN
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
#
# Some of these functions are identical to their counterparts in the other genre parsing submodules,
#  however they are kept separate to allow making genre-specific changes.
#
# Parsing functions are called uniformly using the itertools.partial method in the teifile.py script
#  for allowing possible extension later.
# This is why all of them must contain the 'soup', 'filename', and 'no_data' arguments,
#  even though not every function uses them.


# ############################################## BASE METADATA FUNCTIONS ###############################################
def main_title_novel(soup, filename, no_data, sep: str = ';'):
    """
    Returns main title for novel.
    Same as: main_title_article, main_title_drama, main_title_poem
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


def sub_title_novel(soup, filename, no_data, sep: str = ';'):
    """
    Returns sub/secondary title for novel.
    Non-mandatory metadata - Is not required to be in TEI XML document.
        - exists: returns metadata value.
        - does not exist: returns the no_data value.
    Handled by the non_mandatory_meta function.
    Same as: sub_title_article, sub_title_drama, sub_title_poem
    """
    _ = filename, sep

    return non_mandatory_meta(soup, ('teiHeader', 'fileDesc', 'titleStmt', {'title': {'type': 'sub'}}), no_data,
                              text=True)


def author_novel(soup, filename, no_data, flat: bool = True, sep: str = ';'):
    """
    Returns author(s) of novel.
    Non-mandatory metadata - Is not required to be in TEI XML document.
        - exists: returns metadata value.
        - does not exist: returns the no_data value.
    Same as: author_poem, author_drama
    """
    _ = filename

    result = []
    for author in get_tag(soup, ('teiHeader', 'fileDesc', 'titleStmt')).find_all('author'):
        name = [get_tag_text(get_tag(author, 'surname'))]
        for forename in author.find_all('forename'):
            forename_str = get_tag_text(forename)
            if LOWERCASE_LETTERS_HUN.issuperset(forename_str.lower()):
                name.append(forename_str)
        result.append(tuple(name))

    if len(result) == 0:
        return no_data

    elif not flat:
        return tuple(result)
    else:
        return sep.join(' '.join(author_names) for author_names in result)


def date_published_novel(soup, filename, no_data, sep: str = ';'):
    """
    Returns publish date of the first edition of the novel from the firstEdition date tag in bibl of teiHeader.
    Non-mandatory metadata - Is not required to be in TEI XML document.
        - exists: returns metadata value.
        - does not exist: returns the no_data value.
    Handled by the non_mandatory_meta function.
    """
    _ = filename, sep

    return non_mandatory_meta(soup, ('teiHeader', {'bibl': {'type': 'firstEdition'}}, 'date'),
                              no_data, text=True)


def author_dates_novel(soup, filename, no_data, sep: str = ';'):
    """
    Returns author dates for novel.
    Non-mandatory metadata - Is not required to be in TEI XML document.
        - exists: returns metadata value.
        - does not exist: returns the no_data value.
    Handled by the non_mandatory_meta function.
    """
    _ = filename, sep

    return non_mandatory_meta(soup, ('teiHeader', 'fileDesc', 'titleStmt', 'author', 'date'), no_data, text=True)


def author_idno_novel(soup, filename, no_data, sep: str = ';'):
    """
    Returns identification code type and code for author for novel.
    Non-mandatory metadata - Is not required to be in TEI XML document.
        - exists: returns metadata value.
        - does not exist: returns the no_data value.
    Same as: author_idno_poem, author_idno_drama
    """
    _ = filename

    idno_tag = get_tag(soup, ('teiHeader', 'fileDesc', 'titleStmt', 'author', {'idno': {'type': True}}), strict=False)
    if idno_tag is None:
        return no_data

    return f'{get_tag(idno_tag, return_attr="type")}{sep}{get_tag_text(idno_tag)}'


# ############################################## FULL METADATA FUNCTIONS ###############################################
def full_title_novel(soup, filename, no_data, flat: bool = True, sep: str = ';'):
    """
    Returns title, and if applicable, the subtitle for novel.
    Same as: full_title_article, full_title_drama, full_title_poem
    """
    _ = no_data

    title_base = get_tag(soup, ('teiHeader', 'fileDesc', 'titleStmt'))
    title_tags = title_base.find_all('title')
    if len(title_tags) == 1:
        title_tuple = (get_tag_text(get_tag(title_base, 'title')), )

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


def resp_novel(soup, filename, no_data, filter_attrs: set = None):
    """
    Returns contents of respStmt tag of novel.
    Filter options: 'edition', 'contributors'
    """
    _ = no_data

    resp_base = get_tag(soup, ('teiHeader', 'fileDesc', 'titleStmt', 'respStmt'))
    contributors = []
    for name in resp_base.find_all('name'):
        name_to_append = {'name': splitname(get_tag_text(name))}
        name_ref = get_tag(name, 'ref', 'target', strict=False)
        if name_ref is not None:
            name_to_append['id'] = name_ref
        contributors.append(name_to_append)

    # Error handling if for loop returns empty results for either <name> tag.
    if len(contributors) == 0:
        raise AttributeError(f'No data could be extracted from the <resp> tag in the {filename} novel XML!')

    filter_dictionary = {'edition': get_tag_text(get_tag(resp_base, 'resp')),
                         'contributors': tuple(contributors)
                         }

    return filter_attributes(filter_attrs, filter_dictionary)


def extent_novel(soup, filename, no_data, filter_attrs: set = None):
    """
    Returns contents of extent tag in novel.
    Filter options: 'words', 'pages', 'vols'
    Same as: extent_poem
    """
    _ = filename, no_data

    filter_dictionary = {}
    for measure in get_tag(soup, ('teiHeader', 'fileDesc', 'extent')).find_all('measure'):
        filter_dictionary[measure['unit']] = get_tag_text(measure)

    return filter_attributes(filter_attrs, filter_dictionary)


def bibl_novel(soup, filename, no_data, filter_attrs: set = None):
    """
    Returns all available data from bibl tag of novel.
    Non-mandatory metadata - Is not required to be in TEI XML document.
        - exists: returns metadata value.
        - does not exist: returns the no_data value.
    Filter options: 'digital_source_title', 'digital_source_date', 'digital_source_publisher',
                    'digital_source_publisher_reference', 'responsibility', 'responsibility_group', 'print_source',
                    'first_edition'
    """
    _ = filename

    digital_source_base = get_tag(soup, ('teiHeader', 'fileDesc', 'sourceDesc', {'bibl': {'type': 'digitalSource'}}))

    # Digital source base metadata
    digital_source_title = non_mandatory_meta(digital_source_base, 'title', no_data, text=True)
    digital_source_date = non_mandatory_meta(digital_source_base, 'date', no_data, text=True)
    digital_source_publisher = non_mandatory_meta(digital_source_base, 'publisher', no_data, text=True)
    digital_source_publisher_reference = non_mandatory_meta(digital_source_base, 'ref', no_data, 'target')

    responsibility = non_mandatory_meta(digital_source_base, ('respStmt', 'resp'), no_data, text=True)
    responsibility_group = [get_tag_text(person) for person
                            in get_tag(digital_source_base, 'respStmt').find_all('name')]

    # Print source and first edition
    print_source_dict = {}
    print_source_base = get_tag(digital_source_base, {'bibl': {'type': 'printSource'}})
    first_edition_dict = {}
    first_edition_base = get_tag(digital_source_base, {'bibl': {'type': 'firstEdition'}})
    for meta_tag in ['title', 'author', 'publisher', 'pubPlace', 'date', 'idno']:
        # Print source
        meta_tag_or_none_print = get_tag(print_source_base, meta_tag, strict=False)
        if meta_tag_or_none_print is not None:
            print_source_dict[f'print_source_{meta_tag[0]}'] = get_tag_text(meta_tag_or_none_print)

        # First edition
        meta_tag_or_none_first = get_tag(first_edition_base, meta_tag, strict=False)
        if meta_tag_or_none_first is not None:
            first_edition_dict[f'first_edition_{meta_tag[0]}'] = get_tag_text(meta_tag_or_none_first)

    print_source_ref = get_tag(print_source_base, ('ref',), 'target', strict=False)
    if print_source_ref is not None:
        print_source_dict['print_source_reference'] = print_source_ref

    first_edition_ref = get_tag(first_edition_base, 'ref', 'target', strict=False)
    if first_edition_ref is not None:
        print_source_dict['first_edition_reference'] = first_edition_ref

    filter_dictionary = {'digital_source_title': digital_source_title,
                         'digital_source_date': digital_source_date,
                         'digital_source_publisher': digital_source_publisher,
                         'digital_source_publisher_reference': digital_source_publisher_reference,
                         'responsibility': responsibility,
                         'responsibility_group': responsibility_group,
                         'print_source': print_source_dict,
                         'first_edition': first_edition_dict
                         }

    # If none of the tag values could be extracted, return no_data value.
    if all(elem == no_data for elem in filter_dictionary.values()):
        return no_data

    return filter_attributes(filter_attrs, filter_dictionary)


def publication_novel(soup, filename, no_data, filter_attrs: set = None):
    """
    Returns all available data from publicationStmt tags.
    Non-mandatory metadata - Is not required to be in TEI XML document.
        - exists: returns metadata value.
        - does not exist: returns the no_data value.
    Handled by the non_mandatory_meta function.
    Same as: publication_poem
    """
    _, _ = filename, filter_attrs

    return non_mandatory_meta(soup, ('teiHeader', 'fileDesc', 'publicationStmt'), no_data, text=True)


def revision_novel(soup, filename, no_data):
    """
    Returns all data from revisionDesc tags from novel.
    Iterating through change tags within revisionDesc tag, the function returns source, time, and content
     of change made if available.
    Same as: revision_poem, revision_article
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


def language_novel(soup, filename, no_data, filter_attrs: set = None):
    """
    Returns novel TEI language information from langUsage tag.
    Non-mandatory metadata - Is not required to be in TEI XML document.
        - exists: returns metadata value.
        - does not exist: returns the no_data value.
    Filter options: 'language', 'language_ident'
    """
    _ = filename

    profile_base = get_tag(soup, ('teiHeader', 'profileDesc'))
    filter_dictionary = {'language': non_mandatory_meta(profile_base, ('langUsage', 'language'), no_data, text=True),
                         'language_ident': non_mandatory_meta(profile_base, ('langUsage', 'language'), no_data,
                                                              'ident').strip()
                         }

    # If none of the tag values could be extracted, return no_data value.
    if all(elem == no_data for elem in filter_dictionary.values()):
        return no_data

    return filter_attributes(filter_attrs, filter_dictionary)


def xenodata_novel(soup, filename, no_data, filter_attrs: set = None):
    """
    Returns all data from textDesc tags.
    Filter options: 'authorGender', 'size', 'canonicity', 'timeSlot'
    """
    _ = filename, no_data

    xenodata_tag = get_tag(soup, ('teiHeader', 'xenoData', 'ns1:eltec'))

    filter_dictionary = {}
    for tag in xenodata_tag.find_all():
        filter_dictionary[tag.name.replace('ns1:', '')] = tag['key']

    return filter_attributes(filter_attrs, filter_dictionary)


def encoding_novel(soup, filename, no_data, filter_attrs: set = None):
    """
    Returns encoding data for novel TEI.
    Non-mandatory metadata - Is not required to be in TEI XML document.
        - exists: returns metadata value.
        - does not exist: returns the no_data value.
    Handled by the non_mandatory_meta function.
    """
    _, _ = filename, filter_attrs

    return non_mandatory_meta(soup, ('teiHeader', 'encodingDesc'), no_data, 'n')
