from teiutils.tei.common.lowercase_letters_hun import LOWERCASE_LETTERS_HUN
from teiutils.tei.common.parsing_utils import get_tag, get_tag_text, filter_attributes, non_mandatory_meta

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
def main_title_folksong(soup, filename, no_data, sep: str = ';'):
    """
    Returns main title for folksong.
    Same as: main_title_article, main_title_drama, main_title_novel, main_title_poem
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


def sub_title_folksong(soup, filename, no_data, sep: str = ';'):
    """
    Returns sub/secondary title for folksong.
    Non-mandatory metadata - Is not required to be in TEI XML document.
        - exists: returns metadata value.
        - does not exist: returns the no_data value.
    Handled by the non_mandatory_meta function.
    Same as: sub_title_article, sub_title_drama, sub_title_novel, sub_title_poem
    """
    _ = filename, sep

    return non_mandatory_meta(soup, ('teiHeader', 'fileDesc', 'titleStmt', {'title': {'type': 'sub'}}), no_data,
                              text=True)


def author_folksong(soup, filename, no_data, flat: bool = True, sep: str = ';'):
    """
    Returns author(s) of poem.
    Non-mandatory metadata - Is not required to be in TEI XML document.
        - exists: returns metadata value.
        - does not exist: returns the no_data value.
    Same as: author_novel, author_drama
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


def author_dates_poem(soup, filename, no_data, sep: str = ';'):
    """
    Returns author dates for poem.
    Non-mandatory metadata - Is not required to be in TEI XML document.
        - exists: returns metadata value.
        - does not exist: returns the no_data value.
    Handled by the non_mandatory_meta function.
    """
    _ = filename, sep

    return non_mandatory_meta(soup, ('teiHeader', 'fileDesc', 'titleStmt', 'author', 'date'),
                              no_data, text=True)


def author_idno_folksong(soup, filename, no_data, sep: str = ';'):
    """
    Returns identification code for author for poem.
    Non-mandatory metadata - Is not required to be in TEI XML document.
        - exists: returns metadata value.
        - does not exist: returns the no_data value.
    Same as: author_idno_drama, author_idno_novel
    """
    _ = filename

    idno_tag = get_tag(soup, ('teiHeader', 'fileDesc', 'titleStmt', 'author', {'idno': {'type': True}}), strict=False)
    if idno_tag is None:
        return no_data

    return f'{get_tag(idno_tag, return_attr="type")}{sep}{get_tag_text(idno_tag)}'


# ############################################## FULL METADATA FUNCTIONS ###############################################
def full_title_folksong(soup, filename, no_data, flat: bool = True, sep: str = ';'):
    """
    Returns title, and if applicable, the subtitle for folksong.
    Same as: full_title_article, full_title_drama, full_title_novel, full_title_poem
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


def resp_folksong(soup, filename, no_data, filter_attrs: set = None):
    """
    Returns contents of respStmt tag of folksong.
    Filter options: 'edition', 'contributors'
    Same function as resp_poem
    """
    _ = no_data

    resp_base = get_tag(soup, ('teiHeader', 'fileDesc', 'titleStmt', 'respStmt'))
    contributors = []
    for pers_name_tag in resp_base.find_all('persName'):
        name = [get_tag_text(get_tag(pers_name_tag, 'surname'))]
        for forename in pers_name_tag.find_all('forename'):
            name.append(get_tag_text(forename))
        name_to_append = {'name': tuple(name)}
        name_ref = get_tag(pers_name_tag, 'ref', 'target', strict=False)
        if name_ref is not None:
            name_to_append['id'] = name_ref
        contributors.append(name_to_append)

    # Error handling if for loop returns empty results for either <persName> tag.
    if len(contributors) == 0:
        raise AttributeError(f'No data could be extracted from the <resp> tag in the {filename} novel XML!')

    filter_dictionary = {'edition': get_tag_text(get_tag(resp_base, 'resp')),
                         'contributors': tuple(contributors)
                         }

    return filter_attributes(filter_attrs, filter_dictionary)


def extent_folksong(soup, filename, no_data, filter_attrs: set = None, sep: str = ';'):
    """
    Returns contents of extent tag in folksong.
    Filter options: 'words'
    Same as: extent_novel, extent_poem
    """
    _ = filename, no_data, sep

    filter_dictionary = {}
    for measure in get_tag(soup, ('teiHeader', 'fileDesc', 'extent')).find_all('measure'):
        filter_dictionary[measure['unit']] = get_tag_text(measure)

    return filter_attributes(filter_attrs, filter_dictionary)


def bibl_folksong(soup, filename, no_data, filter_attrs: set = None):
    """
    Returns contents of bibl tag within sourceDesc tag in folksong.
    Filter options: 'main_title', 'authors', 'related_copy_text_title', 'related_copy_text_publishing_date',
                    'related_copy_text_publisher', 'related_copy_text_reference', 'related_copy_text_responsibility',
                    'related_copy_text_responsible_individuals'
    Same as: bibl_poem
    """

    # Get title
    bibl_base = get_tag(soup, ('teiHeader', 'fileDesc', 'sourceDesc', 'bibl'))
    # Get author
    author_list = []
    for author in bibl_base.find_all('author'):
        name = [get_tag_text(get_tag(author, ('persName', 'surname')))]
        for forename in get_tag(author, 'persName').find_all('forename'):
            name.append(get_tag_text(forename))
        author_data_dict = {'name': tuple(name)}
        author_id_type = get_tag(author, 'idno', 'type', strict=False)
        if author_id_type is not None:
            author_data_dict.update({author_id_type: non_mandatory_meta(author, 'idno', no_data, text=True)})
        author_list.append(author_data_dict)
    if len(author_list) == 0:
        author_list = no_data
    else:
        author_list = tuple(author_list)

    related_item_base = get_tag(bibl_base, ('relatedItem', 'bibl'))
    related_item_respstmt_base = get_tag(bibl_base, ('relatedItem', 'bibl', 'respStmt'))

    person_list = []
    for person in related_item_respstmt_base.find_all('persName'):
        current_name = [person.surname.get_text(strip=True)]
        current_name.extend(get_tag_text(forename) for forename in person.find_all('forename'))
        person_list.append(tuple(current_name))
    if len(person_list) == 0:
        person_list = no_data
    else:
        person_list = tuple(person_list)

    filter_dictionary = {'main_title': get_tag_text(get_tag(bibl_base, 'title')),
                         'authors': author_list,
                         'related_copy_text_title': non_mandatory_meta(related_item_base, 'title', no_data, text=True),
                         'related_copy_text_publishing_date': non_mandatory_meta(related_item_base, 'date', no_data,
                                                                                 'when'),
                         'related_copy_text_publisher': non_mandatory_meta(related_item_base, 'publisher', no_data,
                                                                           text=True),
                         'related_copy_text_reference': non_mandatory_meta(related_item_base, 'ref', no_data, 'target'),
                         'related_copy_text_responsibility': non_mandatory_meta(related_item_respstmt_base, 'resp',
                                                                                no_data, text=True),
                         'related_copy_text_responsible_individuals': person_list
                         }

    # None of the values could be extracted
    if all(elem == no_data for elem in filter_dictionary.values()):
        raise ValueError(f'No data could be extracted from the <bibl> tag in {filename} !')

    return filter_attributes(filter_attrs, filter_dictionary)


def publication_folksong(soup, filename, no_data, filter_attrs: set = None):
    """
    Returns all available data from publicationStmt tags.
    Non-mandatory metadata - Is not required to be in TEI XML document.
        - exists: returns metadata value.
        - does not exist: returns the no_data value.
    Handled by the non_mandatory_meta function.
    Same as: publication_novel, publication_poem
    """
    _, _ = filename, filter_attrs

    return non_mandatory_meta(soup, ('teiHeader', 'fileDesc', 'publicationStmt'), no_data, text=True)


def revision_folksong(soup, filename, no_data):
    """
    Returns all data from revisionDesc tags from folksong.
    Iterating through change tags within revisionDesc tag, the function returns source, time, and content
    of change made if available.
    Same as: revision_novel, revision_article, revision_poem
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


def language_folksong(soup, filename, no_data, filter_attrs: set = None):
    """
    Returns poem TEI language information from langUsage tag.
    Non-mandatory metadata - Is not required to be in TEI XML document.
        - exists: returns metadata value.
        - does not exist: returns the no_data value.
    Filter options: 'language', 'language_ident'
    Same as: language_poem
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


def textclass_folksong(soup, filename, no_data):
    """
    Returns textClass data for poem TEI.
    Non-mandatory metadata - Is not required to be in TEI XML document.
        - exists: returns metadata value.
        - does not exist: returns the no_data value.
    Handled by the non_mandatory_meta function.
    Same as: textclass_poem
    """
    _ = filename

    return non_mandatory_meta(soup, ('teiHeader', 'profileDesc', 'textClass', 'catRef'), no_data, 'target')


def encoding_folksong(soup, filename, no_data, filter_attrs: set = None):
    """
    Returns encoding data for poem TEI.
    Same as: encoding_poem
    """
    _ = no_data

    xml_base = get_tag(soup, ('teiHeader', 'encodingDesc'))
    category_list = []
    for category in get_tag(xml_base, ('classDecl', 'taxonomy', 'category')).find_all('category'):
        category_list.append((get_tag(category, return_attr='xml:id'), get_tag_text(get_tag(category, 'catDesc'))))

    # Filter dictionary
    filter_dictionary = {'project_desc': get_tag_text(get_tag(xml_base, ('projectDesc', 'p'))),
                         'taxonomy_id': get_tag(xml_base, ('classDecl', 'taxonomy'), 'xml:id'),
                         'category_description_id': get_tag(xml_base, ('classDecl', 'taxonomy', 'category'), 'xml:id'),
                         'category_description': get_tag_text(get_tag(xml_base,
                                                              ('classDecl', 'taxonomy', 'category', 'catDesc'))),
                         'category_description_subcategories': tuple(category_list)
                         }

    # Error handling for empty results for find_all category tags
    if len(category_list) == 0:
        raise AttributeError(f'Failed to retrieve data from category tags in encodingDesc tag in {filename} !')

    return filter_attributes(filter_attrs, filter_dictionary)
