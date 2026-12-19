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
def main_title_drama(soup, filename, no_data, sep: str = ';'):
    """
    Returns main title for dramas (without sub/secondary titles).
    Same as: main_title_article, main_title_novel, main_title_poem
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


def sub_title_drama(soup, filename, no_data, sep: str = ';'):
    """
    Returns sub/secondary title for dramas.
    Non-mandatory metadata - Is not required to be in TEI XML document.
        - exists: returns metadata value.
        - does not exist: returns the no_data value.
    Handled by the non_mandatory_meta function.
    Same as: sub_title_article, sub_title_novel, sub_title_poem
    """
    _ = filename, sep

    return non_mandatory_meta(soup, ('teiHeader', 'fileDesc', 'titleStmt', {'title': {'type': 'sub'}}), no_data,
                              text=True)


def author_drama(soup, filename, no_data, flat: bool = True, sep: str = ';'):
    """
    Returns author(s) of dramas.
    Non-mandatory metadata - Is not required to be in TEI XML document.
        - exists: returns metadata value.
        - does not exist: returns the no_data value.
    Same as: author_poem, author_novel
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


def date_published_drama(soup, filename, no_data, sep: str = ';'):
    """
    Returns publish date from firstEdition tag of dramas.
    Non-mandatory metadata - Is not required to be in TEI XML document.
        - exists: returns metadata value.
        - does not exist: returns the no_data value.
    Handled by the non_mandatory_meta function.
    """
    _ = filename, sep

    return non_mandatory_meta(soup, ('teiHeader', {'bibl': {'type': 'firstEdition'}}, {'date': {'type': 'print'}}),
                              no_data, text=True)


def author_idno_drama(soup, filename, no_data, sep: str = ';'):
    """
    Returns identification code for author for drama.
    Non-mandatory metadata - Is not required to be in TEI XML document.
        - exists: returns metadata value.
        - does not exist: returns the no_data value.
    Same as: author_idno_poem, author_idno_novel
    """
    _ = filename

    idno_tag = get_tag(soup, ('teiHeader', 'fileDesc', 'titleStmt', 'author', {'idno': {'type': True}}), strict=False)
    if idno_tag is None:
        return no_data

    return f"{get_tag(idno_tag, return_attr='type')}{sep}{get_tag_text(idno_tag)}"


# ############################################## FULL METADATA FUNCTIONS ###############################################
def full_title_drama(soup, filename, no_data, flat: bool = True, sep: str = ';'):
    """
    Returns title, and if applicable, the subtitle.
    Same as: full_title_article, full_title_novel, full_title_poem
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


def resp_drama(soup, filename, no_data, filter_attrs: set = None):
    """
    Returns contents of the editionStmt tag of drama.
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
                # inconsistency in data. Future fix of TEI XML documents expected TODO.
                organisation[resp_tag_text] = {'organisation_name': get_tag_text(org_resp, join_just_outer=' ')}
                ref_value = get_tag(resp, ('orgName', 'ref'), 'type', strict=False)
                if ref_value is not None:
                    organisation[resp_tag_text]['url'] = get_tag_text(get_tag(resp, ('orgName', 'ref')))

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


def bibl_drama(soup, filename, no_data, filter_attrs: set = None):
    """
    Returns contents of bibl tag within sourceDesc tag of drama.
    Filter options: 'original_source_main_title', 'original_source_sub_title', 'authors',
                    'original_source_publishing_date', 'original_source_publishing_location',
                    'original_source_publisher_organisation', 'digital_source_main_title', 'digital_source_sub_title',
                    'digital_source_publisher_organisation', 'digital_source_publisher_reference', 'responsibility',
                    'responsibility_group'
    """
    bibl_base = get_tag(soup, ('teiHeader', 'fileDesc', 'sourceDesc'))

    # Get data from first bibl tag of drama XML --> type: digitalSource
    digital_source_base = get_tag(bibl_base, {'bibl': {'type': 'digitalSource'}})  # digitalSource bibl tag

    digital_source_main_title = non_mandatory_meta(digital_source_base, {'title': {'type': 'main'}}, no_data, text=True)
    digital_source_sub_title = non_mandatory_meta(digital_source_base, {'title': {'type': 'sub'}}, no_data, text=True)
    digital_source_publisher_organisation = non_mandatory_meta(digital_source_base, 'publisher', no_data, text=True)
    digital_source_publisher_reference = non_mandatory_meta(digital_source_base, 'ref', no_data, 'target')
    responsibility = non_mandatory_meta(digital_source_base, ('respStmt', 'resp'), no_data, text=True)

    responsibility_group = []
    for person in get_tag(digital_source_base, 'respStmt').find_all('persName'):
        current_name = [get_tag_text(get_tag(person, 'surname'))]
        current_name.extend(get_tag_text(forename) for forename in person.find_all('forename'))
        responsibility_group.append(tuple(current_name))
    if len(responsibility_group) == 0:
        responsibility_group = no_data
    else:
        responsibility_group = tuple(responsibility_group)

    # Get data from second bibl tag of drama XML --> type: originalSource
    original_source_base = get_tag(bibl_base, {'bibl': {'type': 'originalSource'}})  # originalSource bibl tag

    original_source_main_title = non_mandatory_meta(original_source_base, {'title': {'type': 'main'}}, no_data,
                                                    text=True)
    original_source_sub_title = non_mandatory_meta(original_source_base, {'title': {'type': 'sub'}}, no_data, text=True)

    # Get author data - get_tag_text handles empty tag error
    author_list = []
    for author in original_source_base.find_all('author'):
        current_name = [get_tag_text(get_tag(author, ('persName', 'surname')))]
        for forename in get_tag(author, 'persName').find_all('forename'):
            current_name.append(get_tag_text(forename))

        author_list.append({'name': tuple(current_name),
                            get_tag(author, 'idno', 'type'): get_tag_text(get_tag(author, 'idno'))})

    if len(author_list) == 0:
        author_list = no_data
    else:
        author_list = tuple(author_list)

    original_source_publishing_date = non_mandatory_meta(original_source_base, 'date', no_data, text=True)
    original_source_publishing_location = non_mandatory_meta(original_source_base, 'pubPlace', no_data, text=True)
    original_source_publisher_organisation = non_mandatory_meta(original_source_base, 'publisher', no_data, text=True)

    filter_dictionary = {'original_source_main_title': original_source_main_title,
                         'original_source_sub_title': original_source_sub_title,
                         'authors': author_list,
                         'original_source_publishing_date': original_source_publishing_date,
                         'original_source_publishing_location': original_source_publishing_location,
                         'original_source_publisher_organisation': original_source_publisher_organisation,
                         'digital_source_main_title': digital_source_main_title,
                         'digital_source_sub_title': digital_source_sub_title,
                         'digital_source_publisher_organisation': digital_source_publisher_organisation,
                         'digital_source_publisher_reference': digital_source_publisher_reference,
                         'responsibility': responsibility,
                         'responsibility_group': responsibility_group
                         }

    # Handle find_all empty results
    if len(author_list) == 0 or len(responsibility_group) == 0:
        raise AttributeError(f'Failed to retrieve author/respStmt data from <bibl> tag in {filename} !')

    return filter_attributes(filter_attrs, filter_dictionary)


def language_drama(soup, filename, no_data, filter_attrs: set = None):
    """
    Returns drama TEI language information from langUsage tag.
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


def person_character_list_drama(soup, filename, no_data, filter_attrs: set = None, flat: bool = True, sep: str = ';'):
    """
    Returns list of characters.
    Filter options: 'MALE', 'FEMALE'
    """
    _ = no_data

    person_list_base = get_tag(soup, ('teiHeader', 'profileDesc', 'particDesc', 'listPerson'))

    filter_dictionary = tuple({'id': character['xml:id'],
                               'sex': character['sex'],
                               'name': splitname(get_tag_text(get_tag(character, 'persName')))
                               } for character in person_list_base.find_all('person')
                              )

    # Error handling for empty find_all results for person tag
    if len(filter_dictionary) == 0:
        raise AttributeError(f'Failed to retrieve data form listPerson tag in {filename} !')

    if filter_attrs is not None and len(filter_attrs) > 0:
        filter_dictionary = tuple(character for character in filter_dictionary if character['sex'] in filter_attrs)

    if flat:
        return sep.join(' '.join(char['name']) for char in filter_dictionary)
    else:
        return filter_dictionary
