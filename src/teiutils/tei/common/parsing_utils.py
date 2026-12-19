from bs4 import element

from teiutils.tei.common.lowercase_letters_hun import LOWERCASE_LETTERS_HUN


def splitname(fullname: str):
    """
    Takes full name as string, splits into list of words. Removes string with numeric characters.
    Returns tuple with first word of list as surname, second as forename1, third as forename2, etc.
    Needed as some author names are written as: 'John Doe (1901-1945)'
    """

    if not isinstance(fullname, str):  # To handle non-string arguments
        raise AttributeError(f'The splitname function only takes strings. {fullname} is not a string!')

    elif len(fullname.strip()) == 0:  # To handle empty strings, or strings with just whitespace
        raise AttributeError(f'The string {fullname} is empty!')

    else:  # Create tuple of (Surname, Forename1, Forename2, ...) and remove wrong characters e.g.: dates
        current_author = tuple(name for name in fullname.split() if LOWERCASE_LETTERS_HUN.issuperset(name.lower()))

    return current_author


def get_tag(init_soup,
            elements: (dict, tuple, str) = (),
            return_attr: (str, None) = None,
            recursive: bool = True,
            strict: bool = True,
            no_data=None
            ):
    """
    Take init_soup as tag to search the XML tree. Iterates through all tags provided as 'elements' argument.
    :param :init_soup: BeautifulSoup4 Tag object to start query from.
    :param: elements: String, sequence, or dictionary of XML tree tags to traverse.
        1. dict: e.g.: {'div': {'type': 'act'}} --> Return first div with type "act"
        2. tuple:  --> traverse XML tree by items in tuple
            2a. string: tag name
            2b. dict: {'div': {'type': 'act'}} --> tag with dict key as tag name and dict value as attribute
        3. string: find tag with tag name as string
    :param: return_attr: Returns the attribute value of last tag in elements of the attribute named return_attr
    :param: recursive: Passed as 'recursive' argument to BeautifulSoup4 'find_all' function.
    :param: strict:
        * True: breaks program if tag not found.
        * False: returns None if tag not found.
    :param: no_data: Defaults to None, returns if tag is not found and strict is False
    """
    soup = init_soup

    # Normalize elements into list of tuples with first element as tag name and second as dict of attributes
    normalized_elements = []
    if isinstance(elements, dict):  # 1
        normalized_elements.append(next(iter(elements.items())))
    elif isinstance(elements, tuple):  # 2
        for tag_element_def in elements:
            if isinstance(tag_element_def, str):
                normalized_elements.append((tag_element_def, {}))  # 2a
            elif isinstance(tag_element_def, dict):
                normalized_elements.append(next(iter(tag_element_def.items())))
            else:
                raise ValueError(f'Invalid element ({tag_element_def}) passed to get_tag function! Accepted formats:\n'
                                 f'- str : name of a tag\n'
                                 f'- dict : tag name as key, and attribute: attribute value dictionary as value!')
    elif isinstance(elements, str):  # 3
        normalized_elements.append((elements, {}))
    else:
        raise ValueError(f'Invalid element or sequence of elements ({elements}) passed to get_tag function.'
                         f' Accepted formats:\n'
                         f'- str : the name of a single element\n'
                         f'- dict : tag name as key, and attribute: attribute value dictionary as value\n'
                         f'- tuple : a sequence of strings or dicts!')

    for tag_name, attrs in normalized_elements:
        next_soup = soup.find(tag_name, attrs, recursive=recursive)
        if next_soup is None:
            if strict:
                raise AttributeError(f'The tag \"{tag_name}\" with attribute \"{attrs}\" does not exist!')
            else:
                return no_data
        soup = next_soup
    return_value = soup

    if return_attr is not None:
        return_value = soup.attrs.get(return_attr)
        if return_value is None:
            if strict:
                raise AttributeError(f'The attribute \"{return_attr}\" for tag \"{soup.name}\" in \"{elements}\"'
                                     f' does not exist!')
            else:
                return_value = no_data

    return return_value


def get_tag_text(tag, strip: bool = True, allow_empty: bool = True, join_just_outer: (None, str) = None):
    """
    Extract tag text from tag.
    :param: strip: Remove trailing whitespaces.
    :param: allow_empty: Return text even if it is an empty string.
    :param: join_just_outer: If not None, return direct text content of tag without including text content of any child
            tags, joined by the character(s) provided in the argument.
    elements with.
    """
    if join_just_outer is None:
        return_text = tag.get_text(strip=strip)
    else:
        return_text_list = []
        for tag_content in tag.contents:
            if isinstance(tag_content, element.NavigableString):
                return_text_list.append(tag_content.get_text(strip=strip))
        return_text = join_just_outer.join(return_text_list)

    if not allow_empty and len(return_text) == 0:
        raise AttributeError(f'{tag} content is empty!')
    if strip:
        return return_text.strip()
    else:
        return return_text


def no_tag_factory(soup, filename, no_data, sep=''):
    """
    Dummy function for mandatory metadata in genre_handling submodule.
    """
    _ = filename, soup, sep
    return no_data


def filter_attributes(filter_attrs: set, filter_dictionary: dict):
    """
    Return only keys defined in filter attrs.
    :param: filter_attrs: List or tuple of keys to return.
    :param: filter_dictionary: Dictionary produced by metadata extraction function.
    """

    if filter_attrs is not None and isinstance(filter_attrs, set) and len(filter_attrs) > 0:
        filter_dictionary = {key: tag for key, tag in filter_dictionary.items() if key in
                             filter_attrs.intersection(filter_dictionary)}
    return filter_dictionary


def non_mandatory_meta(init_soup, elements, no_data, return_attr=None, text=False, recursive=True,
                       join_just_outer=None):
    """
    Extract metadata that is non-mandatory/not required, using the get_tag and get_tag_text functions.
    :param: init_soup: BeautifulSoup4 Tag object to start query from.
    :param: elements: String, sequence, or dictionary of XML tree tags to traverse.
    :param: no_data: (string) Value to use if no data found.
    :param: return_attr: (string) Name of tag attribute to extract text from.
    :param: text: (bool) If True, return text from tag. If False, return_attr cannot be None.
    :param: recursive: Passed as 'recursive' argument to BeautifulSoup4 'find_all' function.
    :param: join_just_outer: If not None, return direct text content of tag without including text content of any child
            tags, joined by the character(s) provided in the argument.
    """

    if text:
        if return_attr is not None:
            raise ValueError('If text is True the text of the ')

        tag = get_tag(init_soup, elements, strict=False, recursive=recursive)
        if tag is None:
            return no_data
        return get_tag_text(tag, join_just_outer=join_just_outer)

    elif return_attr is not None:
        return get_tag(init_soup, elements, strict=False, recursive=recursive, return_attr=return_attr, no_data=no_data)

    else:
        raise NotImplementedError(f'Text is False and return_attr is None! One must be defined to extract value.')
